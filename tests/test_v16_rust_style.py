"""AlgoLang v1.6: Rust-style enums, Result<T>, Option<T>, exhaustive `match`, the `?` operator and `let` / `let mut`."""
import json

import pytest

import algoir
import algolang as al
import algoruntime as rt
from algoc import CompileError, compile_source
from conftest import ROOT

EXAMPLE = (ROOT / "examples" / "rust_style.algo").read_text(encoding="utf-8")
CLAIM = "Rear-end collision in Pune on 3 March, bumper and boot lid damaged, policy MH-20931"

HEAD = '''
enum Verdict { Approve, Reject, Investigate }
agent Fetch(x: text) -> Result<text> { goal "Fetch {x}" }
agent Find(x: text) -> Option<score> { goal "Find {x}" }
agent Decide(x: text) -> Verdict { goal "Decide {x}" }
agent Use(v: text) -> text { goal "Use {v}" }
agent Score(x: text) -> score { goal "Score {x}" }
'''


def codes(src):
    with pytest.raises(CompileError) as e:
        compile_source(src, "t.algo")
    return [d.code for d in e.value.diags]


def ok(src):
    compile_source(src, "t.algo")


def flow(body):
    return HEAD + "flow main(x: text) {\n" + body + "\n}\n"


# ── the example ──────────────────────────────────────────────────────────────
def test_example_runs_the_same_on_python_and_the_algovm():
    prog = al.compile(EXAMPLE, "rust_style")
    a = prog.run(claim=CLAIM)
    assert a.ok and len(a.values) == 2
    doc = algoir.to_ir(prog._prog, "rust_style", EXAMPLE)
    assert doc["enums"] == {"Verdict": ["Approve", "Reject", "Investigate"]}
    extract = next(x for x in doc["agents"] if x["name"] == "Extract")
    assert extract["returns"] == "text" and extract["wrap"] == "result"
    b = algoir.IRProgram(doc).run(claim=CLAIM)
    assert b.ok and b.values == a.values


def test_an_enum_answer_is_one_of_its_variants():
    res = al.compile(EXAMPLE, "rust_style").run(claim=CLAIM)
    decide = next(c for c in res.calls if c["agent"] == "Decide")
    assert decide["output"] in ("Approve", "Reject", "Investigate")


def test_check_variant_forgives_case_and_quotes_but_nothing_else():
    vs = ["Approve", "Reject"]
    assert rt.check_variant(' "approve". ', "Verdict", vs) == "Approve"
    assert rt.check_variant("Verdict.Reject", "Verdict", vs) == "Reject"
    with pytest.raises(rt.MessageTypeError):
        rt.check_variant("Maybe", "Verdict", vs)


def test_older_programs_compile_to_the_same_algoir():
    src = 'agent A(x: text) -> text { goal "Do {x}" }\nflow main(x: text) { emit A(x) }\n'
    doc = algoir.to_ir(al.compile(src, "t")._prog, "t", src)
    assert "enums" not in doc and "wrap" not in doc["agents"][0]


# ── Result, Option and `?` at run time ─────────────────────────────────────────
RESULT_FLOW = '''
agent Fetch(x: text) -> Result<text> {
    goal "Fetch everything about {x}"
    policy { budget tokens 5 }
}
flow main(x: text) {
    match Fetch(x) {
        Ok(v)  => { emit "ok", v }
        Err(e) => { emit "failed", e }
    }
}
'''


def test_a_failure_becomes_err_and_match_handles_it():
    res = al.compile(RESULT_FLOW, "r").run(x="claims")
    assert res.ok
    assert res.values[0] == "failed" and "budget" in res.values[1]


def test_question_mark_stops_the_flow_and_reports_why():
    src = RESULT_FLOW.split("flow main")[0] + '''
flow main(x: text) {
    let v = Fetch(x)?
    emit "never reached", v
}
'''
    for res in (al.compile(src, "r").run(x="claims"),
                algoir.IRProgram(algoir.to_ir(al.compile(src, "r")._prog, "r", src)).run(x="claims")):
        assert not res.ok and res.status == "stopped"
        assert res.values == [res.problem] and res.problem.startswith("Err: ") and "budget" in res.problem
        assert res.stats["stopped"] == 1
    audit = [json.loads(x) for x in open(res.audit_path, encoding="utf-8")]
    assert any(r.get("status") == "stopped" and "`?` on Err" in r.get("reason", "") for r in audit)
    assert rt.verify_audit(res.audit_path)["ok"]                    # the stop is part of the hash chain


class NoneBackend:
    """Answers 'no answer' for every agent, like a model that found nothing."""
    name = "mock"

    def complete(self, spec, model, prompt, goal, sample=0):
        return None, 0.9, 40, []


def test_option_none_is_an_answer_not_a_failure():
    src = '''
agent Find(x: text) -> Option<text> { goal "Find the policy number in {x}" }
flow main(x: text) {
    match Find(x) {
        Some(n) => { emit n }
        None    => { emit "no policy number" }
    }
}
'''
    res = al.compile(src, "o").run(x="a claim", backend=NoneBackend())
    assert res.ok and res.values == ["no policy number"]
    assert rt.answer_format(rt.AgentSpec("Find", [], "text", wrap="option")).endswith("instead of guessing")


def test_outcome_values_print_and_unwrap():
    r = rt.Result(value=0.8, confidence=0.9, agent="A", call_id="c")
    assert rt.Runtime.value(rt.Outcome("Ok", r)) == 0.8 and rt.Runtime.conf(rt.Outcome("Some", r)) == 0.9
    assert str(rt.Outcome("Err", "timeout")) == "Err: timeout" and rt.Runtime.value(rt.Outcome("None")) is None
    with pytest.raises(rt.EarlyExit):
        rt.Runtime.try_(None, rt.Outcome("None", None, "Find"))


def test_enum_flow_inputs_are_checked_at_the_door():
    src = 'enum Tier { Gold, Silver }\nagent A(t: Tier) -> text { goal "Greet a {t} member" }\n' \
          'flow main(t: Tier) { emit A(t) }\n'
    prog = al.compile(src, "e")
    assert prog.run(t="gold").ok
    bad = prog.run(t="Platinum")
    assert not bad.ok and "expected one of Gold, Silver" in bad.problem


# ── compile-time checks ──────────────────────────────────────────────────────
def test_well_formed_programs_compile():
    ok(EXAMPLE)
    ok(flow('''
    let r = Fetch(x)
    match r { Ok(v) => { emit Use(v) } Err(e) => { emit e } }
    match Find(x) { Some(s) => { if s > 0.5 { emit s } } None => { } }
    match Decide(x) { Verdict.Approve => { emit "yes" } _ => { emit "no" } }
    let mut n = Score(x)
    n = Score(x)
    let n = "shadowed"
    emit Use(Fetch(x)?), n, Verdict.Reject'''))


@pytest.mark.parametrize("decl", [
    "enum Verdict { Approve, Reject }",                         # same name twice (E138 with HEAD's Verdict)
    "enum Flag { On }",                                         # a single answer is not a choice
    "enum Answer { Yes, None }",                                # reserved variant name
    "enum Answer { Yes, No, Yes }",                             # variant twice
    "enum text { A, B }",                                       # clashes with a type
    "enum Tag { A, B }\ntype Msg { t: Tag }",                   # enum fields are not supported yet
])
def test_bad_enums_are_e138(decl):
    assert "E138" in codes(HEAD + decl + '\nflow main(x: text) { emit Use(x) }\n')


@pytest.mark.parametrize("body", [
    "match Decide(x) { Approve => { } Reject => { } }",                       # Investigate is missing
    "match Fetch(x) { Ok(v) => { } }",                                         # Err is missing
    "match Find(x) { Some(v) => { } }",                                        # None is missing
    "match Decide(x) { Approve => { } Maybe => { } _ => { } }",                # no such variant
    "match Decide(x) { Approve => { } Approve => { } _ => { } }",              # the same case twice
    "match Fetch(x) { Some(v) => { } None => { } }",                           # Option cases on a Result
    "match Decide(x) { _ => { } Approve => { } }",                             # unreachable after _
    "match Score(x) { _ => { } }",                                             # a score cannot be matched
    "match Decide(x) { Other.Approve => { } _ => { } }",                       # variant of another enum
])
def test_bad_matches_are_e139(body):
    assert "E139" in codes(flow(body))


@pytest.mark.parametrize("body", [
    "emit Score(x)?",                                                          # ? on a plain score
    "let r = Fetch(x)\nif r.confidence > 0.5 { emit r }",                     # unwrap before .confidence
])
def test_misused_result_and_option_are_e140(body):
    assert "E140" in codes(flow(body))


def test_result_and_option_cannot_be_inputs_or_nested():
    assert "E140" in codes('agent A(x: Result<text>) -> text { goal "a {x}" }\nflow main(x: text) { emit x }')
    assert "E140" in codes('agent A(x: text) -> Result<Option<text>> { goal "a {x}" }\nflow main(x: text) { emit x }')
    assert "E140" in codes('agent A(x: text) -> text { goal "a {x}" }\nflow main(x: Option<text>) { emit x }')


def test_a_result_must_be_unwrapped_before_it_is_passed_on():
    with pytest.raises(CompileError) as e:
        compile_source(flow("emit Use(Fetch(x))"), "t.algo")
    d = next(d for d in e.value.diags if d.code == "E131")
    assert "unwrap it first" in d.msg


@pytest.mark.parametrize("body", [
    "let a = Score(x)\na = Score(x)",                                          # `let` cannot change
    "let mut a = Score(x)\na = Use(x)",                                        # `let mut` keeps its type
    "match Fetch(x) { Ok(v) => { v = \"changed\" } Err(e) => { } }",           # pattern bindings are immutable
])
def test_immutable_bindings_are_e141(body):
    assert "E141" in codes(flow(body))


def test_plain_assignment_keeps_working_as_before():
    ok(flow("a = Score(x)\na = Score(x)\nemit a"))
