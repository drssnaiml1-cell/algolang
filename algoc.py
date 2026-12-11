#!/usr/bin/env python3
"""
algoc — the AlgoLang compiler  (v0.2 "Enterprise")
AlgoProfessor AI R&D Solutions

    algoc check  program.algo
    algoc build  program.algo [-o out.py]
    algoc run    program.algo [--arg name=value ...] [--live]

Pipeline:  source → parse (Lark) → AST → semantic checks → Python codegen
The generated Python imports `algoruntime`, which executes agents.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from lark import Lark, Token, Tree
from lark.exceptions import UnexpectedInput

HERE = Path(__file__).resolve().parent
GRAMMAR = (HERE / "grammar.lark").read_text()
PARSER = Lark(GRAMMAR, start="start", parser="earley", propagate_positions=True)

TYPES = {"text", "score", "list", "json", "bool", "number", "image"}   # number: v1.0 · image: v1.5 (parameters only)
PACK_DIRS = [HERE / "packs"] + [Path(p) for p in os.environ.get("ALGO_PACKS", "").split(os.pathsep) if p]
IMAGE_PERTURBATIONS = ("metadata", "recompress", "rename")   # v1.5: same as algovision.IMAGE_PERTURBATIONS
BUILTIN_TOOLS = {"web.search", "file.read", "calc.eval"}
DEFAULT_MODEL = "claude-sonnet-5-5"


# ───────────────────────────── AST ─────────────────────────────
@dataclass
class Param:
    name: str
    type: str
    default: object = None
    line: int = 0


@dataclass
class Agent:
    name: str
    params: list[Param]
    returns: str
    role: str = ""
    goal: str = ""
    uses: list[str] = field(default_factory=list)
    model: str | None = None
    policy: dict = field(default_factory=dict)
    line: int = 0
    origin: str | None = None        # set for agents imported with `use`
    src: str | None = None           # absolute path of the file that defines it (for the language server)
    contracts: list = field(default_factory=list)   # v1.1: (condition tree, message, line) from `ensure`


@dataclass
class Flow:
    name: str
    params: list[Param]
    body: list
    line: int = 0


@dataclass
class Program:
    models: dict = field(default_factory=dict)
    tools: set = field(default_factory=set)
    agents: dict = field(default_factory=dict)
    flows: dict = field(default_factory=dict)
    uses: list = field(default_factory=list)      # (kind, target, alias, line)
    imports: list = field(default_factory=list)   # resolved files, for reports
    mcp_tools: dict = field(default_factory=dict) # tool name → MCP server name (`tool x from mcp "server"`)
    evals: list = field(default_factory=list)     # eval blocks: Eval objects
    tool_lines: dict = field(default_factory=dict)
    streams: list = field(default_factory=list)   # stream blocks: Stream objects (v0.3.1)
    ontologies: dict = field(default_factory=dict)  # v1.3: name → {name, source, base, terms, relations, line}
    circuits: dict = field(default_factory=dict)  # circuit blocks: name → Circuit (v0.3.3)
    risk: tuple | None = None                     # (level, purpose, line): `risk high "…"` (v0.4)
    default_policy: dict = field(default_factory=dict)
    disclosure: str | None = None                 # `disclose "…"` (v0.4)
    untrusted: set = field(default_factory=set)   # tools declared `untrusted` (v0.4)
    records: dict = field(default_factory=dict)   # v1.0 typed messages: name → {field: type}
    record_lines: dict = field(default_factory=dict)
    enums: dict = field(default_factory=dict)     # v1.6 Rust-style enums: name → [variants]
    enum_lines: dict = field(default_factory=dict)


@dataclass
class EvalCase:
    name: str
    inputs: dict
    expects: list                    # (kind, op, value)
    line: int = 0


@dataclass
class Circuit:
    """`circuit Name { qubits n  gate qi, qj  measure }`: a quantum circuit, exposed as the tool circuit.Name."""
    name: str
    qubits: int = 0
    ops: list = field(default_factory=list)       # (gate, [qubit indices], [angle expressions], line)
    measure: bool = False
    line: int = 0

    @property
    def tool(self):
        return f"circuit.{self.name}"

    def qasm(self):
        """OpenQASM 2.0 text (qubit i is q[i]; every qubit is measured into c[i])."""
        out = ['OPENQASM 2.0;', 'include "qelib1.inc";', f"// circuit {self.name} — compiled by algoc v{VERSION}",
               f"qreg q[{self.qubits}];", f"creg c[{self.qubits}];"]
        for g, qs, angles, _ in self.ops:
            ps = f"({', '.join(angles)})" if angles else ""
            out.append(f"{g}{ps} {', '.join(f'q[{i}]' for i in qs)};")
        out.append("measure q -> c;")
        return "\n".join(out) + "\n"


@dataclass
class Stream:
    """`stream name on flow { … }`: run a flow once for every event on an AlgoPulse™ topic."""
    name: str
    flow: str
    bus: str | None = None
    source: str | None = None
    group: str | None = None
    sink: str | None = None
    escalate: str | None = None
    dead_letter: str | None = None
    mapping: dict = field(default_factory=dict)   # flow input → event path ("event.order")
    key: str | None = None
    max_in_flight: int = 8
    line: int = 0


@dataclass
class Eval:
    name: str
    flow: str
    cases: list
    line: int = 0


@dataclass
class Diag:
    code: str
    line: int
    msg: str
    file: str | None = None          # set when the error is inside an imported file

    def __str__(self):
        where = f"{self.file} line {self.line}" if self.file else f"line {self.line}"
        return f"{where}: {self.code} {self.msg}"


class CompileError(Exception):
    def __init__(self, diags):
        self.diags = diags
        super().__init__("\n".join(map(str, diags)))


def _s(tok: Token) -> str:  # unquote STRING
    # escapes such as \n and \" are decoded; every other character (₹, →, —, हिन्दी) is kept exactly as written
    return str(tok)[1:-1].encode("latin-1", "backslashreplace").decode("unicode_escape")


def _line(node) -> int:
    if isinstance(node, Token):
        return node.line or 0
    return getattr(node.meta, "line", 0) if hasattr(node, "meta") else 0


# ───────────────────────── parse → AST ─────────────────────────
def literal_value(t):
    if t.data == "string":
        return _s(t.children[0])
    if t.data == "number":
        v = str(t.children[0])
        return float(v) if "." in v else int(v)
    if t.data == "true":
        return True
    if t.data == "false":
        return False
    raise ValueError(t)


def type_str(node) -> str:
    """`text` → "text";  `uncertain<score>` → "uncertain<score>";  v1.6: `Result<score>`, `Option<Verdict>`."""
    if isinstance(node, Tree) and node.data == "uncertain_type":
        return f"uncertain<{node.children[0]}>"
    if isinstance(node, Tree) and node.data in ("result_type", "option_type"):
        return f"{'Result' if node.data == 'result_type' else 'Option'}<{type_str(node.children[0])}>"
    return str(node)


def base_type(t: str) -> str:
    return t[10:-1] if t.startswith("uncertain<") else t


# v1.6 Rust-style types ─────────────────────────────────────────
def wrap_of(t: str):
    """'result' for Result<T>, 'option' for Option<T>, else None."""
    return "result" if t.startswith("Result<") else "option" if t.startswith("Option<") else None


def inner_of(t: str) -> str:
    """Result<T> / Option<T> → T (anything else is returned unchanged)."""
    return t[7:-1] if wrap_of(t) else t


RESERVED_VARIANTS = {"Ok", "Err", "Some", "None", "_"}


def build_params(node) -> list[Param]:
    if node is None:
        return []
    out = []
    for p in node.children:
        name, typ, *rest = p.children
        default = literal_value(rest[0]) if rest and rest[0] is not None else None
        out.append(Param(str(name), type_str(typ), default, name.line))
    return out


# v1.1 agent contracts ──────────────────────────────────────────
def contract_ir(c):
    """An `ensure` condition as plain JSON, evaluated by the runtime on every result (both engines)."""
    if c.data in ("or_cond", "and_cond"):
        return [c.data[:-5], contract_ir(c.children[0]), contract_ir(c.children[1])]
    if c.data in ("contains_cond", "not_contains_cond"):
        return ["contains", _contract_operand(c.children[0]), _s(c.children[1]), c.data == "not_contains_cond"]
    left, op, right = c.children
    return ["cmp", str(op), _contract_operand(left), _contract_operand(right)]


def _contract_operand(e):
    if e.data in ("var", "attr"):
        n = str(e.children[0])
        if n in ("true", "false"):
            return ["lit", n == "true"]
        return ["ref", n.split(".")]
    if e.data == "string":
        return ["lit", _s(e.children[0])]
    if e.data == "number":
        x = float(str(e.children[0]))
        return ["lit", int(x) if x.is_integer() else x]
    if e.data in ("true", "false"):
        return ["lit", e.data == "true"]
    return ["bad", e.data]


def contract_text(c):
    """The contract as the programmer wrote it, for messages and the audit log."""
    if c.data in ("or_cond", "and_cond"):
        return f"{contract_text(c.children[0])} {c.data[:-5]} {contract_text(c.children[1])}"
    if c.data in ("contains_cond", "not_contains_cond"):
        neg = "not " if c.data == "not_contains_cond" else ""
        return f'{_operand_text(c.children[0])} {neg}contains "{_s(c.children[1])}"'
    left, op, right = c.children
    return f"{_operand_text(left)} {op} {_operand_text(right)}"


def _operand_text(e):
    if e.data == "string":
        return f'"{_s(e.children[0])}"'
    return str(e.children[0]) if e.children else e.data


def parse_policy(rules) -> dict:
    pol = {}
    for r in rules:
        if r.data == "budget":
            pol["budget_tokens"] = int(str(r.children[0]))
        elif r.data == "retry":
            pol["retry"] = int(str(r.children[0]))
        elif r.data == "timeout":
            pol["timeout_s"] = float(str(r.children[0]))
        elif r.data == "human_gate":
            pol["human_below"] = float(str(r.children[0]))
        elif r.data == "forbid":
            pol.setdefault("forbid", []).extend(str(t) for t in r.children)
        elif r.data == "cache":
            pol["cache"] = True
        elif r.data == "samples":
            pol["samples"] = int(str(r.children[0]))
        elif r.data == "shots":
            pol["shots"] = int(float(str(r.children[0])))
        elif r.data == "max_qubits":
            pol["max_qubits"] = int(float(str(r.children[0])))
        elif r.data == "explain_evidence":
            pol["explain"] = merge_explain(pol.get("explain"), "evidence")
        elif r.data == "explain_regions":                         # v1.5: boxes in the image inputs
            pol["explain"] = "regions"
        elif r.data == "strip_metadata":                          # v1.5: EXIF, GPS, XMP, comments
            pol["strip_metadata"] = True
        elif r.data == "budget_images":                           # v1.5: images per call
            n = float(str(r.children[0]))
            if n != int(n) or not 1 <= n <= 20:
                pol.setdefault("_errors", []).append("E137:`budget images` must be a whole number from 1 to 20")
            pol["budget_images"] = int(n)
        elif r.data == "explain":
            pol["explain"] = merge_explain(pol.get("explain"), "reasons")
        elif r.data == "redact_pii":
            pol["redact_pii"] = True
        elif r.data == "human_always":
            pol["human_always"] = True
        elif r.data == "approvals":
            n = float(str(r.children[0]))
            if n != int(n) or not 1 <= n <= 5:
                pol.setdefault("_errors", []).append("`require approvals` must be a whole number from 1 to 5")
            pol["approvals"] = int(n)
        elif r.data == "retain":
            what, days = str(r.children[0]).lower(), float(str(r.children[1]))
            if what not in ("audit", "traces"):
                pol.setdefault("_errors", []).append(f"`retain {what}`: you can retain audit or traces")
            elif days != int(days) or not 1 <= days <= 3650:
                pol.setdefault("_errors", []).append(f"`retain {what}` must be a whole number of days from 1 to 3650")
            else:
                pol[f"retain_{what}_days"] = int(days)
        elif r.data == "budget_cost":
            amount, cur = float(str(r.children[0])), str(r.children[1] or "usd").lower()
            if cur in ("usd", "inr"):
                pol[f"budget_cost_{cur}"] = amount
            else:
                pol.setdefault("_errors", []).append(f"unknown currency '{cur}' in `budget cost` (use usd or inr)")
        elif r.data == "budget_qpu":                              # v0.6: QPU time or money for quantum tools
            amount, unit = float(str(r.children[0])), str(r.children[1]).lower()
            if unit in ("s", "sec", "secs", "second", "seconds"):
                pol["budget_qpu_s"] = amount
            elif unit in ("min", "mins", "minute", "minutes"):
                pol["budget_qpu_s"] = amount * 60
            elif unit == "usd":
                pol["budget_qpu_usd"] = amount
            else:
                pol.setdefault("_errors", []).append(f"unknown unit '{unit}' in `budget qpu` (use seconds, minutes or usd)")
        elif r.data == "budget_energy":
            amount, unit = float(str(r.children[0])), str(r.children[1]).lower()
            if unit in ("wh", "kwh"):
                pol["budget_energy_wh"] = amount * (1000 if unit == "kwh" else 1)
            else:
                pol.setdefault("_errors", []).append(f"unknown energy unit '{unit}' in `budget energy` (use wh or kwh)")
    return pol


EXPLAIN_RANK = {None: 0, "reasons": 1, "evidence": 2, "regions": 3}


def merge_explain(a, b):
    """The stricter explanation requirement: regions (v1.5) > evidence > reasons."""
    return a if EXPLAIN_RANK.get(a, 0) >= EXPLAIN_RANK.get(b, 0) else b


TRUST_KEYS = ("redact_pii", "forbid", "explain", "retain_audit_days", "retain_traces_days")


def merge_policy(base: dict, own: dict) -> dict:
    """Combine two policies; the stricter rule always wins."""
    out = dict(base)
    for k, v in own.items():
        if k not in out:
            out[k] = v
        elif k in ("budget_tokens", "timeout_s", "budget_cost_usd", "budget_cost_inr", "budget_energy_wh",
                   "max_qubits", "retain_audit_days", "retain_traces_days", "budget_qpu_s", "budget_qpu_usd",
                   "budget_images"):
            out[k] = min(out[k], v)
        elif k == "approvals":
            out[k] = max(out[k], v)
        elif k in ("redact_pii", "human_always", "strip_metadata"):
            out[k] = out[k] or v
        elif k == "explain":
            out[k] = merge_explain(out[k], v)
        elif k == "_errors":
            out[k] = out[k] + [e for e in v if e not in out[k]]
        elif k == "human_below":
            out[k] = max(out[k], v)
        elif k == "forbid":
            out[k] = sorted(set(out[k]) | set(v), key=(out[k] + list(v)).index)
        elif k == "cache":
            out[k] = out[k] or v
        else:                      # retry: the agent's own value
            out[k] = v
    return out


def to_ast(tree: Tree) -> tuple[Program, list[Diag]]:
    prog, diags = Program(), []
    default_policy = {}
    for item in tree.children:
        if item.data in ("use_file", "use_pack"):
            target, alias = item.children
            target = _s(target) if item.data == "use_file" else str(target)
            prog.uses.append((item.data, target, str(alias) if alias else None, _line(item)))
        elif item.data == "policy_decl":
            default_policy = merge_policy(default_policy, parse_policy(item.children))
        elif item.data == "model_decl":
            name, s = item.children
            prog.models[str(name)] = _s(s)
        elif item.data == "tool_decl":
            tname, server, untrusted = item.children
            prog.tools.add(str(tname))
            prog.tool_lines[str(tname)] = _line(item)
            if server is not None:
                prog.mcp_tools[str(tname)] = _s(server)
            if untrusted is not None:
                prog.untrusted.add(str(tname))
        elif item.data == "risk_decl":
            level, purpose = item.children
            if prog.risk is not None:
                diags.append(Diag("E129", _line(item), "the program declares its risk level twice"))
            prog.risk = (str(level).lower(), _s(purpose) if purpose is not None else "", _line(item))
        elif item.data == "disclose_decl":
            prog.disclosure = _s(item.children[0])
        elif item.data == "type_decl":                       # v1.0: typed messages between agents
            tname, *fields = [c for c in item.children if c is not None]
            if str(tname) in prog.records:
                diags.append(Diag("E132", _line(item), f"type '{tname}' is defined twice"))
            rec = {}
            for fd in fields:
                fname, ftype = str(fd.children[0]), str(fd.children[1])
                if fname in rec:
                    diags.append(Diag("E132", _line(item), f"type {tname}: field '{fname}' is defined twice"))
                if fname == "confidence":
                    diags.append(Diag("E132", _line(item), f"type {tname}: 'confidence' is reserved (every result "
                                                           f"already has a .confidence)"))
                rec[fname] = ftype
            prog.records[str(tname)] = rec
            prog.record_lines[str(tname)] = _line(item)
        elif item.data == "enum_decl":                       # v1.6: a closed set of answers
            ename, *variants = [str(c) for c in item.children if c is not None]
            line = _line(item)
            if ename in prog.enums:
                diags.append(Diag("E138", line, f"enum '{ename}' is defined twice"))
            seen = []
            for v in variants:
                if v in RESERVED_VARIANTS:
                    diags.append(Diag("E138", line, f"enum {ename}: '{v}' is reserved for Result, Option and "
                                                    f"`match`; choose another variant name"))
                elif v in seen:
                    diags.append(Diag("E138", line, f"enum {ename}: variant '{v}' is listed twice"))
                else:
                    seen.append(v)
            prog.enums[ename] = seen
            prog.enum_lines[ename] = line
        elif item.data == "ontology_decl":                   # v1.3: ontology as code
            parse_ontology(item, prog, diags)
        elif item.data == "eval_decl":
            ename, flow, *cases = item.children
            ev = Eval(str(ename), str(flow) if flow is not None else "main", [], _line(item))
            for c in cases:
                cname, args, *exps = c.children
                inputs = {}
                for a in (args.children if args is not None else []):
                    if isinstance(a, Tree) and a.data == "kwarg" and a.children[1].data in ("string", "number", "true", "false"):
                        inputs[str(a.children[0])] = literal_value(a.children[1])
                    else:
                        diags.append(Diag("E119", _line(c), f"eval {ev.name}: case inputs must be written "
                                                             f"name = \"value\""))
                expects = []
                for e in exps:
                    kind = e.data[4:]
                    if kind in ("tokens", "cost", "energy", "escalated", "confidence", "fidelity", "qpu"):
                        op, num = e.children
                        expects.append((kind, str(op), float(str(num))))
                    elif kind == "contains":
                        expects.append((kind, None, _s(e.children[0])))
                    elif kind == "emits":
                        expects.append((kind, "==", int(str(e.children[0]))))
                    elif kind == "fair":
                        attr, *vals = e.children
                        expects.append((kind, str(attr), [_s(v) for v in vals]))
                    elif kind == "robust":
                        *names, op, num = e.children
                        perts = [str(n) for n in names if n is not None] or ["typos", "paraphrase", "reorder"]
                        expects.append((kind, str(op), (perts, float(str(num)))))
                    elif kind in ("explained", "regions"):
                        expects.append((kind, None, True))
                    else:
                        expects.append((kind, None, str(e.children[0])))
                ev.cases.append(EvalCase(_s(cname), inputs, expects, _line(c)))
            prog.evals.append(ev)
        elif item.data == "circuit_decl":
            cname, *stmts = item.children
            c = Circuit(str(cname), line=_line(item))
            for st in stmts:
                if st.data == "c_qubits":
                    c.qubits = int(float(str(st.children[0])))
                elif st.data == "c_measure":
                    c.measure = True
                else:
                    gate, *rest = st.children
                    angles = [str(x).strip() for x in rest if x is not None and x.type == "ANGLE"]
                    qubits = [int(str(x)[1:]) for x in rest if x is not None and x.type == "QUBIT"]
                    c.ops.append((str(gate).lower(), qubits, angles, _line(st)))
            if c.name in prog.circuits:
                diags.append(Diag("E124", c.line, f"circuit {c.name} is defined twice"))
            prog.circuits[c.name] = c
            prog.tools.add(c.tool)                   # circuit.Name is declared by the circuit itself
            prog.tool_lines[c.tool] = c.line
        elif item.data == "stream_decl":
            sname, flow, *clauses = item.children
            st = Stream(str(sname), str(flow) if flow is not None else "main", line=_line(item))
            for c in clauses:
                k = c.data
                if k == "st_source":
                    st.bus, st.source = _s(c.children[0]), _s(c.children[1])
                    st.group = _s(c.children[2]) if c.children[2] is not None else None
                elif k == "st_sink":
                    st.sink = _s(c.children[0])
                elif k == "st_escalate":
                    st.escalate = _s(c.children[0])
                elif k == "st_dlq":
                    st.dead_letter = _s(c.children[0])
                elif k == "st_maps":
                    for m in c.children:
                        st.mapping[str(m.children[0])] = str(m.children[1])
                elif k == "st_key":
                    st.key = str(c.children[0])
                elif k == "st_inflight":
                    st.max_in_flight = int(float(str(c.children[0])))
            prog.streams.append(st)
        elif item.data == "agent_decl":
            name, params, ret, *clauses = item.children
            a = Agent(str(name), build_params(params), type_str(ret), line=name.line)
            for c in clauses:
                if c.data == "role":
                    a.role = _s(c.children[0])
                elif c.data == "goal":
                    a.goal = _s(c.children[0])
                elif c.data == "uses":
                    a.uses += [str(t) for t in c.children]
                elif c.data == "model_ref":
                    a.model = str(c.children[0])
                elif c.data == "policy":
                    a.policy = merge_policy(a.policy, parse_policy(c.children))
                elif c.data == "grounded":                   # v1.3: answers only from a certified ontology
                    a.policy["grounded"] = str(c.children[0])
                    for t in ("ontology.ask", "ontology.search"):
                        if t not in a.uses:
                            a.uses.append(t)
                        prog.tools.add(t)
                elif c.data == "ensure":                     # v1.1: agent contracts
                    cond, msg = c.children
                    a.contracts.append((cond, _s(msg) if msg is not None else None, _line(c)))
            if a.contracts:
                a.policy["ensure"] = [dict(cond=contract_ir(cn), text=contract_text(cn), msg=m)
                                      for cn, m, _ in a.contracts]
            if a.name in prog.agents or a.name in prog.flows:
                diags.append(Diag("E107", a.line, f"'{a.name}' is defined twice"))
            prog.agents[a.name] = a
        elif item.data == "flow_decl":
            name, params, *body = item.children
            f = Flow(str(name), build_params(params), body, line=name.line)
            if f.name in prog.agents or f.name in prog.flows:
                diags.append(Diag("E107", f.line, f"'{f.name}' is defined twice"))
            prog.flows[f.name] = f
    prog.default_policy = default_policy
    if default_policy:                       # file-level policy applies to every agent in the file
        for a in prog.agents.values():
            a.policy = merge_policy(default_policy, a.policy)
    return prog, diags


# ───────────────────────── v1.3 ontology as code ─────────────────────
_SQL_WRITE = re.compile(r"\b(insert|update|delete|drop|alter|create|replace|attach|detach|pragma|vacuum|grant|"
                        r"revoke|truncate|load_extension)\b", re.I)


def parse_ontology(item, prog, diags):
    """`ontology Name [from "db"] { term …  relation a.b -> c.d }` → prog.ontologies (structural checks: E136)."""
    oname, source, *items = item.children
    line = _line(item)
    oname = str(oname)
    if oname in prog.ontologies:
        diags.append(Diag("E136", line, f"ontology '{oname}' is defined twice"))
    terms, rels, owner = {}, [], {}
    for it in items:
        if it.data == "term_decl":
            tname, desc, *clauses = it.children
            tname, tl = str(tname), _line(it)
            t = dict(description=_s(desc) if desc is not None else "", synonyms=[], columns=[], line=tl)
            for c in clauses:
                if c.data == "synonyms":
                    t["synonyms"] += [_s(x) for x in c.children]
                elif c.data == "columns":
                    t["columns"] += [str(x) for x in c.children]
                elif c.data == "measure":
                    t["measure"] = _s(c.children[0])
                elif c.data == "certified":
                    t["certified"] = _s(c.children[0])
                    if c.children[1] is not None:
                        t["on"] = _s(c.children[1])
            if tname in terms:
                diags.append(Diag("E136", tl, f"ontology {oname}: term '{tname}' is defined twice"))
            if not t["columns"]:
                diags.append(Diag("E136", tl, f"term {tname}: map it to at least one column (column table.name)"))
            for col in t["columns"]:
                if col.count(".") != 1:
                    diags.append(Diag("E136", tl, f"term {tname}: '{col}' must be table.column"))
            m = t.get("measure")
            if m is not None:
                if ";" in m or _SQL_WRITE.search(m):
                    diags.append(Diag("E136", tl, f"term {tname}: a measure is one read-only SQL expression"))
                elif not re.search(r"(?i)\b(sum|avg|count|min|max)\s*\(", m):
                    diags.append(Diag("E136", tl, f"term {tname}: a measure must aggregate (SUM, AVG, COUNT, MIN, MAX)"))
            for key in [tname.lower()] + [x.lower() for x in t["synonyms"]]:
                if key in owner and owner[key] != tname:
                    diags.append(Diag("E136", tl, f"ontology {oname}: '{key}' would mean both {owner[key]} and "
                                                  f"{tname}; a word may name only one term"))
                owner.setdefault(key, tname)
            terms[tname] = t
        else:
            a, b = str(it.children[0]), str(it.children[1])
            if a.count(".") != 1 or b.count(".") != 1:
                diags.append(Diag("E136", _line(it), f"relation {a} -> {b}: both ends must be table.column"))
            rels.append([a, b])
    if source is not None and re.search(r"://[^:/@]+:(?!\$\{)[^@]+@", _s(source)):
        diags.append(Diag("E136", line, f"ontology {oname}: do not write a password in source code; use "
                                        f"${{PGPASSWORD}} (or another ${{VAR}}) and set it in the environment"))
    prog.ontologies[oname] = dict(name=oname, source=_s(source) if source is not None else None, base=None,
                                  terms=terms, relations=rels, line=line)


def check_ontology_data(o, base_dir, diags, file_label=None):
    """When the data source is present at compile time, every column and join must exist in it (E136)."""
    o["base"] = str(Path(base_dir).resolve())
    if not o.get("source"):
        return
    import algoonto
    src = algoonto.Source.open(o["source"], base_dir)
    if src.kind == "postgresql" or not src.exists():
        return                                            # servers and missing files are checked at run time
    try:
        with src.connect():
            schema = {t: {c[0] for c in src.columns(t)} for t in src.tables()}
    except (algoonto.OntologyError, *src.errors) as e:
        diags.append(Diag("E136", o["line"], f"ontology {o['name']}: cannot read {o['source']}: {e}", file_label))
        return
    def known(col):
        t, _, c = col.partition(".")
        return t in schema and c in schema[t]
    for n, t in o["terms"].items():
        for col in t["columns"]:
            if col.count(".") == 1 and not known(col):
                diags.append(Diag("E136", t["line"], f"term {n}: {col} is not a column of {o['source']}", file_label))
        for col in re.findall(r"\b([A-Za-z_]\w*\.[A-Za-z_]\w*)\b", t.get("measure") or ""):
            if not known(col):
                diags.append(Diag("E136", t["line"], f"term {n}: the measure reads {col}, which is not a column of "
                                                     f"{o['source']}", file_label))
    for a, b in o["relations"]:
        for col in (a, b):
            if col.count(".") == 1 and not known(col):
                diags.append(Diag("E136", o["line"], f"relation {a} -> {b}: {col} is not a column of {o['source']}",
                                  file_label))


def check_grounding(prog, diags, file_label=None):
    """`grounded in X`: X must exist; a high-risk program may only rely on certified definitions (E136)."""
    for a in prog.agents.values():
        g = a.policy.get("grounded")
        if g is None or a.origin:
            continue
        if g not in prog.ontologies:
            diags.append(Diag("E136", a.line, f"agent {a.name} is grounded in '{g}', which is not a declared "
                                              f"ontology", file_label))
            continue
        if prog.risk and prog.risk[0] == "high":
            open_ = [n for n, t in prog.ontologies[g]["terms"].items() if not t.get("certified")]
            if open_:
                diags.append(Diag("E136", a.line, f"high-risk program: agent {a.name} is grounded in {g}, whose terms "
                                                  f"{', '.join(open_[:6])}{' …' if len(open_) > 6 else ''} are not "
                                                  f"certified (algo ontology certify)", file_label))


def _onto_payload(o):
    return {k: v for k, v in o.items() if k != "line"} | {"terms": {n: {k: v for k, v in t.items() if k != "line"}
                                                                     for n, t in o["terms"].items()}}


# ───────────────────────── semantic checks ─────────────────────
class Checker:
    """Type/effect/policy checks. Fills `diags`; returns typed var tables."""

    def __init__(self, prog: Program):
        self.p = prog
        self.diags: list[Diag] = []

    def err(self, code, line, msg):
        self.diags.append(Diag(code, line, msg))

    def run(self, library=False):
        for a in self.p.agents.values():
            if a.origin is None:             # imported agents were checked in their own file
                self.check_agent(a)
        self.check_org()
        self.check_mcp()
        self.check_records()
        self.check_enums()
        only_ontology = self.p.ontologies and not self.p.flows and not any(a.origin is None for a in self.p.agents.values())
        if "main" not in self.p.flows and not library and not only_ontology:   # v1.3: an ontology file is a library
            self.err("E111", 1, "program has no `flow main(...)` entry point")
        for f in self.p.flows.values():
            env = {}
            self.lets = {}                   # v1.6: name → True for `let mut`, False for `let` (immutable)
            self.inputs = {prm.name for prm in f.params}
            for prm in f.params:
                self.check_type(prm.type, prm.line)
                env[prm.name] = prm.type
            self.check_block(f.body, env)
        for ev in self.p.evals:
            self.check_eval(ev)
        for c in self.p.circuits.values():
            self.check_circuit(c)
        if not library:
            self.check_trust()
        self.check_forbidden_tools()
        seen = set()
        for st in self.p.streams:
            if st.name in seen:
                self.err("E122", st.line, f"stream {st.name} is defined twice")
            seen.add(st.name)
            self.check_stream(st)
        return self.diags

    # ───────────── v0.4 Trustworthy AI ─────────────
    RISK_LEVELS = ("minimal", "limited", "high")

    def overseen(self, a):
        """Does a person review this agent's results (always, below a confidence gate, or N approvers)?
        The organisation's `min_human_below` gate in algo.config.json counts too."""
        pol = a.policy
        try:
            import algoruntime
            org_gate = (algoruntime.load_config().get("policy") or {}).get("min_human_below")
        except Exception:  # noqa
            org_gate = None
        return bool(pol.get("human_always") or pol.get("human_below") is not None or pol.get("approvals")
                    or org_gate is not None)

    def flow_agents(self, f):
        names = []
        for st in f.body:
            if isinstance(st, Tree):
                for c in st.find_data("call"):
                    n = str(c.children[0])
                    if n in self.p.agents:
                        names.append(n)
        return names

    def check_trust(self):
        """`risk` levels: stricter rules for higher-risk systems (EU AI Act style, NIST AI RMF 'Manage')."""
        if self.p.risk is None:
            return
        level, purpose, line = self.p.risk
        if level not in self.RISK_LEVELS:
            self.err("E129", line, f"unknown risk level '{level}' (use minimal, limited or high)")
            return
        if level in ("limited", "high") and not self.p.disclosure:
            self.err("E129", line, f"a {level}-risk program must tell people they are dealing with AI: "
                                   f"add  disclose \"You are using an AI system …\"")
        if level != "high":
            return
        if not purpose:
            self.err("E129", line, 'a high-risk program must state its purpose: risk high "Credit decisions about individuals"')
        try:
            import algoruntime
            has_cfg = algoruntime.config_path() is not None
            audit = (algoruntime.load_config().get("audit") or {}) if has_cfg else {}
        except Exception:  # noqa
            has_cfg, audit = False, {}
        if has_cfg and not audit.get("sign"):        # without a config here, the runtime enforces it
            self.err("E129", line, 'a high-risk program needs signed audit logs: in algo.config.json set '
                                   '"audit": {"sign": true}  (create a key with  algo keys init)')
        for f in self.p.flows.values():
            used = self.flow_agents(f)
            if used and not any(self.overseen(self.p.agents[n]) for n in used):
                self.err("E125", f.line, f"high-risk flow {f.name} has no human oversight: give the deciding agent "
                                         f"`require human when confidence < …`, `require human for always` or "
                                         f"`require approvals 2`")
        kinds = {k for ev in self.p.evals for c in ev.cases for k, _o, _v in c.expects}
        if "fair" not in kinds:
            self.err("E126", line, 'a high-risk program needs a fairness test: in an eval case add  '
                                   'expect fair across gender ["female", "male"]')
        if "robust" not in kinds:
            self.err("E126", line, "a high-risk program needs a robustness test: in an eval case add  "
                                   "expect robust consistency >= 0.9")
        for a in self.p.agents.values():
            if not a.policy.get("redact_pii"):
                self.err("E127", a.line, f"agent {a.name}: high-risk programs mask personal data before every model "
                                         f"call: add `redact pii` to its policy (or to the program's policy block)")
            reads_images = any(base_type(p.type) == "image" for p in a.params)
            if self.overseen(a) and a.policy.get("explain") not in ("evidence", "regions"):
                self.err("E127", a.line, f"agent {a.name} makes a reviewed decision in a high-risk program, so it must "
                                         f"explain itself: add `explain with {'regions' if reads_images else 'evidence'}`"
                                         f" to its policy")
            if reads_images and not a.policy.get("strip_metadata"):
                self.err("E137", a.line, f"agent {a.name} reads images in a high-risk program: add `strip metadata` "
                                         f"so camera, owner and GPS details never leave the machine")
            if reads_images and self.overseen(a) and a.policy.get("explain") == "evidence":
                self.err("E137", a.line, f"agent {a.name} decides from images in a high-risk program: use "
                                         f"`explain with regions` so a reviewer can see where in the image it looked")

    def check_forbidden_tools(self):
        """E128: a forbidden attribute must not reach an agent through one of its tools."""
        try:
            import algoruntime
            org = algoruntime.load_config().get("policy") or {}
            tools = algoruntime.TOOLS
        except Exception:  # noqa
            org, tools = {}, {}
        for a in self.p.agents.values():
            if a.origin is not None:
                continue
            forbid = set(a.policy.get("forbid", [])) | set(org.get("forbid") or [])
            for t in a.uses:
                desc = (tools[t].description if t in tools else "") or ""
                for attr in forbid:
                    words = {attr.lower(), attr.lower().replace("_", " ")}
                    hay = (t.replace(".", " ").replace("_", " ") + " " + desc).lower()
                    if any(re.search(rf"\b{re.escape(w)}\b", hay) for w in words):
                        self.err("E128", a.line, f"agent {a.name} forbids '{attr}', but its tool {t} provides it "
                                                 f"(\"{(desc or t)[:60]}\"): remove the tool or the attribute from it")

    def check_circuit(self, c):
        """Circuit blocks: a qubit count within the simulator limit, known gates, right arity and angles."""
        try:
            from algoquantum import GATES, PARAMS, SIM_LIMIT, _num
        except ImportError:                       # minimal embedding without the quantum module
            return
        if not 1 <= c.qubits <= SIM_LIMIT:
            self.err("E124", c.line, f"circuit {c.name}: say how many qubits it has (qubits 1 to {SIM_LIMIT})")
            return
        if not c.ops:
            self.err("E124", c.line, f"circuit {c.name} has no gates")
        expanded = []
        for g, qs, angles, line in c.ops:
            if g not in GATES:
                self.err("E124", line, f"circuit {c.name}: unknown gate '{g}' (known: {', '.join(sorted(GATES))})")
                continue
            want = PARAMS.get(g, 0)
            if len(angles) != want:
                self.err("E124", line, f"circuit {c.name}: gate {g} takes {want} angle(s), got {len(angles)}")
            for a in angles:
                try:
                    _num(a)
                except ValueError:
                    self.err("E124", line, f"circuit {c.name}: bad angle '{a}'")
            for q in qs:
                if q >= c.qubits:
                    self.err("E124", line, f"circuit {c.name}: q{q} does not exist (qubits are q0 to q{c.qubits - 1})")
            if GATES[g] == 1:
                expanded += [(g, [q], angles, line) for q in qs]          # h q0, q1, q2 → one H on each
            elif len(qs) != GATES[g]:
                self.err("E124", line, f"circuit {c.name}: gate {g} acts on {GATES[g]} qubits, got {len(qs)}")
            elif len(set(qs)) != len(qs):
                self.err("E124", line, f"circuit {c.name}: gate {g} uses the same qubit twice")
            else:
                expanded.append((g, qs, angles, line))
        c.ops = expanded

    def check_stream(self, st):
        """Stream blocks: a real flow, a source topic, inputs that exist, and no topic loops."""
        f = self.p.flows.get(st.flow)
        if f is None:
            self.err("E122", st.line, f"stream {st.name} runs flow '{st.flow}', which does not exist")
            return
        if not st.source:
            self.err("E122", st.line, f"stream {st.name} needs a source: from pulse \"bus\" topic \"name\"")
        names = {p.name for p in f.params}
        for inp, path in st.mapping.items():
            if inp not in names:
                self.err("E122", st.line, f"stream {st.name} maps '{inp}', which is not an input of flow "
                                          f"{st.flow} (inputs: {', '.join(sorted(names)) or 'none'})")
            if path != "event" and not path.startswith("event."):
                self.err("E122", st.line, f"stream {st.name}: map {inp} = {path} must read from the event, "
                                          f"for example {inp} = event.{inp}")
        if st.key and st.key != "event" and not st.key.startswith("event."):
            self.err("E122", st.line, f"stream {st.name}: key must read from the event, for example key event.id")
        outs = {"to topic": st.sink, "escalate to topic": st.escalate, "dead letter topic": st.dead_letter}
        for label, topic in outs.items():
            if topic and topic == st.source:
                self.err("E122", st.line, f"stream {st.name}: '{label} \"{topic}\"' is the source topic, so every "
                                          f"result would be read again as a new event (an endless loop)")
        if not 1 <= st.max_in_flight <= 256:
            self.err("E122", st.line, f"stream {st.name}: max in flight must be between 1 and 256")

    def check_mcp(self):
        """`tool x from mcp "server"` needs that server in algo.config.json (mcp_servers)."""
        if not self.p.mcp_tools:
            return
        try:
            import algoruntime
            if algoruntime.config_path() is None:      # no algo.config.json here: checked when the program runs
                return
            cfg = algoruntime.load_config()
        except Exception:  # noqa
            return
        servers = cfg.get("mcp_servers") or {}
        for t, srv in self.p.mcp_tools.items():
            if srv not in servers:
                known = ", ".join(sorted(servers)) or "none configured"
                self.err("E120", self.p.tool_lines.get(t, 1), f"tool {t} comes from MCP server '{srv}', which is not in "
                                                               f"mcp_servers in algo.config.json (known: {known})")

    def check_eval(self, ev):
        """Eval blocks must name a real flow, its inputs, real agents and real tools."""
        f = self.p.flows.get(ev.flow)
        if f is None:
            self.err("E119", ev.line, f"eval {ev.name} runs flow '{ev.flow}', which does not exist")
            return
        params = [p.name for p in f.params]
        for c in ev.cases:
            for k in c.inputs:
                if k not in params:
                    self.err("E119", c.line, f"eval {ev.name}, case \"{c.name}\": flow {ev.flow} has no input '{k}'")
            for k in params:
                if k not in c.inputs:
                    self.err("E119", c.line, f"eval {ev.name}, case \"{c.name}\": missing input '{k}'")
            for kind, _op, val in c.expects:
                if kind in ("called", "not_called") and val not in self.p.agents:
                    self.err("E119", c.line, f"eval {ev.name}, case \"{c.name}\": '{val}' is not an agent in this program")
                elif kind == "tool" and val not in self.p.tools:
                    self.err("E119", c.line, f"eval {ev.name}, case \"{c.name}\": tool '{val}' is not declared")
                elif kind == "status" and val not in ("ok", "blocked", "failed"):
                    self.err("E119", c.line, f"eval {ev.name}, case \"{c.name}\": status must be ok, blocked or failed")
                elif kind == "regions" and not any(a.policy.get("explain") == "regions"
                                                   for a in self.p.agents.values()):
                    self.err("E137", c.line, f"eval {ev.name}, case \"{c.name}\": `expect regions` needs an agent with "
                                             f"`explain with regions`")
                elif kind == "fair" and len(set(v.lower() for v in val)) < 2:
                    self.err("E130", c.line, f"eval {ev.name}, case \"{c.name}\": `expect fair across {_op}` needs at "
                                             f"least two different values to compare")
                elif kind == "robust":
                    perts, need = val
                    bad = [x for x in perts if x not in ("typos", "paraphrase", "reorder", "case", "spacing")
                           + IMAGE_PERTURBATIONS]
                    if bad:
                        self.err("E130", c.line, f"eval {ev.name}, case \"{c.name}\": unknown perturbation "
                                                 f"'{bad[0]}' (use typos, paraphrase, reorder, case, spacing; "
                                                 f"for images metadata, recompress, rename)")
                    elif any(x in IMAGE_PERTURBATIONS for x in perts) and not any(
                            base_type(p.type) == "image" for p in f.params):
                        self.err("E137", c.line, f"eval {ev.name}, case \"{c.name}\": image perturbations need an "
                                                 f"`image` input in flow {ev.flow}")
                    if not 0 <= need <= 1:
                        self.err("E130", c.line, f"eval {ev.name}, case \"{c.name}\": consistency is a share "
                                                 f"from 0 to 1")

    def check_org(self):
        """Organisation policy (algo.config.json) is enforced before anything runs."""
        try:
            import algoruntime
            org = algoruntime.load_config().get("policy") or {}
        except Exception:  # noqa — a broken config is reported by the runtime
            return
        forbid, allowed = set(org.get("forbid") or []), org.get("allowed_tools")
        for a in self.p.agents.values():
            where = f" (imported from {a.origin})" if a.origin else ""
            for prm in a.params:
                if prm.name in forbid and prm.name not in a.policy.get("forbid", []):
                    self.err("E108", a.line, f"agent {a.name}{where} takes '{prm.name}' as an input, "
                                             f"which the organisation policy forbids")
            if allowed is not None:
                for t in a.uses:
                    if t not in allowed:
                        self.err("E115", a.line, f"agent {a.name}{where} uses tool '{t}', which the organisation "
                                                 f"policy does not allow (allowed_tools in algo.config.json)")

    def check_type(self, t, line, answer=False):
        w = wrap_of(t)
        if w:                                                  # v1.6: Result<T> / Option<T>
            if not answer:
                self.err("E140", line, f"'{t}': Result and Option describe what an agent answers; an input takes "
                                       f"the plain value (unwrap it first with `match` or `?`)")
            if wrap_of(inner_of(t)):
                self.err("E140", line, f"'{t}': Result and Option cannot be nested")
                return
            return self.check_type(inner_of(t), line, answer=True)
        if base_type(t) not in TYPES and base_type(t) not in self.p.records and base_type(t) not in self.p.enums:
            self.err("E105", line, f"unknown type '{t}' (use: {', '.join(sorted(TYPES))}, a declared `type` or "
                                   f"`enum`, uncertain<T>, Result<T> or Option<T>)")
        elif t.startswith("uncertain<") and base_type(t) in self.p.records:
            self.err("E132", line, f"'{t}': typed messages cannot be uncertain; return {base_type(t)} and check "
                                   f"its .confidence")

    def check_records(self):
        """v1.0: field types are text, number, score, bool, list, json or another declared type (no cycles)."""
        for name, rec in self.p.records.items():
            line = self.p.record_lines.get(name, 1)
            for f, t in rec.items():
                if t == "image":
                    self.err("E137", line, f"type {name}: field '{f}' cannot be an image; pass images to agents "
                                           f"as `image` parameters, so each one is checked and audited")
                elif t in self.p.enums:
                    self.err("E138", line, f"type {name}: field '{f}' cannot be an enum yet; make it text, or have an "
                                           f"agent return the enum {t} directly")
                elif t not in TYPES | {"number"} and t not in self.p.records:
                    self.err("E132", line, f"type {name}: field '{f}' has unknown type '{t}'")

        def reach(n, seen):
            for t in self.p.records.get(n, {}).values():
                if t == name:
                    return True
                if t in self.p.records and t not in seen and reach(t, seen | {t}):
                    return True
            return False
        for name in self.p.records:
            if reach(name, {name}):
                self.err("E132", self.p.record_lines.get(name, 1), f"type {name} contains itself")

    def check_enums(self):
        """v1.6 (E138): an enum has at least two variants and its name is not used for anything else."""
        for name, vs in self.p.enums.items():
            line = self.p.enum_lines.get(name, 1)
            if len(vs) < 2:
                self.err("E138", line, f"enum {name} needs at least two variants (a single answer is not a choice)")
            if name in TYPES or name in self.p.records or name in self.p.agents or name in self.p.flows \
                    or name in ("Result", "Option", "uncertain"):
                self.err("E138", line, f"enum '{name}' has the same name as a type, agent or flow")
            for v in vs:
                if v in self.p.agents:
                    self.err("E138", line, f"enum {name}: variant '{v}' has the same name as an agent")

    def bind(self, name, line, t, env, mutable=None):
        """Bind a flow variable; `let` names cannot be assigned again unless declared `let mut` (E141)."""
        if name in self.p.enums:
            self.err("E138", line, f"'{name}' is the name of an enum; choose another variable name")
        if mutable is None:                                     # plain `x = …`
            if self.lets.get(name) is False:
                self.err("E141", line, f"'{name}' was bound with `let`, so it cannot change; declare it "
                                       f"`let mut {name} = …`, or bind a new value with `let {name} = …`")
            elif self.lets.get(name) is True and name in env and "any" not in (t, env[name]) and t != env[name]:
                self.err("E141", line, f"'{name}' is {env[name]}; a `let mut` variable keeps its type, "
                                       f"but this gives it {t}")
        else:                                                   # `let` / `let mut`: a new binding (may shadow)
            self.lets[name] = mutable
        env[name] = t

    def check_match(self, subj, t, arms, env, line):
        """v1.6 `match` (E139): the value must be a Result, an Option or an enum, every case must be handled
        (or `_` given), no case may repeat, and nothing may follow `_`."""
        w, inner = wrap_of(t), inner_of(t)
        enum = base_type(t) if base_type(t) in self.p.enums else None
        shown = str(subj.children[0]) if isinstance(subj, Tree) and subj.data in ("var", "attr") else "this value"
        if w == "result":
            needed = ["Ok", "Err"]
        elif w == "option":
            needed = ["Some", "None"]
        elif enum:
            needed = list(self.p.enums[enum])
        else:
            needed = None
            if t != "any":
                self.err("E139", line, f"`match` needs a Result, an Option or an enum, but '{shown}' is {t}")
        cases = (f"Ok(v), Err(e)" if w == "result" else "Some(v), None" if w == "option" else
                 ", ".join(needed) if needed else "")
        seen, wild = set(), False
        for arm in arms:
            pat, *body = [c for c in arm.children if c is not None and not isinstance(c, Token)]
            aline = _line(arm) or line
            if wild:
                self.err("E139", aline, "this case can never run: `_` above it already matches everything")
            tag, bound = None, None
            if pat.data == "pat_ctor":
                ctor, b = str(pat.children[0]), str(pat.children[1])
                if (w == "result" and ctor in ("Ok", "Err")) or (w == "option" and ctor == "Some"):
                    tag, bound = ctor, (b, "text" if ctor == "Err" else inner)
                elif needed is not None:
                    self.err("E139", aline, f"`{ctor}(…)` does not fit {t} (its cases are {cases})")
                else:
                    bound = (b, "any")
            else:
                name = str(pat.children[0])
                if name == "_":
                    wild, tag = True, "_"
                elif w == "option" and name == "None":
                    tag = "None"
                elif enum:
                    owner, _, vname = name.rpartition(".")
                    if owner and owner != enum:
                        self.err("E139", aline, f"'{name}' is not a case of {enum} (its cases are {cases})")
                    elif vname not in self.p.enums[enum]:
                        self.err("E139", aline, f"{enum} has no variant '{vname}' (its cases are {cases})")
                    else:
                        tag = vname
                elif needed is not None:
                    self.err("E139", aline, f"`{name}` does not fit {t} (its cases are {cases})")
            if tag and tag != "_":
                if tag in seen:
                    self.err("E139", aline, f"the case {tag} is handled twice")
                seen.add(tag)
            inner_env = dict(env)
            saved = dict(self.lets)
            if bound:
                inner_env[bound[0]] = bound[1]
                self.lets[bound[0]] = False                   # a pattern binding is immutable
            self.check_block(body, inner_env)
            if bound:                                         # the binding ends with its arm
                self.lets.pop(bound[0], None)
                if bound[0] in saved:
                    self.lets[bound[0]] = saved[bound[0]]
            for k, v in inner_env.items():                    # names bound inside an arm stay visible after it
                if k not in env and (not bound or k != bound[0]):
                    env[k] = v
        if needed is not None and not wild:
            missing = [n for n in needed if n not in seen]
            if missing:
                self.err("E139", line, f"`match` on {t} does not handle {', '.join(missing)}: add a case for each, "
                                       f"or `_ => {{ … }}`")

    def check_agent(self, a: Agent):
        self.check_type(a.returns, a.line, answer=True)
        names = set()
        for prm in a.params:
            self.check_type(prm.type, prm.line)
            names.add(prm.name)
        for ref in re.findall(r"\{(\w+)\}", a.goal):
            if ref not in names:
                self.err("E109", a.line, f"agent {a.name}: goal mentions {{{ref}}} but there is no parameter '{ref}'")
        if not a.goal:
            self.err("E112", a.line, f"agent {a.name} has no `goal` — every agent must state its work")
        for t in a.uses:  # capabilities must be declared explicitly — no ambient tools
            if t not in self.p.tools:
                self.err("E104", a.line, f"agent {a.name} uses tool '{t}', which is not declared (add `tool {t}`)")
        if a.model and a.model not in self.p.models:
            self.err("E106", a.line, f"agent {a.name}: unknown model '{a.model}'")
        for attr in a.policy.get("forbid", []):
            if attr in names:
                self.err("E108", a.line, f"agent {a.name} takes forbidden attribute '{attr}' as an input")
        for msg in a.policy.get("_errors", []):
            code = "E130" if msg.startswith(("`require approvals`", "`retain")) else "E121"
            if msg.startswith("E137:"):
                code, msg = "E137", msg[5:]
            self.err(code, a.line, f"agent {a.name}: {msg}")
        self.check_vision(a)
        self.check_contracts(a)
        if a.policy.get("samples") is not None and not 1 <= a.policy["samples"] <= 15:
            self.err("E121", a.line, f"agent {a.name}: samples must be between 1 and 15")
        self.check_quantum(a)

    def check_vision(self, a):
        """v1.5 AlgoVision™ (E137): images are inputs, never answers; `explain with regions` needs an image to
        point into; an agent may not take more images than its `budget images`."""
        if base_type(a.returns) == "image":
            self.err("E137", a.line, f"agent {a.name}: agents read images; they cannot return one (-> image)")
        imgs = [p for p in a.params if base_type(p.type) == "image"]
        for p in imgs:
            if p.type.startswith("uncertain<"):
                self.err("E137", p.line, f"agent {a.name}: parameter '{p.name}' cannot be uncertain<image>")
            if p.default is not None:
                self.err("E137", p.line, f"agent {a.name}: image parameter '{p.name}' cannot have a default")
        if a.policy.get("explain") == "regions" and not imgs:
            self.err("E137", a.line, f"agent {a.name}: `explain with regions` points into image inputs, but it "
                                     f"takes no `image` parameter")
        n = a.policy.get("budget_images")
        if n is not None and len(imgs) > n:
            self.err("E137", a.line, f"agent {a.name} takes {len(imgs)} images, more than its `budget images {n}`")
        if any(c for c in a.contracts) and imgs:
            for _cond, _m, line in a.contracts:
                for t in _cond.iter_subtrees():
                    if t.data in ("var", "attr") and str(t.children[0]).split(".")[0] in {p.name for p in imgs}:
                        self.err("E137", line, f"agent {a.name}: a contract cannot read an image; check `result`")
                        break

    def check_contracts(self, a):
        """v1.1 `ensure`: a contract may read only `result` (its fields or .confidence) and the agent's own
        parameters, and must be deterministic: no agent calls, no parallel blocks (E134)."""
        if not a.contracts:
            return
        env = {"result": base_type(a.returns) if a.returns.startswith("uncertain<") else a.returns}
        for prm in a.params:
            env[prm.name] = prm.type
            if prm.name == "result":
                self.err("E134", a.line, f"agent {a.name}: a parameter cannot be called 'result' when the agent "
                                         f"has contracts (`result` is the agent's answer)")
        for cond, _msg, line in a.contracts:
            if any(t.data in ("call", "par_block", "par_for") for t in cond.iter_subtrees()):
                self.err("E134", line, f"agent {a.name}: `ensure` must be deterministic — it cannot call agents")
                continue
            if not any(t.data in ("var", "attr") and str(t.children[0]).split(".")[0] == "result"
                       for t in cond.iter_subtrees()):
                self.err("E134", line, f"agent {a.name}: `ensure` must check `result` (the agent's answer)")
            n0 = len(self.diags)
            self.check_condition(cond, env)
            for d in self.diags[n0:]:                    # report contract mistakes under one code
                d.code, d.msg = "E134", f"agent {a.name}: ensure: {d.msg}"

    def check_quantum(self, a):
        """quantum.* tools (v0.3.2): sane shot counts and qubit limits (v0.6: up to 1,000 qubits for hardware
        backends; the simulator's own ceiling is enforced at run time). QPU budgets must be positive."""
        HW_LIMIT = 1000
        shots, maxq = a.policy.get("shots"), a.policy.get("max_qubits")
        if shots is not None and not 1 <= shots <= 100_000:
            self.err("E123", a.line, f"agent {a.name}: shots must be between 1 and 100000")
        if maxq is not None and not 1 <= maxq <= HW_LIMIT:
            self.err("E123", a.line, f"agent {a.name}: max qubits must be between 1 and {HW_LIMIT}")
        for k in ("budget_qpu_s", "budget_qpu_usd"):
            if a.policy.get(k) is not None and a.policy[k] <= 0:
                self.err("E123", a.line, f"agent {a.name}: `budget qpu` must be greater than 0")

    # statements ---------------------------------------------------
    def check_block(self, stmts, env):
        for s in stmts:
            self.check_stmt(s, env)

    def check_stmt(self, s, env):
        line = _line(s)
        if s.data == "assign":
            target, expr = s.children
            t = self.expr_type(expr, env)
            names = [str(n) for n in target.children]
            if target.data == "multi_target":
                if expr.data != "par_block":
                    self.err("E113", line, "[a, b] = ... needs a `par { ... }` block on the right")
                    for n in names:
                        env[n] = "text"
                    return
                calls = expr.children
                if len(calls) != len(names):
                    self.err("E113", line, f"{len(names)} names but par block has {len(calls)} agents")
                for n, c in zip(names, calls):
                    self.bind(n, line, self.call_type(c, env), env)
            else:
                self.bind(names[0], line, t, env)
        elif s.data == "let_stmt":                            # v1.6: let [mut] name = expr
            mut, name, expr = s.children
            if isinstance(expr, Tree) and expr.data == "par_block" and len(expr.children) > 1:
                pass                                          # a list of results, like `x = par { … }`
            self.bind(str(name), line, self.expr_type(expr, env), env, mutable=mut is not None)
        elif s.data == "match_stmt":                          # v1.6: exhaustive match
            subj, *arms = s.children
            self.check_match(subj, self.expr_type(subj, env), arms, env, line)
        elif s.data == "if_stmt":
            cond, *rest = s.children
            self.check_condition(cond, env)
            # body / else are lists of stmts mixed; lark gives flat children with None for missing else
            for child in rest:
                if child is None:
                    continue
                if isinstance(child, Tree):
                    self.check_stmt(child, env)
        elif s.data == "emit":
            for e in s.children:
                self.expr_type(e, env)
        elif s.data == "expr_stmt":
            self.expr_type(s.children[0], env)

    def check_condition(self, cond, env):
        """Check an if-condition. An uncertain<T> value may only be compared together with a check of its
        confidence somewhere in the same condition (E117): `if risk > 0.8 and risk.confidence >= 0.7`."""
        guarded = {str(a.children[0]).split(".")[0] for a in cond.iter_subtrees() if a.data == "attr" and str(a.children[0]).endswith(".confidence")}
        for c in cond.iter_subtrees():
            if c.data == "cond":
                self.check_cond(c, env, guarded)
            elif c.data in ("contains_cond", "not_contains_cond"):
                self.expr_type(c.children[0], env)          # E103 if undefined; any type can be searched

    def check_cond(self, cond, env, guarded=()):
        left, op, right = cond.children
        for side in (left, right):
            if isinstance(side, Tree) and side.data == "attr" and not str(side.children[0]).endswith(".confidence"):
                t = self.expr_type(side, env)                 # v1.0: a field of a typed message
                if base_type(t) not in ("score", "number", "bool", "any"):
                    self.err("E110", _line(cond), f"'{side.children[0]}' is {t}, not a number — only scores and "
                                                  f"numbers can be compared")
                continue
            if isinstance(side, Tree) and side.data == "attr":
                var, _, attr = str(side.children[0]).partition(".")
                if var not in env:
                    self.err("E103", _line(cond), f"undefined variable '{var}'")
                elif var in getattr(self, "inputs", set()):
                    self.err("E118", _line(cond), f"'{var}' is a flow input, not an agent result — it has no confidence")
                elif wrap_of(env[var]):
                    self.err("E140", _line(cond), f"'{var}' is {env[var]}: unwrap it with `match` or `?` before "
                                                  f"reading .confidence")
                continue
            t = self.expr_type(side, env)
            if base_type(t) not in ("score", "number", "bool", "any"):
                name = side.children[0] if side.data == "var" else "expression"
                self.err("E110", _line(cond), f"'{name}' is {t}, not a score — only scores/numbers can be compared")
            elif t.startswith("uncertain<"):
                name = str(side.children[0]) if side.data == "var" else None
                if name is None or name not in guarded:
                    shown = name or "this uncertain value"
                    self.err("E117", _line(cond), f"'{shown}' is {t}: compare it together with its confidence, "
                                                  f"e.g. `if {shown} > 0.8 and {shown}.confidence >= 0.7` "
                                                  f"(assign the agent call to a variable first)")

    def expr_type(self, e, env):
        if isinstance(e, Token):
            return "any"
        if e.data == "call":
            return self.call_type(e, env)
        if e.data == "attr":                                  # x.confidence, or a field of a typed message
            path = str(e.children[0]).split(".")
            if path[0] in self.p.enums and path[0] not in env:   # v1.6: Verdict.Approve
                if len(path) != 2 or path[1] not in self.p.enums[path[0]]:
                    self.err("E139", _line(e), f"'{'.'.join(path)}': {path[0]} has no such variant "
                                               f"(variants: {', '.join(self.p.enums[path[0]])})")
                return path[0]
            if path[0] not in env:
                self.err("E103", _line(e), f"undefined variable '{path[0]}'")
                return "any"
            if path[1:] == ["confidence"]:
                if wrap_of(env[path[0]]):
                    self.err("E140", _line(e), f"'{path[0]}' is {env[path[0]]}: unwrap it with `match` or `?` "
                                               f"before reading .confidence")
                return "number"
            t = base_type(env[path[0]])
            for f in path[1:]:
                if t == "any":
                    return "any"
                rec = self.p.records.get(t)
                if rec is None:
                    self.err("E118", _line(e), f"'{'.'.join(path)}': only `.confidence`, or a field of a typed message, "
                                               f"can be read ({path[0]} is {env[path[0]]})")
                    return "any"
                if f not in rec:
                    self.err("E132", _line(e), f"'{'.'.join(path)}': type {t} has no field '{f}' "
                                               f"(fields: {', '.join(rec)})")
                    return "any"
                t = rec[f]
            return t
        if e.data == "var":
            n = str(e.children[0])
            if n in ("true", "false"):      # boolean literals can parse as names
                return "bool"
            if n not in env:
                self.err("E103", _line(e.children[0]), f"undefined variable '{n}'")
                return "any"
            return env[n]
        if e.data == "try_expr":                              # v1.6: value? — unwrap, or stop the flow
            inner = e.children[0]
            if isinstance(inner, Token):
                n = str(inner)
                if n not in env:
                    self.err("E103", inner.line, f"undefined variable '{n}'")
                    return "any"
                t, what = env[n], f"'{n}'"
            else:
                t, what = self.call_type(inner, env), f"{inner.children[0]}(…)"
            if t == "any":
                return "any"
            if not wrap_of(t):
                self.err("E140", _line(e), f"`?` unwraps a Result or an Option, but {what} is {t}")
                return t
            return inner_of(t)
        if e.data == "par_block":
            for c in e.children:
                self.call_type(c, env)
            return "list"
        if e.data == "consensus_block":
            return self.consensus_type(e, env)
        if e.data == "par_for":
            var, src, call = e.children
            if str(src) not in env:
                self.err("E103", src.line, f"undefined variable '{src}'")
            elif env[str(src)] not in ("list", "any"):
                self.err("E114", src.line, f"`par for` needs a list, but '{src}' is {env[str(src)]}")
            inner = dict(env)
            inner[str(var)] = "text"
            self.call_type(call, inner)
            return "list"
        if e.data in ("string",):
            return "text"
        if e.data == "number":
            return "number"
        if e.data in ("true", "false"):
            return "bool"
        if e.data == "kwarg":
            return self.expr_type(e.children[1], env)
        return "any"

    def consensus_type(self, e, env):
        """v1.2 `consensus K of { A(x), B(x), C(x) } [within T]` (E135): at least two independent agents that
        all answer the same kind of value, and a true majority quorum, so two factions can never both win.
        A numeric consensus is uncertain<score>: its confidence is the agreement, and must be checked (E117)."""
        line = _line(e)
        q_tok, *rest = e.children
        within = rest[-1] if rest and isinstance(rest[-1], Token) else None
        calls = [c for c in rest if isinstance(c, Tree)]
        n = len(calls)
        try:
            q = float(q_tok)
        except ValueError:
            q = 0
        types = [base_type(self.call_type(c, env)) for c in calls]
        names = [str(c.children[0]) for c in calls]
        if q != int(q) or not (n / 2 < q <= n):
            self.err("E135", line, f"consensus {q_tok} of {n}: the quorum must be a whole number above half "
                                   f"of the agents (between {n // 2 + 1} and {n})")
        if len(set(names)) < n and len(set(names)) == 1:
            self.err("E135", line, f"consensus needs independent agents, not {n} calls of {names[0]} "
                                   f"(use `policy {{ samples {n} }}` for repeated samples of one agent)")
        known = [t for t in types if t != "any"]
        if len(set(known)) > 1:
            self.err("E135", line, "consensus agents must answer the same kind of value, got "
                                   + ", ".join(f"{a} -> {t}" for a, t in zip(names, types)))
        kind = known[0] if known else "any"
        if wrap_of(kind):
            self.err("E135", line, f"consensus compares answers, so the agents cannot answer {kind}; have them "
                                   f"answer {inner_of(kind)}")
        if within is not None:
            if kind not in ("score", "number", "any"):
                self.err("E135", line, f"`within` sets how close numeric answers must be; these agents answer {kind}")
            elif not 0 < float(within) <= (1 if kind == "score" else float("inf")):
                self.err("E135", line, "`within` must be greater than 0 (and at most 1 for scores)")
        if kind in ("list", "json"):
            self.err("E135", line, f"consensus compares answers, so agents must answer a score, number, bool, "
                                   f"text or a typed message, not {kind}")
        return f"uncertain<{kind}>" if kind in ("score", "number") else kind

    def call_type(self, c, env):
        name_tok, args = c.children
        name = str(name_tok)
        line = name_tok.line
        arg_nodes = args.children if args is not None else []
        if name not in self.p.agents:
            hint = "it is a flow; flows orchestrate and cannot be called" if name in self.p.flows else \
                   "declare it with `agent " + name + "(...) -> type { goal \"...\" }`"
            self.err("E101", line, f"'{name}' is not an agent — in AlgoLang every unit of work is an agent ({hint})")
            for a in arg_nodes:
                self.expr_type(a, env)
            return "any"
        ag = self.p.agents[name]
        pnames = [p.name for p in ag.params]
        pos = [a for a in arg_nodes if not (isinstance(a, Tree) and a.data == "kwarg")]
        kws = [a for a in arg_nodes if isinstance(a, Tree) and a.data == "kwarg"]
        if len(pos) > len(pnames):
            self.err("E102", line, f"{name} takes {len(pnames)} argument(s) ({', '.join(pnames)}), got {len(pos)} positional")
        bound = set(pnames[: len(pos)])
        for k in kws:
            kn = str(k.children[0])
            if kn not in pnames:
                self.err("E102", line, f"{name} has no parameter '{kn}'")
            elif kn in bound:
                self.err("E102", line, f"{name}: parameter '{kn}' given twice")
            bound.add(kn)
        for p in ag.params:
            if p.name not in bound and p.default is None:
                self.err("E102", line, f"{name}: missing required argument '{p.name}'")
        ptypes = {p.name: p.type for p in ag.params}
        for i, a in enumerate(arg_nodes):
            t = self.expr_type(a, env)
            pname = str(a.children[0]) if isinstance(a, Tree) and a.data == "kwarg" else \
                (pnames[i] if i < len(pnames) else None)
            if pname in ptypes and not arg_compatible(ptypes[pname], t, self.p.records):   # v0.7: argument types
                self.err("E131", line, f"{name}: argument '{pname}' expects {ptypes[pname]}, but gets {t}"
                         + (" (unwrap it first with `match` or `?`)" if wrap_of(t) else
                            " (a text value cannot become a number; pass a score from an agent)" if
                            base_of(ptypes[pname]) == "score" else ""))
        return ag.returns


def base_of(t: str) -> str:
    return t[10:-1] if t.startswith("uncertain<") else t


def arg_compatible(param: str, arg: str, records=()) -> bool:
    """v0.7: can a value of type `arg` be passed where `param` is declared? Text accepts everything (values are
    shown to the model as text); numbers, lists, JSON and booleans must match; v1.0: a typed message only where
    its own type (or json) is declared."""
    p, a = base_of(param), base_of(arg)
    if p == a or a == "any":
        return True
    if wrap_of(p) or wrap_of(a):     # v1.6: a Result or Option is unwrapped before it is passed on
        return False
    if "image" in (p, a):            # v1.5: an image goes only where an image is declared, and only images do
        return False
    if p == "text":
        return True
    if p == "json" and a in records:
        return True
    return {"score": {"number"}, "number": {"score"}, "list": {"json"}, "json": {"list"}}.get(p, set()).__contains__(a)


# ───────────────────────── code generation ─────────────────────
def pyname(name: str) -> str:
    """Agent names may be dotted after `use … as x`; make them valid Python names."""
    return name.replace(".", "__")

def uses_try(stmts) -> bool:
    """Does a flow body use `?` anywhere (v1.6)?"""
    return any(isinstance(s, Tree) and any(True for _ in s.find_data("try_expr")) for s in stmts)


class CodeGen:
    def __init__(self, prog: Program, src_name: str):
        self.p, self.src, self.out = prog, src_name, []
        self.k = 0                       # v1.6: counter for `match` temporaries

    def w(self, line="", ind=0):
        self.out.append("    " * ind + line)

    def gen(self) -> str:
        p = self.p
        self.w(f"# Generated by algoc v{VERSION} from {self.src} — do not edit; edit the .algo source.")
        self.w("import os, sys")
        self.w(f"sys.path.insert(0, os.environ.get('ALGO_HOME') or {str(HERE)!r})")
        self.w("from algoruntime import Runtime, AgentSpec")
        self.w()
        self.w(f"rt = Runtime(program={Path(self.src).stem!r}, **globals().get('__algo_runtime__', {{}}))")
        for n, m in p.models.items():
            self.w(f"rt.model({n!r}, {m!r})")
        circuits = {c.tool: c for c in p.circuits.values()}
        for t in sorted(p.tools):
            if t in circuits:
                self.w(f"rt.circuit_tool({t!r}, {circuits[t].qasm()!r})")
            elif t in p.mcp_tools:
                self.w(f"rt.mcp_tool({t!r}, {p.mcp_tools[t]!r})")
            else:
                self.w(f"rt.tool({t!r})")
        if p.records:                    # v1.0: typed messages are validated at run time too
            self.w(f"rt.types({p.records!r})")
        if p.enums:                      # v1.6: an agent that returns an enum may only answer one of its variants
            self.w(f"rt.enums({p.enums!r})")
        for o in p.ontologies.values():  # v1.3: the context layer travels inside the program
            self.w(f"rt.register_ontology({o['name']!r}, {json.dumps(_onto_payload(o))!r})")
        if p.untrusted or p.risk or p.disclosure:
            self.w(f"rt.trust(untrusted={sorted(p.untrusted)!r}, risk={(p.risk[0] if p.risk else None)!r}, "
                   f"disclosure={p.disclosure!r})")
        self.w()
        for a in p.agents.values():
            params = [(x.name, x.type, x.default) for x in a.params]
            self.w(f"{pyname(a.name)} = rt.agent(AgentSpec(")
            wrap = wrap_of(a.returns)    # v1.6: Result<T> / Option<T> — the backend answers T, the runtime wraps it
            self.w(f"name={a.name!r}, params={params!r}, returns={inner_of(a.returns)!r},"
                   + (f" wrap={wrap!r}," if wrap else ""), 1)
            self.w(f"role={a.role!r},", 1)
            self.w(f"goal={a.goal!r},", 1)
            self.w(f"uses={a.uses!r}, model={a.model!r}, policy={a.policy!r}))", 1)
            self.w()
        for f in p.flows.values():
            args = ", ".join(x.name for x in f.params)
            self.w(f"def flow_{f.name}({args}):")
            if f.params:                  # v0.7: inputs are converted to their declared types (or rejected)
                spec = ", ".join(f"({x.name!r}, {x.type!r}, {x.name})" for x in f.params)
                self.w(f"{args}{',' if len(f.params) == 1 else ''} = rt.typed_inputs({f.name!r}, [{spec}])", 1)
            self.w(f"rt.begin_flow({f.name!r}, {{{', '.join(f'{x.name!r}: {x.name}' for x in f.params)}}})", 1)
            if uses_try(f.body):          # v1.6: `?` on an Err or None stops the flow and reports why
                self.w("try:", 1)
                self.block(f.body, 2)
                self.w("except rt.EarlyExit as _stop:", 1)
                self.w("rt.stopped(_stop)", 2)
            else:
                self.block(f.body, 1)
            self.w("return rt.end_flow()", 1)
            self.w()
        if p.flows:                     # `algo run --flow NAME` picks the flow through ALGO_FLOW
            self.w('if __name__ == "__main__":')
            self.w("import os as _os", 1)
            table = ", ".join(f"{f.name!r}: (flow_{f.name}, {[x.name for x in f.params]!r})" for f in p.flows.values())
            self.w(f"_flows = {{{table}}}", 1)
            self.w('_name = _os.environ.get("ALGO_FLOW", "main")', 1)
            self.w("if _name not in _flows:", 1)
            self.w('raise SystemExit(f"no flow named {_name}; flows: {\', \'.join(_flows)}")', 2)
            self.w("rt.cli(*_flows[_name])", 1)
        return "\n".join(self.out) + "\n"

    def block(self, stmts, ind):
        if not stmts:
            self.w("pass", ind)
        for s in stmts:
            self.stmt(s, ind)

    def stmt(self, s, ind):
        if s.data == "assign":
            target, expr = s.children
            names = [str(n) for n in target.children]
            lhs = ", ".join(names) if len(names) > 1 else names[0]
            self.w(f"{lhs} = {self.expr(expr)}", ind)
        elif s.data == "if_stmt":
            cond, *rest = s.children
            # Lark flattens: body stmts then optional else stmts; split using meta lines is fragile,
            # so we re-walk: the grammar puts stmts of 'if' then stmts of 'else'. We recover the split
            # from the original tree via helper attached during parse.
            then_b, else_b = s._split
            self.w(f"if {self.cond(cond)}:", ind)
            self.block(then_b, ind + 1)
            if else_b:
                self.w("else:", ind)
                self.block(else_b, ind + 1)
        elif s.data == "emit":
            self.w(f"rt.emit({', '.join(self.expr(e) for e in s.children)})", ind)
        elif s.data == "expr_stmt":
            self.w(self.expr(s.children[0]), ind)
        elif s.data == "let_stmt":                           # v1.6: immutability is checked by the compiler
            _mut, name, expr = s.children
            self.w(f"{name} = {self.expr(expr)}", ind)
        elif s.data == "match_stmt":                         # v1.6: exhaustive match → an if/elif chain on the tag
            subj, *arms = s.children
            self.k += 1
            m = f"_m{self.k}"
            self.w(f"{m} = {self.expr(subj)}", ind)
            first = True
            for arm in arms:
                tag, bound, body = match_arm_parts(arm)
                if tag == "_":
                    self.w("else:" if not first else "if True:", ind)
                else:
                    self.w(f"{'if' if first else 'elif'} rt.tag({m}) == {tag!r}:", ind)
                if bound:
                    self.w(f"{bound} = rt.payload({m})", ind + 1)
                if body or not bound:
                    self.block(body, ind + 1)
                first = False

    def cond(self, c):
        if c.data == "or_cond":
            return f"({self.cond(c.children[0])}) or ({self.cond(c.children[1])})"
        if c.data == "and_cond":
            return f"({self.cond(c.children[0])}) and ({self.cond(c.children[1])})"
        if c.data in ("contains_cond", "not_contains_cond"):
            neg = "not " if c.data == "not_contains_cond" else ""
            return f"{neg}rt.contains({self.expr(c.children[0])}, {_s(c.children[1])!r})"
        l, op, r = c.children
        return f"{self.operand(l)} {op} {self.operand(r)}"

    def operand(self, e):
        return f"rt.value({self.expr(e)})"

    def expr(self, e):
        if e.data == "call":
            name, args = e.children
            ag = self.p.agents[str(name)]
            arg_nodes = args.children if args is not None else []
            parts, i = [], 0
            for a in arg_nodes:
                if isinstance(a, Tree) and a.data == "kwarg":
                    parts.append(f"{a.children[0]}={self.expr(a.children[1])}")
                else:
                    parts.append(f"{ag.params[i].name}={self.expr(a)}")
                    i += 1
            return f"{pyname(str(name))}({', '.join(parts)})"
        if e.data == "var":
            n = str(e.children[0])
            return {"true": "True", "false": "False"}.get(n, n)
        if e.data == "try_expr":                 # v1.6: value? — the payload, or stop the flow
            inner = e.children[0]
            return f"rt.try_({inner if isinstance(inner, Token) else self.expr(inner)})"
        if e.data == "attr":                     # x.confidence, or v1.0 fields of a typed message
            var, *path = str(e.children[0]).split(".")
            if var in self.p.enums and len(path) == 1:   # v1.6: Verdict.Approve is the text "Approve"
                return repr(path[0])
            if path == ["confidence"]:
                return f"rt.conf({var})"
            return f"rt.field({var}, {path!r})"
        if e.data == "par_block":
            return "rt.par(" + ", ".join(f"lambda: {self.expr(c)}" for c in e.children) + ")"
        if e.data == "par_for":
            var, src, call = e.children
            return f"rt.par_map(lambda {var}: {self.expr(call)}, {src})"
        if e.data == "consensus_block":
            q, *rest = e.children
            within = rest[-1] if rest and isinstance(rest[-1], Token) else None
            calls = [c for c in rest if isinstance(c, Tree)]
            thunks = ", ".join(f"lambda: {self.expr(c)}" for c in calls)
            return f"rt.consensus({int(float(q))}, [{thunks}], within={float(within) if within is not None else None})"
        if e.data == "string":
            return repr(_s(e.children[0]))
        if e.data == "number":
            return str(e.children[0])
        if e.data == "true":
            return "True"
        if e.data == "false":
            return "False"
        raise ValueError(e.data)


def match_arm_parts(arm):
    """A `match` arm → (tag, bound name or None, body statements). Tags: Ok, Err, Some, None, a variant, or _."""
    pat, *body = [c for c in arm.children if c is not None and not isinstance(c, Token)]
    if pat.data == "pat_ctor":
        return str(pat.children[0]), str(pat.children[1]), body
    name = str(pat.children[0])
    return name.rpartition(".")[2], None, body


def split_ifs(tree: Tree, src: str):
    """Attach (then, else) statement lists to each if_stmt.

    The grammar `"if" cond "{" stmt* "}" ["else" "{" stmt* "}"]` is flattened by Lark,
    so we locate the `else` keyword in the source text by position."""
    lines = src.splitlines(keepends=True)
    offsets = [0]
    for ln in lines:
        offsets.append(offsets[-1] + len(ln))

    for node in tree.iter_subtrees():
        if node.data != "if_stmt":
            continue
        cond, *rest = node.children
        stmts = [c for c in rest if isinstance(c, Tree)]
        # find "else" between end of cond and end of node
        seg = src[node.meta.start_pos: node.meta.end_pos]
        # brace matching to find end of then-block
        depth, i, then_end = 0, seg.index("{", cond.meta.end_pos - node.meta.start_pos), None
        while i < len(seg):
            if seg[i] == "{":
                depth += 1
            elif seg[i] == "}":
                depth -= 1
                if depth == 0:
                    then_end = node.meta.start_pos + i
                    break
            i += 1
        then_b = [s for s in stmts if s.meta.start_pos < then_end]
        else_b = [s for s in stmts if s.meta.start_pos > then_end]
        node._split = (then_b, else_b)


# ───────────────────────── flow graph (for diagrams) ───────────
def flow_graph(prog: Program, flow: str = "main"):
    """Return (nodes, edges) describing data flow between agents in a flow.

    nodes: list of (id, label, kind, sub) with kind in
           input | agent | par | cond | branch | emit
    edges: list of (from_id, to_id, dashed)"""
    f = prog.flows[flow]
    nodes, edges, src = [], [], {}
    count = [0]

    def new(label, kind, sub=""):
        count[0] += 1
        nid = f"n{count[0]}"
        nodes.append((nid, label, kind, sub))
        return nid

    def vars_in(tree):
        return [str(t.children[0]).split(".")[0] for t in tree.iter_subtrees() if t.data in ("var", "attr")]

    def link(names, nid, exclude=(), dashed=False):
        for v in names:
            if v in exclude:
                continue
            for s in src.get(v, []):
                if (s, nid, dashed) not in edges:
                    edges.append((s, nid, dashed))

    def cond_text(c):
        if c.data == "or_cond":
            return f"{cond_text(c.children[0])} or {cond_text(c.children[1])}"
        if c.data == "and_cond":
            return f"{cond_text(c.children[0])} and {cond_text(c.children[1])}"
        if c.data in ("contains_cond", "not_contains_cond"):
            neg = "not " if c.data == "not_contains_cond" else ""
            return f'{text(c.children[0])} {neg}contains "{_s(c.children[1])}"'
        l, op, r = c.children
        return f"{text(l)} {op} {text(r)}"

    def text(e):
        if e.data == "try_expr":
            return f"{text(e.children[0]) if isinstance(e.children[0], Tree) else e.children[0]}?"
        if e.data == "attr":
            return str(e.children[0])
        if e.data == "var":
            return str(e.children[0])
        if e.data == "number":
            return str(e.children[0])
        if e.data == "call":
            return f"{e.children[0]}(…)"
        return e.data

    for p in f.params:
        src[p.name] = [new(p.name, "input", "flow input")]

    def walk(stmts, kind, cond_id=None, merge=False):
        def bind(n, ids):
            src[n] = (src.get(n, []) + ids) if merge else ids

        for s in stmts:
            if s.data == "let_stmt":                         # v1.6: drawn like an assignment
                s = Tree("assign", [Tree("single_target", [s.children[1]]), s.children[2]], s.meta)
            if s.data == "match_stmt":                       # v1.6: drawn like a decision with one branch per case
                subj = s.children[0]
                cid = new(f"match {text(subj)}", "cond", "decision")
                if isinstance(subj, Tree) and subj.data == "call":
                    nid = new(str(subj.children[0]), kind, "matched")
                    link(vars_in(subj), nid)
                    edges.append((nid, cid, False))
                link(vars_in(subj), cid)
                for arm in s.children[1:]:
                    tag, bound, body = match_arm_parts(arm)
                    if bound:
                        src[bound] = [cid]
                    walk(body, "branch", cid, merge=True)
                continue
            if s.data == "assign":
                target, expr = s.children
                names = [str(n) for n in target.children]
                if expr.data == "try_expr":                  # v1.6: x = Agent(…)? is drawn as the call
                    expr = expr.children[0] if isinstance(expr.children[0], Tree) else \
                        Tree("var", [expr.children[0]], expr.meta)
                if expr.data == "call":
                    nid = new(str(expr.children[0]), kind, f"→ {', '.join(names)}")
                    link(vars_in(expr), nid)
                    if cond_id:
                        edges.append((cond_id, nid, True))
                    for n in names:
                        bind(n, [nid])
                elif expr.data == "par_block":
                    ids = []
                    for i, c in enumerate(expr.children):
                        sub = f"→ {names[i]}" if target.data == "multi_target" and i < len(names) else "parallel"
                        nid = new(str(c.children[0]), "par" if kind == "agent" else kind, sub + " · par")
                        link(vars_in(c), nid)
                        if cond_id:
                            edges.append((cond_id, nid, True))
                        ids.append(nid)
                    if target.data == "multi_target":
                        for n, i in zip(names, ids):
                            bind(n, [i])
                    else:
                        bind(names[0], ids)
                elif expr.data == "consensus_block":
                    calls = [c for c in expr.children if isinstance(c, Tree)]
                    ids = []
                    for c in calls:
                        nid = new(str(c.children[0]), "par" if kind == "agent" else kind,
                                  f"consensus {expr.children[0]} of {len(calls)} → {names[0]}")
                        link(vars_in(c), nid)
                        if cond_id:
                            edges.append((cond_id, nid, True))
                        ids.append(nid)
                    bind(names[0], ids)
                elif expr.data == "par_for":
                    var, lst, call = expr.children
                    nid = new(f"{call.children[0]} × each", "par", f"par for {var} in {lst} → {names[0]}")
                    link([str(lst)] + vars_in(call), nid, exclude=(str(var),))
                    bind(names[0], [nid])
                elif expr.data == "var":
                    bind(names[0], list(src.get(str(expr.children[0]), [])))
            elif s.data == "if_stmt":
                cond = s.children[0]
                cid = new(f"if {cond_text(cond)}", "cond", "decision")
                for c in cond.iter_subtrees():
                    if c.data == "call":
                        nid = new(str(c.children[0]), kind, "in condition")
                        link(vars_in(c), nid)
                        edges.append((nid, cid, False))
                link([v for v in vars_in(cond)] + [str(a.children[0]).split(".")[0] for a in cond.iter_subtrees()
                                                    if a.data == "attr"], cid)
                then_b, else_b = s._split
                walk(then_b, "branch", cid, merge=True)
                walk(else_b, "branch", cid, merge=True)
            elif s.data == "emit":
                eid = new("emit", "emit", "flow output")
                for e in s.children:
                    if e.data == "call":                     # emit Agent(x): draw the agent too
                        nid = new(str(e.children[0]), kind, "→ emit")
                        link(vars_in(e), nid)
                        if cond_id:
                            edges.append((cond_id, nid, True))
                        edges.append((nid, eid, False))
                    else:
                        link(vars_in(e), eid)
            elif s.data == "expr_stmt":
                c = s.children[0]
                nid = new(str(c.children[0]), kind)
                link(vars_in(c), nid)

    walk(f.body, "agent")
    return nodes, edges


# ───────────────────────── driver ──────────────────────────────
def resolve_use(kind, target, base_dir: Path):
    """Find the file behind `use "x.algo"` or `use pack sector.name`."""
    if kind == "use_file":
        p = (base_dir / target)
        return p.resolve() if p.exists() else None
    rel = Path(*target.split(".")).with_suffix(".algo")
    for d in PACK_DIRS:
        if (d / rel).exists():
            return (d / rel).resolve()
    return None


def _parse(src, name, file_label):
    try:
        tree = PARSER.parse(src)
    except UnexpectedInput as e:
        ctx = e.get_context(src).rstrip()
        raise CompileError([Diag("E100", e.line, f"syntax error near column {e.column}\n{ctx}", file_label)])
    split_ifs(tree, src)
    return tree


def load_program(src, name, base_dir: Path, stack=(), file_label=None, library=False):
    """Parse a file and everything it `use`s. Returns (Program, diagnostics)."""
    tree = _parse(src, name, file_label)
    prog, diags = to_ast(tree)
    for o in prog.ontologies.values():                     # v1.3: check declarations against the data
        check_ontology_data(o, base_dir, diags, file_label)
    me = str((Path(base_dir) / name).resolve())
    for a in prog.agents.values():
        a.src = a.src or me
    for d in diags:
        d.file = file_label
    for kind, target, alias, line in prog.uses:
        if kind == "use_file" and target.startswith("pkg:"):       # v1.0: an installed, locked package
            import algopkg
            path, why = algopkg.resolve_pkg_use(target, Path(base_dir))
            if path is None:
                diags.append(Diag("E133", line, why, file_label))
                continue
        else:
            path = resolve_use(kind, target, base_dir)
        shown = f'"{target}"' if kind == "use_file" else f"pack {target}"
        if path is None:
            hint = "check the path" if kind == "use_file" else "see `algo domains` for available packs"
            diags.append(Diag("E115", line, f"cannot find {shown} ({hint})", file_label))
            continue
        if str(path) in stack:
            diags.append(Diag("E116", line, f"circular use of {shown}", file_label))
            continue
        label = target if kind == "use_file" else f"pack {target}"
        try:
            sub, sub_diags = load_program(path.read_text(encoding="utf-8"), path.name, path.parent,
                                          stack + (str(path),), label, library=True)
        except CompileError as e:
            diags += e.diags
            continue
        diags += sub_diags
        prog.imports.append(str(path))
        prog.imports += [i for i in sub.imports if i not in prog.imports]
        for m, mid in sub.models.items():
            if m in prog.models and prog.models[m] != mid:
                diags.append(Diag("E107", line, f"model '{m}' is defined differently in {shown}", file_label))
            prog.models.setdefault(m, mid)
        prog.tools |= sub.tools
        for t, srv in sub.mcp_tools.items():
            prog.mcp_tools.setdefault(t, srv)
        prog.untrusted |= sub.untrusted                  # an imported untrusted tool stays untrusted
        for oname, od in sub.ontologies.items():           # v1.3: ontologies travel with their agents
            prog.ontologies.setdefault(oname, od)
        for tname, rec in sub.records.items():            # v1.0: typed messages travel with their agents
            if tname in prog.records and prog.records[tname] != rec:
                diags.append(Diag("E132", line, f"type '{tname}' is defined differently in {shown}", file_label))
            prog.records.setdefault(tname, rec)
            prog.record_lines.setdefault(tname, 1)
        for ename, vs in sub.enums.items():                # v1.6: enums travel with their agents
            if ename in prog.enums and prog.enums[ename] != vs:
                diags.append(Diag("E138", line, f"enum '{ename}' is defined differently in {shown}", file_label))
            prog.enums.setdefault(ename, vs)
            prog.enum_lines.setdefault(ename, 1)
        for a in sub.agents.values():
            new_name = f"{alias}.{a.name}" if alias else a.name
            if new_name in prog.agents:
                diags.append(Diag("E107", line, f"agent '{new_name}' from {shown} is already defined — "
                                                f"import it with `as <name>` to keep both", file_label))
                continue
            a.name, a.origin = new_name, a.origin or label
            # v0.4: the importing program's trust rules reach imported agents too (they only add protection)
            inherit = {k: v for k, v in prog.default_policy.items() if k in TRUST_KEYS}
            if inherit:
                a.policy = merge_policy(a.policy, inherit)
            prog.agents[new_name] = a
    check_grounding(prog, diags, file_label)               # v1.3: grounded agents and certification
    # local definitions come after imports, so re-check local names against imported ones
    checker = Checker(prog)
    for d in checker.run(library=library):
        d.file = d.file or file_label
        diags.append(d)
    return prog, diags


def _run_vm(a, ir_path):
    """Run AlgoIR on the AlgoVM in this process, with the same switches as a compiled run."""
    import algoir
    for k, on in (("ALGO_LIVE", a.live), ("ALGO_INTERACTIVE", a.interactive), ("ALGO_STREAM", getattr(a, "stream", False))):
        if on:
            os.environ[k] = "1"
    if a.audit_dir:
        os.environ["ALGO_AUDIT_DIR"] = a.audit_dir
    for kv in a.arg:
        if "=" not in kv:
            print(f'✗ --arg needs name=value, e.g. --arg "topic=AI"; got: {kv}', file=sys.stderr)
            return 1
    return algoir.cli_run(ir_path, a.arg, getattr(a, "flow", "main") or "main")


def compile_source(src: str, name: str, base_dir: Path | str | None = None):
    base = Path(base_dir) if base_dir else Path.cwd()
    me = (base / name).resolve()
    prog, diags = load_program(src, name, base, stack=(str(me),))
    if diags:
        raise CompileError(sorted(diags, key=lambda d: (d.file is not None, d.file or "", d.line)))
    return CodeGen(prog, name).gen(), prog


VERSION = "1.5.0"

TEMPLATE = '''// {name}.algo — created by `algo new`
// Run it:  algo run {name}.algo --arg "topic=Your topic here"

model smart = "claude-sonnet-5-5"
model fast  = "claude-haiku-5-5"

agent Explainer(topic: text) -> text {{
    role  "Friendly professor"
    goal  "Explain {{topic}} to a first-year student in 5 sentences"
    model fast
}}

agent QuizMaker(lesson: text) -> list {{
    role  "Exam setter"
    goal  "Write three short quiz questions on this lesson: {{lesson}}"
    model fast
}}

agent Checker(lesson: text) -> score {{
    role  "Senior reviewer"
    goal  "Score this lesson 0 to 1 for accuracy: {{lesson}}"
    model smart
    policy {{
        require human when confidence < 0.70
    }}
}}

flow main(topic: text) {{
    lesson = Explainer(topic)
    [quiz, quality] = par {{ QuizMaker(lesson), Checker(lesson) }}
    if quality < 0.75 {{
        lesson = Explainer(topic)
    }}
    emit lesson, quiz
}}
'''


def _utf8_console():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:  # noqa
            pass


def doctor():
    ok = True
    def line(good, label, detail):
        nonlocal ok
        ok &= good if good is not None else True
        mark = "✓" if good else ("•" if good is None else "✗")
        print(f"  {mark} {label:<22} {detail}")
    print(f"AlgoLang {VERSION} environment check")
    v = sys.version_info
    line(v >= (3, 9), "Python", f"{v.major}.{v.minor}.{v.micro} ({sys.executable})" + ("" if v >= (3, 9) else " — need 3.9+"))
    try:
        import lark
        line(True, "lark (parser)", lark.__version__)
    except ImportError:
        line(False, "lark (parser)", "missing — run: pip install lark")
    try:
        import anthropic
        line(None, "anthropic (live mode)", anthropic.__version__)
    except ImportError:
        line(None, "anthropic (live mode)", "not installed — optional; pip install anthropic for --live")
    line(None, "ANTHROPIC_API_KEY", "set" if os.environ.get("ANTHROPIC_API_KEY") else "not set — optional; needed only for --live")
    line((HERE / "algoruntime.py").exists(), "runtime", str(HERE / "algoruntime.py"))
    try:
        compile_source((HERE / "examples" / "research_brief.algo").read_text(encoding="utf-8"), "selftest.algo")
        line(True, "compiler self-test", "examples/research_brief.algo compiles")
    except Exception as e:  # noqa
        line(False, "compiler self-test", str(e)[:80])
    print("\nReady." if ok else "\nFix the ✗ items above, then run `algo doctor` again.")
    return 0 if ok else 1


MENU = """
  AlgoLang {v} Enterprise — every unit of work is an agent

   COMMAND LINE                              ENTERPRISE
     1  Create a new program                  10  Browse 120 domain packs
     2  Run a program or domain pack          11  Batch-run a program over a CSV
     3  Check a program for errors            12  Human review queue
     4  Interactive shell                     13  Usage & governance report
     5  Environment check                     14  Verify audit chains
   GRAPHICAL                                  15  Create an enterprise project
     6  AlgoLang Studio (browser IDE)
     7  Jupyter notebook
   PROMPT-BASED
     8  Prompt UI in your browser — describe a problem, get a running solution
     9  Prompt mode in this terminal
    16  Ask AI to write a program         17  Wizard (no AI needed)
   DEVELOPER
    18  Lint every .algo file here        19  Run behaviour tests (*.algotest.json)

     0  Exit
"""


def _pick_file():
    files = sorted(Path.cwd().glob("*.algo")) + sorted((HERE / "examples").glob("*.algo"))
    if not files:
        return input("  Path to the .algo file: ").strip()
    for n, f in enumerate(files, 1):
        where = "" if f.parent == Path.cwd() else "  (example)"
        print(f"   {n}. {f.name}{where}")
    c = input("  Choose a number or type a path: ").strip()
    if c.isdigit() and 1 <= int(c) <= len(files):
        return str(files[int(c) - 1])
    return c


def menu():
    """Numbered menu shown when `algo` is typed on its own."""
    while True:
        print(MENU.format(v=VERSION))
        try:
            c = input("  Choose 0-19: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        print()
        if c == "0" or c.lower() in ("q", "exit", "quit"):
            return 0
        try:
            if c == "1":
                name = input("  Name for the new program [mylesson]: ").strip() or "mylesson"
                main(["new", name])
            elif c == "2":
                f = _pick_file()
                if f:
                    main(["run", f])
            elif c == "3":
                f = _pick_file()
                if f:
                    main(["check", f])
            elif c == "4":
                main(["shell"])
            elif c == "5":
                main(["doctor"])
            elif c == "6":
                main(["studio"])
            elif c == "7":
                main(["notebook"])
            elif c == "8":
                main(["studio", "--prompt"])
            elif c == "9":
                main(["chat"])
            elif c == "10":
                q = input("  Search (e.g. 'insurance claims') or Enter to list sectors: ").strip()
                main(["domains"] + ([q] if q else []))
            elif c == "11":
                f = _pick_file()
                csvf = input("  CSV file with one row per case: ").strip()
                if f and csvf:
                    main(["batch", f, "--input", csvf])
            elif c == "12":
                main(["review"])
            elif c == "13":
                main(["report"])
            elif c == "14":
                main(["audit", "verify", "runs"])
            elif c == "15":
                d = input("  Folder for the project [my_enterprise]: ").strip() or "my_enterprise"
                main(["init", d])
            elif c == "16":
                req = input("  Describe the AI system you want: ").strip()
                if req:
                    main(["ask", req])
            elif c == "17":
                main(["wizard"])
            elif c == "18":
                main(["dev", "lint", "."])
            elif c == "19":
                main(["dev", "test", "."])
            else:
                print("  Please type a number from 0 to 19.")
        except (EOFError, KeyboardInterrupt):
            print()
        input("\n  Press Enter to return to the menu… ")


def quantum_cli(a):
    """algo quantum list|export|run FILE [NAME]: the program's `circuit` blocks (v0.3.3)."""
    try:
        path = Path(a.file)
        _, prog = compile_source(path.read_text(encoding="utf-8"), path.name, path.parent)
    except CompileError as e:
        for d in e.diags:
            print(f"  {d}", file=sys.stderr)
        return 1
    circuits = prog.circuits
    if not circuits:
        print(f"{a.file} has no circuit blocks. Example:\n  circuit Bell {{ qubits 2  h q0  cx q0, q1  measure }}")
        return 1
    if a.name and a.name not in circuits:
        print(f"no circuit named '{a.name}' (circuits: {', '.join(circuits)})", file=sys.stderr)
        return 1
    chosen = [circuits[a.name]] if a.name else list(circuits.values())
    if a.action == "list":
        for c in chosen:
            print(f"  {c.tool:<24} {c.qubits} qubits · {len(c.ops)} gates")
        return 0
    if a.action == "export":
        for c in chosen:
            if a.out:
                Path(a.out).mkdir(parents=True, exist_ok=True)
                (Path(a.out) / f"{c.name}.qasm").write_text(c.qasm(), encoding="utf-8")
                print(f"  wrote {Path(a.out) / (c.name + '.qasm')}")
            else:
                print(c.qasm())
        return 0
    import algoquantum
    for c in chosen:
        r = algoquantum.run_qasm(c.qasm(), shots=a.shots)
        total = sum(r["counts"].values()) or 1
        print(f"{c.tool}: {r['shots']} shots on {r['qubits']} qubits · backend: {r['backend']}")
        for k, v in list(r["counts"].items())[:16]:
            print(f"  {k}  {v:>6}  {'█' * max(1, round(40 * v / total))} {v / total:.1%}")
    return 0


def main(argv=None):
    _utf8_console()
    ap = argparse.ArgumentParser(prog="algo", description=f"AlgoLang {VERSION} — every unit of work is an agent")
    ap.add_argument("--version", action="version", version=f"AlgoLang {VERSION}")
    sub = ap.add_subparsers(dest="cmd", metavar="command")
    for c, h in (("check", "check a program for errors"), ("build", "compile to Python"),
                 ("run", "compile and run a flow (main unless --flow)")):
        s = sub.add_parser(c, help=h)
        s.add_argument("file")
        if c == "build":
            s.add_argument("-o", "--out")
            s.add_argument("--ir", action="store_true", help="build AlgoIR for the AlgoVM instead of Python (v1.0)")
            s.add_argument("--sign", action="store_true", help="sign the AlgoIR with the audit key (v1.0)")
        if c == "run":
            s.add_argument("--arg", action="append", default=[], help='flow input, e.g. --arg "topic=AI ethics"')
            s.add_argument("--flow", default="main", help="which flow to run (default: main)")
            s.add_argument("--stream", action="store_true", help="show each agent's output token by token (v0.7)")
            s.add_argument("--engine", choices=["python", "vm"], default="python",
                           help="vm: run on the AlgoVM, AlgoLang's native virtual machine (v1.0)")
            s.add_argument("--live", action="store_true", help="call real Claude models (needs ANTHROPIC_API_KEY)")
            s.add_argument("--interactive", action="store_true", help="ask a human to approve low-confidence results")
            s.add_argument("--audit-dir", default=None, help="where audit logs go (default: runs/ or algo.config.json)")
            s.add_argument("--trace", nargs="?", const="1", default=None,
                           help="record a trace for `algo replay` (optionally give the file path)")
    s = sub.add_parser("new", help="create a starter program")
    s.add_argument("name")
    sub.add_parser("doctor", help="check that the environment is ready")
    sub.add_parser("notebook", help="open the AlgoLang notebook in Jupyter (installs Jupyter if needed)")
    sub.add_parser("shell", help="interactive shell: type agents line by line")
    s = sub.add_parser("studio", help="AlgoLang Studio: graphical IDE in your browser")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--no-browser", action="store_true")
    s.add_argument("--prompt", action="store_true", help="open the Prompt UI page")
    s.add_argument("--host", default="127.0.0.1", help="address to bind (default 127.0.0.1; use 0.0.0.0 only in a container)")
    s = sub.add_parser("ui", help="Prompt UI in your browser (same as studio --prompt)")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--no-browser", action="store_true")
    s.add_argument("--host", default="127.0.0.1", help="address to bind (default 127.0.0.1)")
    sub.add_parser("chat", help="prompt mode in the terminal: describe a problem in plain English")
    s = sub.add_parser("init", help="create an enterprise project (config, company tools, knowledge base)")
    s.add_argument("dir", nargs="?", default=".")
    s = sub.add_parser("domains", help="browse or search the 120 domain packs")
    s.add_argument("query", nargs="*")
    s.add_argument("--sector")
    s = sub.add_parser("pack", help="show a domain pack, or --copy it here to customise")
    s.add_argument("id")
    s.add_argument("--copy", action="store_true")
    s = sub.add_parser("batch", help="run a program over every row of a CSV, in parallel")
    s.add_argument("file", help="a .algo file or pack:<id>")
    s.add_argument("--input", required=True, help="CSV with a column per flow input")
    s.add_argument("--out")
    s.add_argument("--workers", type=int, default=8)
    s.add_argument("--live", action="store_true")
    s = sub.add_parser("review", help="human review queue: list, approve, reject")
    s.add_argument("action", nargs="?", choices=["list", "all", "approve", "reject"])
    s.add_argument("item", nargs="?")
    s.add_argument("--reviewer", default="")
    s.add_argument("--note", default="")
    s.add_argument("--override", default=None, help="approve with a corrected answer instead of the model's")
    s = sub.add_parser("audit", help="verify tamper-evident audit logs")
    s.add_argument("action", choices=["verify"])
    s.add_argument("target", nargs="?", default="runs")
    s = sub.add_parser("report", help="usage, cost and governance report from audit logs")
    s.add_argument("dir", nargs="?", default="runs")
    s.add_argument("--json", action="store_true")
    s.add_argument("--html", default=None, help="also write a cost and energy dashboard to this HTML file (v0.7)")
    s = sub.add_parser("ask", help='agentic: AI writes a program from your description')
    s.add_argument("request", nargs="+", help='what the program should do, e.g. "review research papers"')
    s.add_argument("-o", "--out", help="file to write (default: from the request)")
    s.add_argument("--run", action="store_true", help="run the program after writing it")
    sub.add_parser("wizard", help="build a program by answering questions (no AI needed)")
    # v0.3
    s = sub.add_parser("eval", help="run the eval blocks in a program (offline, live, or replayed from traces)")
    s.add_argument("file")
    s.add_argument("--live", action="store_true", help="use real Claude models")
    s.add_argument("--replay", nargs="?", const="", default=None, metavar="DIR",
                   help="answer from traces recorded by an earlier eval run (no model calls)")
    s.add_argument("--record", default=None, metavar="DIR", help="where to save traces (default runs/traces/eval)")
    s.add_argument("--only", default=None, help="run only the eval block with this name")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("replay", help="re-run a recorded trace with no model calls and show what changed")
    s.add_argument("trace")
    s.add_argument("--program", default=None, help="the .algo file to replay (default: the one in the trace)")
    s.add_argument("--lenient", action="store_true", help="answer changed calls offline instead of stopping")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("whatif", help="what-if audit: re-run a recorded decision with an input changed (v1.1)")
    s.add_argument("target", help="a trace (.trace.json) or an .algo program (then give its inputs with --arg)")
    s.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="give an input a new value")
    s.add_argument("--swap", action="append", default=[], metavar="OLD=NEW",
                   help="replace a word or phrase in every text input (e.g. --swap he=she)")
    s.add_argument("--arg", action="append", default=[], metavar="NAME=VALUE", help="inputs, when TARGET is a program")
    s.add_argument("--flow", default=None)
    s.add_argument("--program", default=None, help="the .algo file (default: the one in the trace)")
    s.add_argument("--live", action="store_true", help="re-compute changed calls with real models")
    s.add_argument("--expect", choices=["same", "changed"], default=None,
                   help="fail (exit 1) unless the decision is the same / changed: a fairness test for CI")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("diff", help="governance diff: what two versions of a program change in policy (v1.1)")
    s.add_argument("old", help="the earlier .algo file (or git:REV:path)")
    s.add_argument("new", help="the later .algo file")
    s.add_argument("--fail-on", choices=["loosened", "any", "never"], default="loosened",
                   help="exit 1 when governance is loosened (default), on any change, or never")
    s.add_argument("--json", action="store_true")
    s.add_argument("--markdown", action="store_true", help="a Markdown report for a pull-request comment")
    for nm in ("onto", "ontology"):              # v1.4: AlgoOnto™ (`algo onto`, also `algo ontology`)
        s = sub.add_parser(nm, help="AlgoOnto™ ontology as code: discover, certify, check, ask, validate, snapshot, "
                                    "drift, export, graph" if nm == "onto" else "same as `algo onto`", add_help=False)
        s.add_argument("rest", nargs=argparse.REMAINDER)
    s = sub.add_parser("redteam", help="adversarial testing: personal data, forbidden values, tool injection, "
                                         "denial of wallet (v1.2)")
    s.add_argument("file")
    s.add_argument("--arg", action="append", default=[], metavar="NAME=VALUE", help="a realistic case to attack")
    s.add_argument("--flow", default="main")
    s.add_argument("--fail-on", choices=["high", "medium", "low", "any", "never"], default="high",
                   help="exit 1 when a finding of this severity or worse is found (default: high)")
    s.add_argument("--json", action="store_true")
    s.add_argument("--markdown", default=None, metavar="FILE", help="also write a Markdown report")
    s = sub.add_parser("explain", help="decision notice for the person affected, from a trace and the audit log (v1.2)")
    s.add_argument("target", help="a trace (.trace.json), or an .algo program to run now (with --arg)")
    s.add_argument("--arg", action="append", default=[], metavar="NAME=VALUE")
    s.add_argument("--flow", default=None)
    s.add_argument("--audit", default=None, help="the audit log (default: next to the trace's folder)")
    s.add_argument("--contact", default=None, help="where people can ask for review (or config \"notice\": {\"contact\"})")
    s.add_argument("--organisation", default=None)
    s.add_argument("--html", default=None, metavar="FILE", help="write the notice as a web page")
    s.add_argument("--md", default=None, metavar="FILE", help="write the notice as Markdown")
    s.add_argument("--json", action="store_true")
    s = sub.add_parser("pkg", help="packages: init, build, publish, search, install, list, verify (v1.0)")
    s.add_argument("action", choices=["init", "build", "publish", "search", "install", "list", "verify"])
    s.add_argument("rest", nargs="*")
    s.add_argument("--registry", default=None, help="registry folder or URL (default: algo.config.json registry.url)")
    s.add_argument("--out", default="dist")
    s.add_argument("--name", default=None)
    s.add_argument("--version", dest="pkg_version", default="1.0.0")
    s = sub.add_parser("mcp", help="MCP: list or call a server's tools, or serve your flows as an MCP server (v0.7)")
    s.add_argument("action", choices=["servers", "list", "call", "serve"])
    s.add_argument("rest", nargs="*", help="list/call: SERVER [TOOL] [JSON]; serve: FILE.algo …")
    s.add_argument("--http", default=None, help="serve: Streamable HTTP on this port instead of stdio")
    s.add_argument("--host", default="127.0.0.1", help="serve: HTTP host (default 127.0.0.1)")
    s.add_argument("--agents", action="store_true", help="serve: also expose every agent as a tool")
    s.add_argument("--live", action="store_true", help="serve: call real models")
    s.add_argument("--audit-dir", default=None)
    sub.add_parser("lsp", help="language server for editors (VS Code, Neovim …) over stdio")
    # v0.4 Trustworthy AI
    s = sub.add_parser("card", help="AI system card (Markdown + JSON) generated from the source")
    s.add_argument("files", nargs="+")
    s.add_argument("--out", default=None, help="folder for the cards (default: next to each program)")
    s.add_argument("--check", action="store_true", help="fail if a committed card is missing or out of date")
    s = sub.add_parser("trust", help="trust report: 10 trustworthy-AI properties with evidence")
    s.add_argument("action", choices=["report"])
    s.add_argument("paths", nargs="+", help=".algo files or folders")
    s.add_argument("--html", default=None, help="also write an HTML report to this file")
    s.add_argument("--json", action="store_true")
    s.add_argument("--no-evals", action="store_true", help="do not run eval blocks (faster, less evidence)")
    s = sub.add_parser("evidence", help="signed evidence pack for auditors: export | verify")
    s.add_argument("action", choices=["export", "verify"])
    s.add_argument("target", help="program (.algo) to export, or pack (.zip) to verify")
    s.add_argument("--out", default=None)
    s.add_argument("--no-evals", action="store_true")
    s = sub.add_parser("keys", help="Ed25519 audit signing key: init | show")
    s.add_argument("action", nargs="?", default="show", choices=["init", "show"])
    s = sub.add_parser("retention", help="apply the organisation's retention limits to audit logs and traces")
    s.add_argument("--dry-run", action="store_true")
    s = sub.add_parser("pulse", help="AlgoPulse event engine: serve | publish | topics | tail", add_help=False)
    s.add_argument("pulse_args", nargs=argparse.REMAINDER)
    s = sub.add_parser("quantum", help="quantum circuits in a program: list, export to OpenQASM, or run one")
    s.add_argument("action", choices=["list", "export", "run"])
    s.add_argument("file")
    s.add_argument("name", nargs="?", help="circuit name (export: all circuits when omitted)")
    s.add_argument("--shots", type=int, default=None)
    s.add_argument("--out", default=None, help="export: folder for the .qasm files (default: print them)")
    s = sub.add_parser("stream", help="real-time: run a flow for every event on an AlgoPulse topic (or a file, offline)")
    s.add_argument("file")
    s.add_argument("--name", default=None, help="which stream block to run (if the program has several)")
    s.add_argument("--input", default=None, help="offline: read events from a JSON Lines file")
    s.add_argument("--pulse", action="store_true", help="use the AlgoPulse bus named in the stream block")
    s.add_argument("--produce", default=None, metavar="EVENTS", help="with --pulse: publish a JSON Lines file to the source topic and exit")
    s.add_argument("--max", type=int, default=None, help="stop after this many events")
    s.add_argument("--idle", type=float, default=None, help="with --pulse: stop after this many seconds without events")
    s.add_argument("--live", action="store_true", help="call real Claude models (default: offline mock backend)")
    s.add_argument("--out", default=None, help="offline: folder for result topics (default runs/streams/<name>)")
    s.add_argument("--json", action="store_true")
    import algodev
    algodev.add_parser(sub)
    a = ap.parse_args(argv)

    if a.cmd is None:
        return menu()
    if a.cmd in ("eval", "replay"):
        import algoeval
        if a.cmd == "eval":
            return algoeval.cli_eval(a.file, live=a.live, replay=a.replay, record=a.record, only=a.only, as_json=a.json)
        return algoeval.cli_replay(a.trace, program=a.program, strict=not a.lenient, as_json=a.json)
    if a.cmd == "whatif":
        import algowhatif
        return algowhatif.cli(a.target, sets=a.set, swaps=a.swap, args=a.arg, flow=a.flow, program=a.program,
                              live=a.live, expect=a.expect, as_json=a.json)
    if a.cmd == "diff":
        import algodiff
        return algodiff.cli(a.old, a.new, fail_on=a.fail_on, as_json=a.json, markdown=a.markdown)
    if a.cmd in ("onto", "ontology"):
        import algoonto
        return algoonto.cli(a.rest)
    if a.cmd == "redteam":
        import algoredteam
        return algoredteam.cli(a.file, args=a.arg, flow=a.flow, fail_on=a.fail_on, as_json=a.json, markdown=a.markdown)
    if a.cmd == "explain":
        import algoexplain
        return algoexplain.cli(a.target, args=a.arg, flow=a.flow, audit=a.audit, contact=a.contact,
                               organisation=a.organisation, as_json=a.json, html_out=a.html, md_out=a.md)
    if a.cmd == "pkg":
        import algopkg
        return algopkg.cli(a.action, a.rest, registry=a.registry, out=a.out, name=a.name, version=a.pkg_version)
    if a.cmd == "mcp":
        if a.action == "serve":
            import algoserve
            return algoserve.cli(a.rest, http=a.http, host=a.host, agents=a.agents, live=a.live, audit_dir=a.audit_dir)
        import algomcp
        r = list(a.rest) + [None, None, None]
        return algomcp.cli(a.action, r[0], r[1], r[2] or "{}")
    if a.cmd == "pulse":
        import algopulse
        return algopulse.cli(a.pulse_args or ["--help"])
    if a.cmd == "quantum":
        return quantum_cli(a)
    if a.cmd == "stream":
        import algostream
        return algostream.cli(a.file, name=a.name, input_path=a.input, pulse=a.pulse, produce=a.produce,
                              max_events=a.max, idle=a.idle, live=a.live, as_json=a.json, out_dir=a.out)
    if a.cmd in ("card", "trust", "evidence", "keys", "retention"):
        import algoassure as T
        if a.cmd == "card":
            return T.cli_card(a.files, a.out, a.check)
        if a.cmd == "trust":
            return T.cli_report(a.paths, a.html, a.json, a.no_evals)
        if a.cmd == "evidence":
            return T.cli_evidence(a.action, a.target, a.out, a.no_evals)
        if a.cmd == "keys":
            return T.cli_keys(a.action)
        return T.cli_retention(a.dry_run)
    if a.cmd == "lsp":
        import algolsp
        return algolsp.main()
    if a.cmd == "dev":
        return algodev.dispatch(a)
    if a.cmd == "shell":
        import algoshell
        algoshell.main()
        return 0
    if a.cmd in ("studio", "ui"):
        import algostudio
        algostudio.serve(a.port, not a.no_browser, page="prompt" if (a.cmd == "ui" or a.prompt) else "",
                         host=a.host)
        return 0
    if a.cmd in ("chat", "init", "domains", "pack", "batch", "review", "audit", "report"):
        import algocli_ext as X
        if a.cmd == "chat":
            return X.cmd_chat()
        if a.cmd == "init":
            return X.cmd_init(a.dir)
        if a.cmd == "domains":
            return X.cmd_domains(" ".join(a.query) or None, a.sector)
        if a.cmd == "pack":
            return X.cmd_pack(a.id, a.copy)
        if a.cmd == "batch":
            return X.cmd_batch(a.file, a.input, a.out, a.workers, a.live)
        if a.cmd == "review":
            return X.cmd_review(a.action if a.action in ("approve", "reject") else None, a.item,
                                a.reviewer, a.note, show_all=a.action == "all", override=a.override)
        if a.cmd == "audit":
            return X.cmd_audit_verify(a.target)
        if a.cmd == "report":
            return X.cmd_report(a.dir, a.json, a.html)
    if a.cmd == "ask":
        import algoagent
        name = algoagent.ask_cli(" ".join(a.request), a.out)
        if name and a.run:
            return main(["run", name])
        if name:
            print(f'  next:  algo run {name}')
        return 0 if name else 1
    if a.cmd == "wizard":
        import algoagent
        name, inp = algoagent.wizard()
        if input("Run it now? (y/n) [y]: ").strip().lower() in ("", "y", "yes"):
            value = input(f"Value for {inp}: ").strip() or "an example"
            return main(["run", name, "--arg", f"{inp}={value}"])
        print(f'  next:  algo run {name} --arg "{inp}=..."')
        return 0
    if a.cmd == "doctor":
        return doctor()
    if a.cmd == "notebook":
        nb = HERE / "AlgoLang_Notebook.ipynb"
        try:
            import notebook  # noqa: F401
        except ImportError:
            print("→ installing Jupyter Notebook (one time, takes a minute)…")
            rc = subprocess.call([sys.executable, "-m", "pip", "install", "--quiet", "notebook", "graphviz"])
            if rc != 0:
                print("✗ could not install Jupyter — check your internet connection", file=sys.stderr)
                return rc
        print(f"→ opening {nb.name} in your browser (press Ctrl+C here to stop Jupyter)")
        return subprocess.call([sys.executable, "-m", "notebook", str(nb)], cwd=str(HERE))
    if a.cmd == "new":
        p = Path(a.name if a.name.endswith(".algo") else a.name + ".algo")
        if p.exists():
            print(f"✗ {p} already exists", file=sys.stderr)
            return 1
        p.write_text(TEMPLATE.format(name=p.stem), encoding="utf-8")
        print(f"✓ created {p}\n  next:  algo run {p} --arg \"topic=Neural networks\"")
        return 0

    path = Path(a.file)
    from_pack = False
    if a.cmd == "run" and path.name.endswith(".algoir.json"):      # v1.0: run a built program on the AlgoVM
        return _run_vm(a, path)
    if not path.exists():
        import algocli_ext
        found = algocli_ext.resolve_program(a.file)
        if not found:
            print(f"✗ file not found: {path} (for a domain pack use pack:<id>, see `algo domains`)", file=sys.stderr)
            return 1
        path, from_pack = found, True
    src = path.read_text(encoding="utf-8")
    try:
        code, prog = compile_source(src, path.name, path.resolve().parent)
    except CompileError as e:
        print(f"✗ {path.name}: {len(e.diags)} error(s)", file=sys.stderr)
        for d in e.diags:
            print("  " + str(d), file=sys.stderr)
        return 1

    if a.cmd == "check":
        print(f"✓ {path.name}: {len(prog.agents)} agents, {len(prog.flows)} flow(s), "
              f"{len(prog.tools)} tool(s) — no errors")
        return 0

    build_dir = (Path.cwd() if from_pack else path.resolve().parent) / "build"
    if a.cmd == "build" and getattr(a, "ir", False):                # v1.0: AlgoIR, the portable program format
        import algoir
        doc = algoir.to_ir(prog, path.stem, src)
        if a.sign:
            doc = algoir.sign(doc)
        out = Path(a.out or (build_dir / (path.stem + ".algoir.json")))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"✓ built {path.name} → {out}  (AlgoIR v{algoir.IR_VERSION}, sha256 {doc['sha256'][:16]}…"
              f"{', signed ' + doc['signature']['kid'] if a.sign else ''})")
        return 0
    if a.cmd == "run" and getattr(a, "engine", "python") == "vm":
        import algoir
        tmp = build_dir / (path.stem + ".algoir.json")
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(json.dumps(algoir.to_ir(prog, path.stem, src), ensure_ascii=False), encoding="utf-8")
        return _run_vm(a, tmp)
    out = Path(getattr(a, "out", None) or (build_dir / (path.stem + ".py")))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(code, encoding="utf-8")
    if a.cmd == "build":
        print(f"✓ compiled {path.name} → {out}")
        return 0

    env = dict(os.environ)
    env["ALGO_HOME"] = str(HERE)
    env["PYTHONIOENCODING"] = "utf-8"
    if a.audit_dir:
        env["ALGO_AUDIT_DIR"] = a.audit_dir
    if a.live:
        env["ALGO_LIVE"] = "1"
    if a.interactive:
        env["ALGO_INTERACTIVE"] = "1"
    if getattr(a, "stream", False):
        env["ALGO_STREAM"] = "1"
    if a.trace:
        env["ALGO_TRACE"] = a.trace if a.trace == "1" else str(Path(a.trace).resolve())
        env["ALGO_SOURCE"] = str(path.resolve())
    for kv in a.arg:
        if "=" not in kv:
            print(f'✗ --arg needs name=value, e.g. --arg "topic=AI"; got: {kv}', file=sys.stderr)
            return 1
    flow = getattr(a, "flow", "main") or "main"
    if flow not in prog.flows:
        print(f"✗ {path.name} has no flow named {flow}. Its flows: {', '.join(prog.flows)}", file=sys.stderr)
        return 1
    env["ALGO_FLOW"] = flow
    inputs = [p.name for p in prog.flows[flow].params]
    unknown = [kv.split("=", 1)[0] for kv in a.arg if kv.split("=", 1)[0] not in inputs]
    if unknown:
        hint = " ".join(f'--arg "{n}=..."' for n in inputs) or "(it takes no inputs)"
        print(f"✗ {path.name} has no input named {', '.join(unknown)}. Its inputs: {', '.join(inputs) or 'none'}\n"
              f"  try:  algo run {a.file} {hint}", file=sys.stderr)
        return 1
    cmd = [sys.executable, str(out)] + [f"--{kv}" for kv in a.arg]
    return subprocess.call(cmd, env=env)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:            # output piped into `head` etc.
        try:
            sys.stdout = open(os.devnull, "w")
        finally:
            sys.exit(0)
