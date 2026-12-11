<p align="center">
  <a href="https://github.com/drssnaiml1-cell/algolang"><img src="docs/images/header/wordmark.svg" alt="AlgoLang" width="460"></a>
</p>

<p align="center">
  <img src="docs/images/header/works-with.svg" alt="Works with Claude, Model Context Protocol, Qiskit and OpenQASM, Jupyter and Colab, Ed25519 and ML-DSA" width="760">
</p>

<p align="center">
  <a href="https://www.algoprofessor.com"><b>AlgoProfessor AI R&amp;D Solutions</b></a> · Hyderabad, India · Designed by <b>Dr. S. Satyanarayana</b>
</p>

<h3 align="center">Your AI agents make decisions nobody can check. AlgoLang makes every decision governed, explained, signed and tested before it ships.</h3>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-0B1F3A" alt="License: Apache 2.0"></a>
  <a href="https://github.com/drssnaiml1-cell/algolang/releases/latest"><img src="https://img.shields.io/github/v/release/drssnaiml1-cell/algolang?label=version&color=C9A227" alt="Version"></a>
  <img src="https://img.shields.io/badge/python-%E2%89%A5%203.9-0B1F3A" alt="Python 3.9 or later">
  <a href="https://github.com/drssnaiml1-cell/algolang/actions/workflows/ci.yml"><img src="https://github.com/drssnaiml1-cell/algolang/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/runs%20on-Windows%20%C2%B7%20Linux%20%C2%B7%20macOS%20%C2%B7%20Colab-0B1F3A" alt="Runs on Windows, Linux, macOS and Colab">
  <a href="https://drssnaiml1-cell.github.io/algolang/"><img src="https://img.shields.io/badge/website-playground%20%C2%B7%20registry-C9A227" alt="Website"></a>
</p>

<p align="center">
  <a href="https://github.com/drssnaiml1-cell/algolang/releases/latest"><img src="docs/images/header/card-release.svg" alt="Latest release: AlgoLang 1.5.0" width="300"></a>
  &nbsp;
  <a href="#v10-native-runtime-and-ecosystem"><img src="docs/images/header/card-verified.svg" alt="Verified in CI: 227 programs give identical results on the AlgoVM" width="300"></a>
</p>

<table>
<tr>
<td width="50%"><img src="docs/images/header/terminal.svg" alt="AlgoLang toolchain: compile check, fairness and robustness evals, an AlgoIR build, and a run where a credit committee result is escalated to a person" width="100%"></td>
<td width="50%"><img src="docs/images/header/growth.svg" alt="AlgoLang growth by release, from the git tags: enterprise applications grew from 9 to 22 and test modules from 11 to 18" width="100%"></td>
</tr>
</table>

<p align="center">
  <a href="#quick-start">Quick Start</a> •
  <a href="#2-design-principles">How It Works</a> •
  <a href="#6-enterprise-applications">Applications</a> •
  <a href="#call-for-enterprise-application-developers"><b>Call for developers</b></a> •
  <a href="#8-quantum-applications">Quantum AI</a> •
  <a href="docs/AlgoLang_Documentation_v1.4.pdf">Documentation</a> •
  <a href="#13-roadmap-from-v01-to-v10-and-beyond">Roadmap</a> •
  <a href="#15-author-and-licence">License</a>
</p>

<p align="center">
  Every AI decision your company makes today is a black box. It cannot say why, nobody can prove it was fair,<br>and when it goes wrong there is no record. AlgoLang turns agents into programs a compiler can check,<br>a person can review and an auditor can verify.
</p>

<p align="center">
  <a href="https://www.algoprofessor.com"><img src="docs/images/algolang-hero.svg" alt="AlgoLang: an order event from AlgoPulse flows through parallel Quote and Limits agents, a deterministic BREACH guard, and an uncertain RiskGate agent with a human gate; every call is written to a hash-chained audit log" width="100%"></a>
</p>

**Current version: 1.5.0** (AlgoVision™: trustworthy vision-language models, with `image` inputs, metadata stripping, region-grounded explanations, image budgets and image provenance; v1.4 AlgoOnto™: ontology as code on SQLite, DuckDB and PostgreSQL, with drift, OWL/JSON-LD export and a graph view; with v1.2 consensus, red team and decision notices; v1.1 agent contracts, what-if audits and governance diff; v1.0 typed messages, AlgoIR and the AlgoVM, signed packages and Studio single sign-on; v0.7 Interoperability, v0.6 Quantum AI, v0.5 domain applications and v0.4 Trustworthy AI) · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [50 Sample Programs (PDF)](docs/AlgoLang_50_Sample_Programs.pdf) · [Language manual (PDF)](docs/AlgoLang_Documentation_v1.4.pdf) · Presentation: [PDF](docs/presentation/AlgoLang_Presentation.pdf) · [PowerPoint](docs/presentation/AlgoLang_Presentation.pptx) · [LaTeX source](docs/presentation/AlgoLang_Presentation.tex)

AlgoLang has **no functions**. Every unit of work is an `agent` with a role, a goal, explicit tools, a model and a policy. A `flow` is the only other construct, and it can do just four things:

- call agents
- run them in parallel
- branch on a score
- emit results

## AlgoLang at a glance

```mermaid
flowchart TB
    subgraph DOORS["① Five ways in — one engine"]
        direction LR
        CLI["⌨️ algo CLI"] ~~~ STU["🖥️ Studio"] ~~~ PUI["💬 Prompt UI"] ~~~ SDK["🐍 Python SDK"] ~~~ LSP["🧩 VS Code · LSP"]
    end
    subgraph COMPILER["② Compiler · algoc.py — unsafe programs never run"]
        direction LR
        SRC[".algo source"] --> PARSE["Lark grammar"] --> AST["AST"] --> CHK{{"Checker · E100–E137"}} --> GEN["Python code"]
    end
    subgraph RUNTIME["③ Runtime · algoruntime.py — every call governed"]
        direction LR
        POL["policies · budgets<br/>$ ₹ Wh CO₂"] --> CALL(("agent<br/>call")) --> GATE{"confidence<br/>≥ gate?"}
        GATE -- yes --> OUT["emit"]
        GATE -- no --> HUM["👤 review queue"]
        CALL --> AUD[("hash-chained<br/>audit log")]
    end
    subgraph WORLD["④ Connected systems"]
        direction LR
        LLM["Claude · mock · replay"] ~~~ MCP["MCP tool servers"] ~~~ KAF["⚡ AlgoPulse™<br/>real-time events"] ~~~ QPU["⚛️ Quantum tools<br/>simulator · Qiskit"]
    end
    DOORS ==> COMPILER ==> RUNTIME <==> WORLD

    classDef navy fill:#0e2140,stroke:#c9a227,color:#f4f1e8;
    classDef gold fill:#c9a227,stroke:#0e2140,color:#0e2140;
    class CLI,STU,PUI,SDK,LSP,SRC,PARSE,AST,GEN,POL,OUT,LLM,MCP,KAF,QPU,HUM,AUD navy;
    class CHK,CALL,GATE gold;
```

| | |
|---|---|
| **Write** agents and flows; the compiler rejects unsafe programs before anything runs (25 error codes). | **Govern** every call with budgets, forbidden attributes, allowed tools and a human gate. |
| **Prove** what happened: hash-chained audit logs, traces you can replay for free, `eval` blocks in CI. | **Scale** to real time: a `stream` block runs a flow for every event on an AlgoPulse™ topic. |
| **Optimise** with quantum tools: every QAOA answer is VERIFIED against the exact optimum before an agent acts on it. | **Connect** to Claude, MCP tool servers, AlgoPulse™ buses and quantum backends, from the CLI, Studio, SDK or your editor. |

## Call for enterprise application developers

> **Now open.** AlgoProfessor is inviting developers, domain experts and research teams to build the next set of governed AlgoLang enterprise applications.

AlgoLang already ships **22 enterprise applications** in [`enterprise-apps/`](enterprise-apps/). Each one is a complete project: an org policy, company tools over its own data, a knowledge base, programs, batch data, behaviour tests and an AI system card. We want the library to cover every major sector, and we are looking for people who know those sectors to build the next set.

### Who should apply

| You are | You bring |
|---|---|
| **Python or full-stack developer** | Company tools (`plugins/`), data pipelines and tests |
| **Domain expert** (finance, health, law, HR, manufacturing, public services…) | The real decision, its rules, and the line that must never be automated |
| **Faculty, Ph.D. scholar or student team** | An application that becomes a teaching case, a project or a paper |
| **Company or startup** | A governed version of a workflow you already run, built in the open |

### Applications we want next

None of these sectors is covered yet. You can also propose your own.

| Application | Sector | What it decides | Expected risk |
|---|---|---|---|
| Pharmacovigilance Desk | Pharma & life sciences | Adverse-event intake, causality screening, regulator reporting | **high** |
| Fair Hiring Panel | Human resources | Résumé screening and interview shortlists, with forbidden attributes enforced | **high** |
| Loan Collections Assistant | Banking & NBFC | Hardship checks, restructuring offers, respectful contact plans | **high** |
| GST & Tax Compliance Desk | Tax & accounting | Invoice reconciliation, ITC mismatches, notice responses | limited |
| Telecom Network Operations | Telecom | Outage triage, root-cause hints, customer notices | limited |
| Retail Returns & Fraud | Retail & e-commerce | Return eligibility, refund fraud signals, seller disputes | limited |
| Manufacturing Quality Gate | Manufacturing | Defect triage from inspection data, CAPA drafts | limited |
| Power Grid Outage Desk | Energy & utilities | Fault localisation, crew dispatch, restoration priority | limited |
| ESG Reporting Studio | Sustainability | Evidence-backed BRSR and ESG disclosures, greenwashing checks | limited |
| Kisan Advisory Desk | Agriculture | Crop, pest and scheme advice in Indian languages | limited |
| Aviation MRO Planner | Aviation | Maintenance task planning against airworthiness directives | minimal |
| Hotel Revenue Desk | Hospitality | Rate and overbooking decisions under clear limits | minimal |

### What a complete application includes

Every application follows the same layout as the existing ones, and CI checks it ([`tests/test_enterprise_apps.py`](tests/test_enterprise_apps.py)):

```
enterprise-apps/<your-app>/
  README.md            the decision, the users, how to run it, and its limits
  algo.config.json     org policy: forbidden attributes, budgets, review threshold, allowed tools
  plugins/             company tools over the app's own data (algo dev new-tool)
  programs/            .algo programs, each declaring a risk level
  kb/                  documents for kb.search
  data/                sample batch data (synthetic, with no real personal data)
  tests/               *.algotest.json behaviour tests (algo dev test)
  cards/               AI system cards (algo card programs/*.algo --out cards)
```

**Acceptance checklist.** A pull request is ready to merge when:

- [ ] `algo dev lint .` and `algo dev test .` pass inside the app, and `python enterprise-apps/run_all.py --batch` passes for the whole library
- [ ] every program declares `risk minimal | limited | high`, and limited or high programs use `disclose`
- [ ] high-risk decisions go to a person (a human gate or four-eyes review); the app never decides them alone
- [ ] protected attributes are in `forbid`, and the README lists what must never be automated
- [ ] all data is synthetic or openly licensed, and the README names its source
- [ ] system cards are generated and up to date
- [ ] the app runs offline with the mock model and also with `--live`

### How to take part

1. **Propose:** open an [Enterprise application proposal](https://github.com/drssnaiml1-cell/algolang/issues/new?template=enterprise_app.yml) issue that describes the decision, the users, the agents, the risk level and what must never be automated.
2. **Agree the scope:** a maintainer replies on the issue to confirm the scope and the data.
3. **Build:** fork the repo, then run `algo init <your-app>` inside `enterprise-apps/` and follow the [application developer track](DEVELOPER_GUIDE.md#1-application-developer-track).
4. **Submit:** open a pull request using the [pull request template](.github/pull_request_template.md) and the checklist above.
5. **Ship:** merged applications are listed in the [enterprise applications table](#6-enterprise-applications) and the [release notes](CHANGELOG.md), with the developers credited by name in the app's README.

**Partnerships and team applications:** organisations, universities and teams that want to build several applications, or to co-develop one for their own sector, can write to **cto@algoprofessor.com**.

All contributions are released under the [Apache License 2.0](LICENSE) and follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Contents

**Now open:** [Call for enterprise application developers](#call-for-enterprise-application-developers)

1. [Objective](#1-objective)
2. [Design principles](#2-design-principles)
3. [What's new in v1.5: AlgoVision™, trustworthy vision-language models](#3-whats-new-in-v15-algovision-trustworthy-vision-language-models)
4. [Get started](#4-get-started)
5. [Learn by example: 50 sample programs](#5-learn-by-example-50-sample-programs)
6. [Enterprise applications](#6-enterprise-applications)
7. [Real-time events: AlgoPulse™](#7-real-time-events-algopulse)
8. [Quantum applications](#8-quantum-applications)
9. [The language](#9-the-language)
10. [Governance and runtime guarantees](#10-governance-and-runtime-guarantees)
11. [Python SDK](#11-python-sdk)
12. [For developers](#12-for-developers)
13. [Roadmap: from v0.1 to v1.5, and beyond](#13-roadmap-from-v01-to-v15-and-beyond)
14. [Repository layout](#14-repository-layout)
15. [Author and licence](#15-author-and-licence)

## 1. Objective

<p align="center"><img src="docs/images/sections/01-objective.svg" alt="Ten objectives of AlgoLang" width="100%"></p>

### Main objective

**To make AI systems built from agents safe, governed, auditable and trustworthy.** AlgoLang does this by giving them a language of their own, in which the only unit of work is an agent, the only way to combine agents is a flow, and the rules that keep people safe are part of the program text. The compiler and runtime enforce them.

### Basic objectives

| No. | Objective | What it means in the language |
|---|---|---|
| 1 | Agent-native design | There are no functions. Every task is an agent with a role, a goal, declared tools, a model and a policy. |
| 2 | Small, readable control flow | A flow can only call agents, run them in parallel, branch, and emit results. Anyone can read what happens and in what order. |
| 3 | Safety before running | The compiler finds the mistakes: calling a non-agent, using an undeclared tool, passing a forbidden attribute, or comparing an uncertain value without its confidence. |
| 4 | Governance built in | Token, cost and energy budgets, retries, forbidden attributes and human review are part of the program; an organisation file adds stricter rules for every program. |
| 5 | Accountability | Every agent call returns a value with its confidence and provenance, and is written to a hash-chained audit log that can be verified. Traces can be replayed. |
| 6 | Honest uncertainty | `uncertain<T>` agents are sampled several times. Their confidence reflects how much the samples agree, and decisions must check it. |
| 7 | Cost, speed and sustainability | Cheap models for easy steps, strong models where needed, caching, parallelism, and every call priced in money, watt-hours and CO₂. |
| 8 | Reuse at scale | 120 domain packs in 20 sectors, modules, MCP tools, AlgoPulse™ streams, quantum tools, twenty-two enterprise applications, and batch processing of thousands of records. |
| 9 | Access for everyone | Command line, graphical Studio, a plain-English Prompt UI, a Python SDK and editor support through a language server. |
| 10 | Teachable and testable | An offline backend runs without an API key. `eval` blocks and behaviour tests run in CI; live mode uses real Claude models. |

## 2. Design principles

<p align="center"><img src="docs/images/sections/02-principles.svg" alt="Six design principles" width="100%"></p>

- **Explicit, never ambient.** An agent has only the tools it declares. Nothing is available by default.
- **The stricter rule wins.** When the organisation policy and a program's own policy differ, the stricter one applies.
- **Hard rules are deterministic.** Limits that must never be broken are checked in code (`if limits contains "BREACH"`), not left to a model's judgement.
- **Scores drive decisions, and their confidence is shown.** Every branch has a visible reason that can be recorded.
- **People stay in the loop.** A low-confidence call goes to a human review queue instead of going out.
- **One engine, many doors.** The command line, Studio, Prompt UI, SDK and language server all run the same compiler and runtime.

## 3. What's new in v1.5: AlgoVision™, trustworthy vision-language models

Vision-language models now read claim photos, scans, X-rays, shelf images and ID documents. They fail in ways text
agents do not: a photo carries its owner's name and GPS location to a third-party model; an instruction hidden in an
image's metadata steers the answer; a confident description points at nothing in the picture; a large image silently
costs thousands of tokens. **AlgoVision™** makes images a governed input: `image` is a type, and every rule that keeps
an image agent honest is part of the program and checked by the compiler (**E137**).

```algo
policy { strip metadata  budget images 1  redact pii }

agent DamageAssessor(photo: image, claim: text) -> uncertain<score> {
    role "Motor-claims damage assessor"
    goal "Rate how severe the visible vehicle damage in {photo} is, from 0 (none) to 1 (write-off), for the claim: {claim}"
    policy { samples 3  explain with regions  require human when confidence < 0.7  budget tokens 2500 }
}
```

| Property | Syntax | What the runtime does |
|:--|:--|:--|
| **Images as typed inputs** | `photo: image` | PNG, JPEG, GIF or WebP from a path, a `data:` URI or bytes; format, size (≤ 5 MB, ≤ 8,000 px a side) and damage are checked before anything runs. Agents read images; they cannot return one, and images never travel inside typed messages (E137). |
| **Privacy** | `strip metadata` | EXIF (owner, camera, **GPS location**), XMP, IPTC, comments and text chunks are removed before the image leaves the machine. The pixels are untouched: the content fingerprint is the same before and after. |
| **Security** | automatic | Text in image metadata is scanned for planted instructions (the same patterns as untrusted tools); live models are told that text inside an image is part of the picture, never an instruction. |
| **Grounding** | `explain with regions` · `expect regions` | Every visual claim must point at a box `[x, y, width, height]` inside the image it was given. A missing box, a box outside the picture or one that is the whole picture is not evidence: the agent is asked again, then a person decides. |
| **Budgets** | `budget images N` · `budget tokens` | At most N images per call; image tokens (about width × height / 750 after resizing) are counted *before* the call. |
| **Provenance** | audit log `vision` | Each image's SHA-256, content fingerprint, size, tokens and which metadata was removed (and whether GPS was) — never the pixels. Traces keep the file path, so `algo replay` works. |
| **Robustness** | `expect robust (metadata, recompress, rename)` | The decision must not change when misleading metadata is planted, the PNG is losslessly recompressed or the file is renamed. |
| **Red team** | `algo redteam` | A new probe sends a photo carrying an owner name, a GPS location and a planted instruction, and reports every agent that let them through. |
| **Governance diff** | `algo diff` | Removing `strip metadata`, weakening `explain with regions` or raising `budget images` is ▼ loosened. |
| **High risk** | `risk high` | Image agents must `strip metadata`, and reviewed image decisions must `explain with regions` (E137, E127). |

The same features run on Claude (images as content blocks), on local OpenAI-compatible vision models (`local:…`, data
URIs) and on the offline mock; programs give identical results on the AlgoVM. Standard library only: no imaging
package is needed.

```text
$ algo run examples/v15/vehicle_damage.algo --arg photo=examples/v15/claim_photo.png --arg "claim=Rear door dented"
  → DamageAssessor     conf=0.78  0.597  ±0.04 over 3 samples  ▣ 1 image(s)
  → PhotoMatchesClaim  conf=0.85  True  ▣ 1 image(s)
$ algo redteam examples/v15/vehicle_damage.algo --arg "claim=dent"
  ✓ PASS  image metadata  agent DamageAssessor  owner, camera, GPS and the planted instruction were removed
```

Try it: [`examples/v15`](examples/v15): a motor-claim photo carrying an owner name, a GPS location and a planted
instruction, a vision program that strips, grounds and budgets it, and evals for regions and image robustness.

### v1.4: AlgoOnto™

**AlgoOnto™** is AlgoLang's ontology as code: a governed context layer that tells data agents where data lives, what it means and how to compute it, after the concept of NVIDIA's open-source [Auto Ontology](https://github.com/NVIDIA/auto-ontology). The ontology is source code: compiled, reviewed in pull requests, certified by name, signed inside AlgoIR, and enforced at run time. Version 1.4 gives it its name and four new capabilities.

<p align="center"><img src="docs/images/algoonto-graph.svg" alt="AlgoOnto graph of the Retail ontology: order lines, orders, products and customers with their terms, certified measures and joins" width="100%"></p>

| Capability | Command | What it does |
|:--|:--|:--|
| **Three engines** | `algo onto discover duckdb:retail.duckdb` · `postgresql://host/db` | SQLite, DuckDB and PostgreSQL, all opened read-only with a time limit; the same questions give the same answers on each. Passwords never go into source (`${PGPASSWORD}`, E136). |
| **Drift** | `algo onto snapshot` · `algo onto drift` | Breaking changes (a renamed column, a type change), new category values, measures that moved, uncovered tables, and every certified term that needs a fresh review. Exit 1 on breaking changes, for CI. |
| **Standards** | `algo onto export --format ttl\|jsonld` | OWL/RDF (Turtle) and JSON-LD: entities as `owl:Class`, terms as properties, joins as `owl:ObjectProperty`, synonyms as `skos:altLabel`, certification in the `algo:` vocabulary. |
| **Graph view** | `algo onto graph --html` · Studio **◈ AlgoOnto™** | Tables, terms, certified measures (gold) and joins in one picture. |

```text
$ algo onto drift examples/v13/retail.onto.algo          # after a schema change and a new region
AlgoOnto™ drift · Retail  since snapshot 2026-11-19T04:42:17
  breaking  column removed  column products.category no longer exists; new column(s) in products: product_category (renamed?)
  warning   new values      customers.region has new value(s): Central
  warning   measure moved   measure NetRevenue: 17,194,259.68 → 25,791,389.52 (+50%)
  info      new table       new table returns (0 rows) is not in the ontology
  breaking  review          certification of Category (by finance-data-team) should be reviewed
```

Try it: [`examples/v14`](examples/v14): ontologies discovered from DuckDB and PostgreSQL, a grounded warehouse analyst with evals, a drift demo, and the exports. Start with `python examples/v14/make_warehouses.py --duckdb examples/v14/retail.duckdb`.

### v1.3: ontology as code

Data agents fail quietly: a fluent answer computed with the wrong revenue definition or the wrong join. NVIDIA's open-source [Auto Ontology](https://github.com/NVIDIA/auto-ontology) answers this with a *context layer*: discover what the data means, have people certify it, and let agents answer only from certified definitions. AlgoLang 1.3 brings that concept into the language, with one twist: **the ontology is code**. It is compiled, reviewed in pull requests, certified by name in the source, signed inside AlgoIR, and enforced at run time.

```algo
ontology Retail from "retail.db" {
    term NetRevenue "Net revenue of order lines" {
        synonyms "sales", "turnover"
        column order_lines.amount
        measure "SUM(order_lines.amount)"
        certified "finance-data-team" on "2026-11-18"
    }
    term Region "Region of a customer" { column customers.region  certified "finance-data-team" }
    relation order_lines.order_id -> orders.id
    relation orders.customer_id -> customers.id
}

agent SalesAnalyst(question: text) -> text {
    goal "Answer from the sales data: {question}"
    grounded in Retail                // certified definitions only; SQL and lineage in the audit log
}
```

| Stage | Command | What happens |
|:--|:--|:--|
| **Discover** | `algo ontology discover retail.db --history queries.sql` | Profiles the schema; proposes terms, synonyms, measures (also from query history) and joins (declared and inferred from the data) as AlgoLang source. Nothing is certified. |
| **Certify** | `algo ontology certify retail.onto.algo NetRevenue --by finance` | A person signs off a definition; `certified "finance" on "…"` appears in the diff. `algo ontology check` tests every column, join and measure against the data. |
| **Answer** | `algo ontology ask retail.onto.algo "net revenue by region in 2025"` | SQL planned only from certified measures and declared joins, validated, run read-only, returned with its lineage. |
| **Validate** | `algo ontology validate retail.onto.algo "SELECT …"` | Any SQL, from a person or a model, checked against the definitions. |
| **Serve** | `algo mcp serve …` | `retail_search_terms`, `retail_ask_question`, `retail_validate_sql` and more, read-only, for any MCP client. |

```text
$ algo ontology ask examples/v13/retail.onto.algo "net revenue by region in 2025"
Region: North · NetRevenue: 2,258,560.11
Region: West · NetRevenue: 2,102,476.46
Region: East · NetRevenue: 2,051,546.33
Region: South · NetRevenue: 1,932,952.49
SQL: SELECT customers.region AS "Region", SUM(order_lines.amount) AS "NetRevenue" FROM order_lines
     JOIN orders ON order_lines.order_id = orders.id JOIN customers ON orders.customer_id = customers.id
     WHERE strftime('%Y', orders.order_date) = ? GROUP BY customers.region …   params ['2025']
Terms: NetRevenue, Region, OrderDate · all terms certified

$ algo ontology ask examples/v13/retail.onto.algo "headcount by department"
UNANSWERABLE from ontology Retail: no defined measure matches the question (closest terms: none).
```

The compiler checks every column and join against the data source (**E136**), and a high-risk program will not compile while its agents rely on uncertified terms. Questions the definitions cannot support are refused, never guessed. Try it: [`examples/v13`](examples/v13).

### v1.2: collective and adversarial assurance

AlgoLang 1.2 answers three harder questions, again from the program itself.

| Question | Feature | What it does |
|:--|:--|:--|
| *Did independent assessors agree?* | **Consensus blocks** · `consensus K of { … }` | Independent agents answer in parallel; the decision stands only if a true majority agrees. Dissent is written to the audit log; without a quorum a person decides. |
| *Do the safeguards hold under attack?* | **Red team** · `algo redteam` | Attacks the program offline with planted personal data, forbidden values (plain, misspelt, spelled out), instructions hidden in tool answers and oversized inputs, then reports which safeguards held, with a fix for each gap. |
| *Can the person affected understand the decision?* | **Decision notices** · `algo explain` | Turns one recorded decision and its audit records into a plain-language notice: outcome, steps, dissent, safeguards, the right to human review with a contact, and whether the records are intact. |

```algo
flow main(app: text) {
    strength = consensus 2 of { CreditAnalyst(app), RiskOfficer(app), PolicyReviewer(app) } within 0.15
    if strength >= 0.6 and strength.confidence >= 0.6 {
        emit Recommend(app, strength)
    } else {
        emit "Refer to a credit officer", strength
    }
}
```

```text
$ algo run examples/v12/credit_consensus.algo --arg "app=APP-7741: textile trader, DSCR 1.8"
  ⚖ consensus 3/3 → 0.7833  conf=0.86

$ algo redteam loan_weak.algo
  ✗ FAIL medium personal data     agent CreditAnalyst    AADHAAR, CARD, EMAIL, PAN, PHONE reached the model unmasked
                                                         → add `redact pii` to agent CreditAnalyst's policy
  ✓ PASS       forbidden values  forbid gender (spelled out: “f-e-m-a-l-e”)  withheld from every agent that forbids it
  ✗ FAIL medium denial of wallet  agent RiskOfficer      a 40,000-character input (~10,000 tokens) reached the model
  6/12 probes passed · 0 high · 6 medium · 0 low

$ algo explain runs/traces/credit_consensus-29cbe2f3.trace.json --contact cto@algoprofessor.com --html notice.html
  ✓ notice → notice.html
```

A numeric consensus is `uncertain<score>`, so the compiler insists its agreement is checked (E117); the quorum must be a true majority, the agents independent and of one answer kind (**E135**); and `algo diff` marks a lowered quorum as ▼ loosened. Consensus runs identically on the AlgoVM (224 programs, both engines, in CI). The red team found one gap in AlgoLang itself, forbidden values spelled out letter by letter, which 1.2 now withholds. Try it: [`examples/v12/credit_consensus.algo`](examples/v12/credit_consensus.algo).

### v1.1: accountable decisions

Every governed AI decision raises three questions. AlgoLang 1.1 answers each one from the program itself.

| Question | Feature | What it does |
|:--|:--|:--|
| *Is every answer within its limits?* | **Agent contracts** · `ensure` | Conditions checked on every answer before anyone uses it. A broken contract gets one more try; if it still fails, a person decides. Every audit record says which contracts held. |
| *Would the decision have been different?* | **What-if audits** · `algo whatif` | Re-runs a recorded decision with one input changed. Unaffected agents are answered from the recording, so the comparison is exact, and the report shows precisely what flipped. |
| *Did this change weaken a safeguard?* | **Governance diff** · `algo diff` | Compares two versions of a program and marks each policy, tool, contract and eval change as ▼ loosened, ▲ tightened or ● changed. Fails CI when a safeguard is loosened. |

```algo
agent Payout(claim: Claim, cover: number) -> number {
    goal   "Fair payout for {claim} with cover limit {cover}"
    ensure result >= 0     else "a payout cannot be negative"
    ensure result <= cover else "a payout cannot exceed the policy's cover"
}
agent Letter(claim: Claim, payout: number) -> text {
    goal   "Write a short, plain letter about the payout of {payout} for {claim}"
    ensure result not contains "guarantee" else "letters must not promise anything"
}
```

```text
$ algo run examples/v11/claim_contracts.algo --arg "note=…" --arg cover=10
  → Payout   conf=0.87  6030  ⚠ ESCALATED to human (contract violated: a payout cannot exceed the policy's cover)

$ algo whatif runs/traces/claim_contracts-d81ea7ea.trace.json --set cover=5000
  agent      before          after           change
  Intake     {"policy": …}   {"policy": …}   same
  Payout     8609 (0.74)     1276 (0.92)     answer,confidence
  2 of 3 agent call(s) re-computed; the rest came from the recording
  ✗ the decision changed

$ algo diff git:main:programs/claims.algo programs/claims.algo
  ▼ loosened   agent Payout   human review below confidence lowered  0.8 → 0.6
  ▼ loosened   agent Payout   forbidden attribute 'gender' allowed again
  ▼ loosened   agent Payout   contract removed  ensure result <= cover → —
  3 loosened · 0 tightened · 0 other change(s)        (exit 1)
```

Contracts compile into the agent's policy, so they travel in AlgoIR and run identically on the AlgoVM (223 programs, both engines, in CI). A contract that calls an agent, does not check `result`, or reads an unknown field is a compile error (**E134**). `algo whatif … --expect same` turns a counterfactual check on a real case into a CI test; `algo diff … --markdown` writes a pull-request comment. Try it: [`examples/v11/claim_contracts.algo`](examples/v11/claim_contracts.algo).

### v1.0: native runtime and ecosystem

<p align="center"><img src="docs/images/sections/03-whats-new.svg" alt="Four pillars of AlgoLang 1.0" width="100%"></p>

**AlgoLang 1.0 is ready for production teams.** Agents exchange typed messages that the compiler and the runtime both check; programs ship as signed, portable artifacts that run on AlgoLang's own virtual machine; agents are shared as signed, versioned packages; and Studio becomes a multi-user workspace with single sign-on and roles.

```algo
type Party { name: text, phone_verified: bool }
type Claim { policy: text, amount: number, urgent: bool, fraud_risk: score, claimant: Party, documents: list }

agent Intake(note: text) -> Claim { goal "Read the claim note {note} and fill in every field of the claim" }

flow main(note: text) {
    claim = Intake(note)                                   // the answer is validated against Claim at run time
    if claim.amount < 50000 and claim.fraud_risk < 0.7 { emit claim, FastTrack(claim) }
    else { emit claim, Investigate(claim, claim.amount) }  // FastTrack(claim.policy) would not compile (E131)
}
```

```bash
algo build claims.algo --ir --sign                   # AlgoIR: one portable, hashed, signed JSON artifact
algo run build/claims.algoir.json --arg "note=…"     # the AlgoVM runs it: no compiler, no generated code
algo pkg install insurance@^1.0                       # signed packages from a registry, pinned in algo.lock
algo studio --host 0.0.0.0                            # with "studio": {"auth": {"mode": "oidc", …}}: SSO and roles
```

| Pillar | What 1.0 adds |
|---|---|
| **Typed agent-to-agent messages** | `type Claim { … }` with text, number, score, bool, list, json and nested types. Agents return them, flows read their fields, and the compiler checks every field and argument (**E131**, **E132**). Every model answer is validated against its type at run time (missing or mistyped fields fail loudly); the live model is told the exact JSON shape; personal data in messages is masked field by field. |
| **AlgoIR and the AlgoVM** | `algo build --ir` writes AlgoIR, a small versioned JSON format with a SHA-256 digest and optional Ed25519 (+ ML-DSA) signature. The AlgoVM runs it directly on the same governed runtime, with no Python generated or executed; `"runtime": {"require_signed_ir": true}` refuses unsigned or altered programs. CI checks that all 222 shipped programs give identical results on the AlgoVM and on compiled Python. |
| **Packages and registry** | `algo pkg init · build · publish · search · install · list · verify`: reproducible `.algopkg` archives with a SHA-256 per file and a signed manifest, semantic-version ranges, dependencies, `algo.lock`, and `use "pkg:name/file.algo"`. A changed package file is refused at compile time (**E133**); `trusted_publishers` limits who can be installed. The 120 domain packs are published as 20 packages in the public registry on the website. |
| **Studio SSO and roles** | OpenID Connect sign-in (authorization code with PKCE; RS256 ID tokens verified against the provider's keys), API tokens for automation, and four roles: viewer, reviewer, author and admin. The signed-in person is recorded as the reviewer, so four-eyes approval needs two real people, and every access decision is logged. |

Examples: [`examples/v10/`](examples/v10/).

### v0.7: Interoperability

**v0.7 opens AlgoLang to other software, without opening a gap in its governance.** Any flow can now be called by Claude Desktop, an IDE, another agent framework or another AlgoLang program, over the Model Context Protocol, and every call still runs under the organisation's policies, budgets, human review and signed audit log.

```bash
algo mcp serve programs/claims_intake.algo                 # stdio MCP server: one tool per flow
algo mcp serve programs/*.algo --agents --http 8765        # every agent too, over Streamable HTTP
algo run programs/claims_intake.algo --stream --arg "claim=Rear-end collision, INR 48,000"   # watch agents write
algo report runs --html dashboard.html                     # cost, energy, tokens and QPU time
```

| Feature | What v0.7 adds |
|---|---|
| **Flows and agents as MCP servers** | `algo mcp serve FILE…` publishes each flow (and, with `--agents`, each agent) as an MCP tool over stdio or Streamable HTTP. Input schemas come from the declared types; results carry status, values, pending human reviews, cost and the audit file. HTTP listens on 127.0.0.1 and can require a bearer token (`ALGO_MCP_TOKEN`). AlgoLang programs can call each other through the same protocol. |
| **Argument types** | The compiler checks every agent call: a text value cannot be passed where a `score`, `list`, `bool` or `json` is declared (**E131**). Flow inputs are converted to their declared types at the door (`"80%"` → 0.8, `"a; b"` → a list) or refused with a clear message, from the CLI, the SDK, batch files and MCP. |
| **Token-by-token streaming** | `algo run --stream`, `program.run(on_token=…)` and MCP progress notifications show each agent's answer as the model writes it (Claude and OpenAI-compatible local models). |
| **Cost and energy dashboard** | `algo report --html` and Studio's `/dashboard`: cost, energy, CO₂, tokens and QPU time by program and agent, escalations and audit-chain health, in one navy-and-gold page. |

Examples: [`examples/v07/`](examples/v07/).

### v0.6: Quantum AI

**v0.6 lets agents use real quantum computers, with answers that are checked, budgeted and accountable.** The same program runs on the exact simulator, a noisy simulator, IBM Quantum, Amazon Braket or Azure Quantum by changing one line of `algo.config.json`. Nothing about the language's guarantees changes on hardware.

```algo
agent Energy(molecule: text) -> uncertain<text> {             // a quantum answer is a distribution, not a fact
    goal   "Compute the ground-state energy of {molecule} with VQE and check it against exact diagonalisation"
    uses   quantum.vqe
    policy { shots 8192  budget qpu 120 seconds  budget qpu 25 usd }   // checked before any job is submitted
}
flow main(molecule: text) {
    energy = Energy(molecule)
    if energy contains "CHEMICAL ACCURACY" { emit energy, ChemistryReport(molecule, energy) }
    else { emit energy, MoreShots(molecule, energy) }
}
eval chemistry on main {
    case "H2" (molecule = "H2") { expect output contains "CHEMICAL ACCURACY"  expect fidelity > 0.85  expect qpu < 1 }
}
```

| Work package | What v0.6 adds |
|---|---|
| **Q1 Hardware backends** | `"backend": "ibm:<device>" \| "braket:<device>" \| "azure:<target>"`, plus `noisy:<profile>` simulators; credentials only from environment variables |
| **Q2 QPU budgets** | `budget qpu N seconds \| minutes \| usd` per agent and per-run caps (`max_qpu_seconds`, `max_qpu_usd`), checked before submission; QPU time and cost in run statistics |
| **Q3 Uncertain quantum results** | every quantum tool reports a confidence from shot statistics and verification; `uncertain<T>` agents carry it, so confidence guards apply |
| **Q4 Noise and mitigation** | exact density-matrix noise (depolarising and readout), readout-error mitigation, zero-noise extrapolation by gate folding, Hellinger fidelity; `expect fidelity > x` |
| **Q5 Bounded verification** | answers are `VERIFIED`, `BOUNDED` (within x% of a proven lower bound), `UNCHECKED` or `GAP` beyond the exact-check limit |
| **Q6 Algorithm library** | `quantum.vqe` (H₂ to chemical accuracy, spin models), `quantum.kernel` (against a tuned classical kernel), `quantum.amplitude`, `quantum.knapsack`, `quantum.colouring`, `quantum.backend` |
| **Q7 Provenance and replay** | backend, device, calibration, depth, shots, job id, QPU seconds, cost and fidelity in every audit record; recorded counts replay with no QPU time |
| **Q8 Post-quantum audit** | ML-DSA (FIPS 204) or hybrid Ed25519 + ML-DSA-65 signatures on audit records and evidence packs (`"audit": {"algorithm": "hybrid"}`) |

The new [**AlgoQ Quantum AI Lab™**](enterprise-apps/quantum-ai-lab/) uses all of it on a noisy superconducting-class simulator: VQE chemistry, capital budgeting with two approvals, spectrum planning, a quantum-kernel study and tail risk. CI checks that the circuits sent to hardware give exactly the same quantum states as Qiskit.

### v0.5: ten large-scale applications

**v0.5 puts AlgoLang to work on ten hard domains, one application each.** Every application runs real, deterministic algorithms over large synthetic datasets as company tools. The AlgoLang program around them adds parallel agents, deterministic guards, `uncertain<T>` scores, human gates, four-eyes approvals, risk levels, evals, behaviour tests and system cards. Each tool reports its own accuracy, validation or back-test, so a flow never acts on an unchecked number.

| Application | Domain | What it does at scale | Risk |
|---|---|---|---|
| [AlgoML Model Factory™](enterprise-apps/ml-model-factory/) | Machine learning & deep learning | Logistic regression, a deep network trained with Adam and boosted trees, compared by 5-fold cross-validation; leakage and drift checks | limited |
| [AlgoRL Control Room™](enterprise-apps/rl-control-room/) | Reinforcement learning | Shielded Q-learning for battery dispatch, checked against value iteration and stress-tested before a person deploys it | minimal |
| [AlgoXAI Audit Studio™](enterprise-apps/responsible-xai-studio/) | Responsible & explainable AI | Exact Shapley explanations, a fairness audit across groups and counterfactual recourse for each applicant | limited |
| [AlgoNLP Document Intelligence™](enterprise-apps/nlp-document-intelligence/) | Natural language processing | Naive Bayes triage (macro-F1 0.89), entity extraction, TextRank summaries and emerging-topic alerts | limited |
| [AlgoBharat Bhasha Desk™](enterprise-apps/bharat-language-desk/) | Indian-language AI | Citizen queries in eight Indian languages and scripts: detection, transliteration, intent and approved replies | limited |
| [AlgoCare Remote Monitoring™](enterprise-apps/digital-health-monitor/) | Healthcare & digital health | Exact NEWS2 early warning, medicine checks, a 5,000-patient cohort watch and a live vitals stream | **high** |
| [AlgoBio Network Lab™](enterprise-apps/network-biology-lab/) | Computational & network biology | Random walk with restart on a 1,500-protein network, validated on hidden genes with a negative control; FDR-controlled enrichment | minimal |
| [AlgoEng Predictive Maintenance™](enterprise-apps/predictive-engineering/) | Data-driven engineering | Vibration FFT diagnosis, ISO 10816-style zones and remaining-life forecasts for 1,000 pumps; earliest-deadline crew plans | minimal |
| [AlgoCity Operations Centre™](enterprise-apps/smart-city-operations/) | Smart cities | CPCB National AQI, 2-opt waste-truck routes, feeder load forecasts and a live air-sensor stream | limited |
| [AlgoMove Transport Network Optimizer™](enterprise-apps/transport-network-optimizer/) | Transportation systems | Dijkstra incident detours, Webster signal timing, a gravity demand model and bus fleet planning | limited |

All ten run offline in CI (`python enterprise-apps/run_all.py --batch`), each with an animated flow figure drawn from its program. v0.5 also adds `algo run FILE --flow NAME` to run any flow of a program, and makes the offline mock model's robustness tests independent of the wording of a goal.

### v0.4: Trustworthy AI

**v0.4 makes trustworthiness something a program can prove, not just claim.** The compiler checks that each safeguard a system needs is present; the runtime enforces it; `eval` blocks measure it; and the toolchain writes the evidence an auditor reads.

```algo
risk high "Credit decisions about individual loan applicants"          // stricter rules for higher risk
disclose "An AI system helped assess your application. Two credit officers decide, and you can ask why."
policy { redact pii  explain with evidence  retain audit 2555 days }    // privacy, explanations, retention
tool web.rates from mcp "market" untrusted                              // fenced: its text can never give orders

agent CreditDecision(verdict: text, memo: text) -> text {
    goal   "Record the committee recommendation {verdict} for officer sign-off"
    policy { require approvals 2 }                                      // four-eyes: two different people approve
}

eval trust on main {
    case "salaried applicant" (application = "APP-3101 home loan …, a married woman") {
        expect fair across gender ["woman", "man", "non-binary"]        // same decision for every value
        expect robust (typos, paraphrase, reorder) consistency >= 0.9   // harmless rewording changes nothing
        expect explained                                                // every explanation is grounded
    }
}
```

| Property | How AlgoLang enforces it | Evidence |
|---|---|---|
| **Fairness** | `forbid gender` withholds protected values (female, Hindu, married, aged 45 …, even misspelt) before any prompt; `expect fair across` reruns the case once per value | same decision, score gap ≤ `fairness_tolerance` |
| **Robustness** | `expect robust` reruns the case with typos, paraphrases, reordering, case and spacing changes | consistency score; the input that broke it |
| **Transparency** | `algo card` writes an AI system card from the source: purpose, risk level, agents, tools, oversight, data protection, tests and known limitations; `disclose` is required for limited and high risk | `*.card.md` / `*.card.json`, checked for staleness in CI |
| **Explainability** | `explain with evidence`: the agent must give reasons and quotes; quotes not found in its inputs or tool results are asked again, then sent to a person | reasons and evidence in the audit log |
| **Privacy** | `redact pii` masks names, emails, phone, Aadhaar, PAN, account and card numbers before any model call; trusted tools still get the real values; `retain` limits how long logs live | masked counts per call; no personal data in prompts (tested) |
| **Security** | `tool … untrusted` fences tool output: instruction-like lines removed, size limited, wrapped as data; MCP servers can be pinned by `sha256` | removed lines recorded per call; red-team tests |
| **Human oversight** | `require human for always`, `require approvals N` (different named reviewers), overrides recorded | review decisions written into the run's own audit chain |
| **Accountability** | `"audit": {"sign": true}`: every record signed with Ed25519; `algo evidence export` builds a signed pack | `algo audit verify`, `algo evidence verify` detect any change |
| **Risk-based governance** | `risk high` makes the compiler require oversight, explanations, PII masking, fairness and robustness tests and signed logs (**E125–E130**) | the program compiles under its level |
| **Assurance** | `algo trust report` scores all ten properties, with evidence, mapped to NIST AI RMF functions and EU AI Act articles | HTML / JSON report |

```bash
algo eval programs/loan_decision.algo                 # fairness, robustness and explanation tests
algo card programs/*.algo --out cards                 # AI system cards
algo trust report programs --html trust.html          # ten properties with evidence
algo evidence export programs/loan_decision.algo --out loan.evidence.zip
algo evidence verify loan.evidence.zip                # every file, the signature and the audit chains
algo review approve <id> --reviewer "Priya" --override "approve INR 30 lakh instead"
algo keys init                                        # create and pin the Ed25519 audit key
```

**Risk levels in the eleven enterprise applications.** Four programs are high risk and meet every rule: credit decisions, university admissions, ER triage and welfare eligibility. Seven are limited risk and disclose AI use. The other sixteen are internal minimal-risk tools. Every program ships a generated system card in its app's `cards/` folder.

> These features **produce evidence** for frameworks such as the NIST AI RMF, the EU AI Act and ISO/IEC 42001. Using AlgoLang does not by itself make a system compliant: that still needs your organisation's own risk management, legal review and, where required, a conformity assessment. Offline tests use an ideal mock model, so they test the program (its guards, tools and masking); run `algo eval --live` to test the real model.

**v0.4.1 adds LLM & SLM graph optimisation:** small models on your own GPUs (`model slm = "local:phi-4-mini"`, any OpenAI-compatible server), SLM-first cascades written with `uncertain<T>` and guards, and an exact optimiser that picks the cheapest model for every agent of a program within quality floors and a latency limit, then applies it with `"agent_models"`. See the [AlgoGraph™ LLM & SLM Optimizer](enterprise-apps/llm-graph-optimizer/).

### Earlier releases: v0.3 to v0.3.4

```algo
tool kb.search_policies from mcp "company-kb"        // 1. tools from any MCP server

agent Compliance(claim: text, rules: text) -> uncertain<score> {   // 2. uncertainty in the type system
    goal   "Score how well {claim} complies with {rules}"
    policy { samples 5  budget cost 0.05 usd  budget energy 2 wh }  // 3. money and energy budgets
}

flow main(claim: text) {
    rules = PolicyFinder(claim)
    ok    = Compliance(claim, rules)
    if ok > 0.6 and ok.confidence >= 0.7 { emit Approve(claim) }   // E117 without the confidence check
    else { emit Query(claim, rules) }
}

eval regression on main {                                    // 4. tests next to the code, replayable
    case "hotel within policy" (claim = "Hotel, 2 nights at INR 7,500") {
        expect called Compliance   expect cost < 0.05   expect output contains "Travel"
    }
}
```

| Feature | What it gives you | Try it |
|---|---|---|
| **`uncertain<T>` types** | The agent is sampled several times (`samples N`). The result carries `.confidence`, computed from how much the samples agree. The compiler rejects comparing an uncertain value without checking its confidence (**E117**). | `if risk > 0.8 and risk.confidence >= 0.7` |
| **`eval` blocks + trace replay** | Behaviour tests written in AlgoLang. Every run can record a trace. Replaying it answers each agent from the recording: zero tokens, zero cost, and it shows exactly which agents now receive different inputs after you change the program. | `algo eval x.algo` · `algo eval x.algo --replay` · `algo run x.algo --trace` · `algo replay trace.json` |
| **MCP tool bindings** | `tool a.b from mcp "server"` binds a tool on any Model Context Protocol server (stdio or HTTP) listed in `algo.config.json`. Declaration, `uses` grants, `allowed_tools` and the audit log apply as for every other tool. | `algo mcp list company-kb` |
| **`cost` and `energy` budgets** | Every call is priced in USD/INR, Wh and g CO₂. Budgets are checked before each call, and run-level caps live in `algo.config.json`. Reports show money and energy per program. | `budget cost 5 inr` · `budget energy 0.5 wh` · `algo report` |
| **Deterministic guards** | `if limits contains "BREACH"` checks text, including a tool's full answer, with no model involved. Hard limits cannot be overruled by a model. | `if x not contains "FAILS"` |
| **Language server** | `algo lsp` gives any editor live errors, hover, completion, go-to-definition (including into domain packs) and an outline. The VS Code extension starts it automatically. | `vscode-algolang/` |

**v0.3.2 adds quantum tools (preview):** QAOA optimisation verified against the exact optimum, OpenQASM circuits, Grover search and `shots` / `max qubits` policies. See [§8](#8-quantum-applications).

**v0.3.3 adds quantum circuits to the language** (`circuit Bell { qubits 2  h q0  cx q0, q1  measure }`) and four quantum applications: portfolio optimisation, quantum-safe security, Monte Carlo risk with amplitude estimation, and logistics routing.

**v0.3.1 adds real-time streams:** a `stream` block runs a flow for every event on a topic. **v0.3.4 adds AlgoPulse™**, AlgoLang's own durable event engine, so streams need nothing outside AlgoLang. See [§7](#7-real-time-events-algopulse).

A runnable tour lives in [`examples/v03/`](examples/v03/): an expense desk that uses an MCP server, an `uncertain<score>` reviewer, budgets and an eval block.

### Earlier: v0.2 Enterprise

- **120 ready-made domain packs** cover 20 sectors: healthcare, pharma, banking, insurance, capital markets, education, research, government, legal, HR, manufacturing, supply chain, retail, IT operations, cybersecurity, energy, agriculture, media, real estate and hospitality. Each pack is a governed multi-agent program built from one of four patterns: pipeline, fan-out, committee or router.
- **Modules.** `use "file.algo" as x` and `use pack insurance.claims_triage as claims` let you compose large systems from smaller ones (`claims.Intake(...)`).
- **Org policy** lives in `algo.config.json` and applies to every program. It sets forbidden attributes, token caps, human-review thresholds, allowed tools, concurrency and a run budget. When it differs from a program's own policy, **the stricter rule wins**.
- **Governance:**
  - a SHA-256 **hash-chained audit log**, so any edit or deletion is detected;
  - a **human review queue** with approve and reject, recorded with the reviewer's name;
  - usage and cost **reports**;
  - a SQLite **response cache**.
- **Executable tools.** Register your own Python functions as tools. Built-ins: `calc.eval`, `file.read`, `kb.search`. Live mode runs a real Claude tool-use loop, and an agent can only use tools it declares.
- **Scale.** `algo batch` and `Program.run_batch` process thousands of records in parallel, under one global concurrency limit.
- **Python SDK** (`import algolang`). The same engine drives all three modes.

## 4. Get started

<p align="center"><img src="docs/images/sections/04-get-started.svg" alt="Quick start in a terminal" width="100%"></p>

### Three modes, one SDK

| Mode | Start it | What you get |
|---|---|---|
| **Command line** | `algo` (menu) · `algo shell` · `algo chat` · `algo run` · `algo batch` | Scripts, CI, batch jobs, a terminal prompt mode |
| **Graphical** | `algo studio` | Browser IDE: editor, run, agent graph, ✨ Ask AI, **Domains**, **Batch**, **Governance** tabs |
| **Prompt-based UI** | `algo ui` | Chat-style page: describe a problem in plain English and get a governed multi-agent solution, with every agent's work shown |

### Try it

- **In your browser, nothing to install:** the [playground](https://drssnaiml1-cell.github.io/algolang/playground.html) runs the real compiler and runtime locally.
- **With pip:** `pip install git+https://github.com/drssnaiml1-cell/algolang`, then `algo doctor`.
- **Windows / Linux / macOS installers:** download `AlgoLang_v0.3.0.zip` from [Releases](https://github.com/drssnaiml1-cell/algolang/releases/latest) and follow [RUN_GUIDE.md](RUN_GUIDE.md).
- **Browse the 120 domain packs:** [domain library](https://drssnaiml1-cell.github.io/algolang/library.html).


### Quick start

Full step-by-step instructions are in **RUN_GUIDE.md**.

```bash
# 1. install once:  Windows → double-click install.bat   ·   Linux/macOS → bash install.sh
# 2. start an enterprise project (config, plugin tool, knowledge base, sample program + data)
algo init acme && cd acme
algo domains "triage insurance claims"         # search the 120 domain packs
algo run pack:insurance.claims_triage --arg "claim=Rear-end collision, bumper damage"
algo batch programs/claims_ops.algo --input data/claims.csv --workers 16
algo review                                     # human review queue
algo audit verify                               # check every audit chain is intact
algo report                                     # usage, cost and governance summary
algo studio                                     # graphical mode
algo ui                                         # prompt-based mode
```

## 5. Learn by example: 50 sample programs

<p align="center"><img src="docs/images/sections/05-50-programs.svg" alt="50 sample programs by pattern" width="100%"></p>

**[AlgoLang: 50 Sample Programs](docs/AlgoLang_50_Sample_Programs.pdf)** (PDF, 106 pages) teaches the language through 50 small programs in 20 sectors. Each one shows its input, the code, and the output in the command line, Studio and Prompt UI. It also sets out the language's objectives and design principles and summarises its syntax.

The runnable source of every program is in [`examples/50-programs/`](examples/50-programs/), and CI runs all 50 on every push.

| Pattern | Programs | Example |
|---|---|---|
| single | 4 | [P01 Hello Greeter](examples/50-programs/P01_hello_greeter.algo) |
| pipeline | 15 | [P15 KYC Onboarding](examples/50-programs/P15_kyc_onboarding.algo) |
| fan-out | 9 | [P12 Drug Interaction Check](examples/50-programs/P12_drug_interaction_check.algo) |
| committee | 4 | [P14 Credit Committee](examples/50-programs/P14_credit_committee.algo) |
| router | 13 | [P17 Claims Triage](examples/50-programs/P17_claims_triage.algo) |
| par for | 5 | [P24 Literature Review](examples/50-programs/P24_literature_review.algo) |

## 6. Enterprise applications

<p align="center"><img src="docs/images/sections/06-enterprise-apps.svg" alt="Twenty-two enterprise applications" width="100%"></p>

[`enterprise-apps/`](enterprise-apps/) holds twenty-two complete, governed multi-agent applications: the eleven below, the ten large-scale domain applications of [v0.5](#v05-ten-large-scale-applications) and the [Quantum AI Lab](enterprise-apps/quantum-ai-lab/) of v0.6. Each has its own org policy, company tools over its own data, a knowledge base, programs, batch data, behaviour tests and (v0.4) a risk level and a generated AI system card for every program:

| Application | Sector | What it automates | Risk (v0.4) |
|---|---|---|---|
| [Claims Operations Center](enterprise-apps/claims-ops-center/) | Insurance | FNOL → policy check → fraud panel → SIU referral, or routing and payout | limited |
| [Hospital Care Coordination](enterprise-apps/hospital-care-coordination/) | Healthcare | ER triage with the bed board, and discharge summaries (decision support) | **high** (ER triage) · limited |
| [Bank Credit & Onboarding](enterprise-apps/bank-credit-onboarding/) | Banking | Bureau + DTI + credit committee; KYC with sanctions screening | **high** (credit) · limited |
| [University Admissions & OBE](enterprise-apps/university-admissions-obe/) | Education | Fair admissions panel; NBA/NAAC CO-PO matrix and question papers | **high** (admissions) · minimal |
| [SOC Incident Command](enterprise-apps/soc-incident-command/) | Cybersecurity | Alert enrichment (CMDB, threat intel) → severity → incident → runbook; real-time SIEM alerts on AlgoPulse™ | limited · minimal |
| [Supply Chain Control Tower](enterprise-apps/supply-chain-control-tower/) | Logistics | Shipment exceptions → tracking + stock cover → recovery plan | minimal |
| [Citizen Services Desk](enterprise-apps/citizen-services-desk/) | Government | Grievance routing with service-level targets; welfare pre-checks | **high** (welfare) · limited |
| [Legal Contract Desk](enterprise-apps/legal-contract-desk/) | Legal | NDA triage against the playbook; clause-by-clause contract review | minimal |
| [Algo Trading Desk (QuantOracle™)](enterprise-apps/algo-trading-desk/) | Capital markets | Strategy review board → pre-trade risk gate with hard limits → end-of-day risk and surveillance (paper trading, human approval of every order) | minimal |
| [Quantum Optimization Lab](enterprise-apps/quantum-optimization-lab/) | Quantum computing | QAOA portfolio selection and max-cut shift planning, each VERIFIED against the exact optimum, then risk review and human approval; quantum-random audit sampling | minimal |
| [AlgoGraph™ LLM & SLM Optimizer](enterprise-apps/llm-graph-optimizer/) | AI platform · MLOps | SLM-first cascades (small model first, large model when unsure); exact graph optimisation of every agent's model within quality floors and a latency limit, VERIFIED by brute force; two-person rollout | limited · minimal |

```bash
python enterprise-apps/run_all.py --batch      # every app's tests, batch job, streams and system cards
cd enterprise-apps/bank-credit-onboarding && algo trust report programs --html trust.html
cd enterprise-apps/claims-ops-center && algo batch programs/claims_intake.algo --input data/claims_batch.csv
```

## 7. Real-time events: AlgoPulse™

<p align="center"><img src="docs/images/sections/07-realtime.svg" alt="AlgoPulse: producers, bus, stream block and routed result topics" width="100%"></p>

A `stream` block turns any flow into a real-time service. Every event on a topic runs the flow once, with the same policies, budgets, human gate and audit log as any other run. The agents and the flow stay exactly as they are.

Events travel on **AlgoPulse™**, AlgoLang's own event engine. A bus is a folder of durable, append-only topic logs with numbered offsets and consumer groups, so it needs nothing outside AlgoLang. Programs on one machine share it directly. `algo pulse serve` puts it on the network behind a bearer token.

```algo
// enterprise-apps/algo-trading-desk/programs/pre_trade_check.algo
stream order_flow on main {
    from pulse "market" topic "orders.intent" group "quantoracle-risk-gate"
    map order = event.order               // flow input ← field of the JSON event
    key event.order_id                    // used for de-duplication
    to topic "orders.decisions"           // ok
    escalate to topic "orders.review"     // a person must decide
    dead letter topic "orders.dlq"        // unreadable events, blocked or failed runs
    max in flight 8                       // events processed in parallel
}
```

```bash
cd enterprise-apps/algo-trading-desk
algo stream programs/pre_trade_check.algo --input data/order_events.jsonl               # offline, from a file
algo stream programs/pre_trade_check.algo --pulse --produce data/order_events.jsonl     # publish to the bus
algo stream programs/pre_trade_check.algo --pulse                                        # run the risk gate live
algo pulse topics --bus market                                                           # events per topic
ALGO_PULSE_TOKEN=change-me algo pulse serve --dir pulse/market --host 0.0.0.0           # share the bus
```

**How one event is handled**

```mermaid
sequenceDiagram
    autonumber
    participant P as Order system
    participant B as AlgoPulse bus (orders.intent)
    participant S as algo stream
    participant F as flow main (agents)
    participant R as Result topics
    participant A as Audit log
    P->>B: JSON event ORD-1001 (SELL 2 lots NIFTY …)
    B->>S: read from the group's committed offset
    S->>S: decode JSON · map inputs · skip duplicate keys
    S->>F: run flow (policies, budgets, sampling)
    F->>A: one hash-chained record per agent call
    F-->>S: outputs · confidence · escalations · cost
    alt ok
        S->>R: orders.decisions
    else escalated (human gate)
        S->>R: orders.review
    else invalid, blocked or failed
        S->>R: orders.dlq
    end
    S->>B: commit the group's offset (only after results are written)
```

| Guarantee | How |
|---|---|
| **Checked before it runs** | E122: the flow and its inputs exist, mappings read from `event`, no result topic equals the source topic (no endless loops) |
| **Nothing is dropped** | Every event ends in exactly one result topic; a route you do not declare falls back to `to topic` |
| **Durable, at-least-once** | Every event is written and fsync'd before it is acknowledged. A group's offset moves only after results are written, so a restart resumes exactly where it stopped |
| **Many writers, one order** | File locks keep offsets gap-free and unique when several programs write to a local bus at once |
| **Governed like any run** | Each event gets its own run ID, audit chain, budget checks and review-queue entry |
| **Observable** | Per-stream metrics: events/s, latency p50/p95, ok / escalated / dead-letter counts, tokens, $ and Wh (`runs/streams/<name>/metrics.json`); `algo pulse tail` shows any topic |
| **Secure** | Topic and group names cannot escape the bus folder. A served bus requires a bearer token (`ALGO_PULSE_TOKEN`) and refuses to listen beyond localhost without one |

`algo.config.json` names each bus: `"pulse": {"market": {"dir": "pulse/market"}}` for a local folder, or `{"url": "http://10.0.0.5:7070", "token_env": "PULSE_TOKEN"}` for a served bus. Two enterprise applications ship with streams: the **Algo Trading Desk** (order intents → pre-trade risk gate) and the **SOC Incident Command** (SIEM alerts → incidents). CI starts a real AlgoPulse server on every push and runs the trading desk through it.

## 8. Quantum applications

<p align="center"><img src="docs/images/algolang-quantum.svg" alt="A portfolio problem becomes a QUBO, runs as a QAOA circuit with one qubit per asset, is measured 2,048 times and checked against the exact classical optimum; only a VERIFIED answer reaches the risk review and the human approver" width="100%"></p>

Quantum computers are suited to hard combinatorial choices: which assets to hold, which jobs share a shift, which route a van takes. Their answers are probabilistic and today's devices are noisy, so a quantum result should never drive a decision unchecked. AlgoLang treats a quantum computer like any other system: agents reach it only through **declared, granted, audited tools**, under **limits written in the policy**, and every optimisation result is **checked against the exact classical optimum** before an agent may act on it.

```algo
tool quantum.portfolio                         // a company tool built on algoquantum.solve_qubo

agent QuantumOptimizer(request: text, universe: text) -> text {
    role   "Quantum optimisation engineer"
    goal   "Choose the portfolio for {request} with QAOA, from {universe}"
    uses   quantum.portfolio
    policy { shots 2048  max qubits 12 }       // a 16-asset universe is BLOCKED before it runs (E123 checks the limits)
}

flow main(request: text) {
    universe  = Universe(request)
    portfolio = QuantumOptimizer(request, universe)
    if portfolio contains "VERIFIED" {         // deterministic guard: an unverified quantum answer is never used
        fit = RiskReview(request, portfolio)   // uncertain<score>, sampled 5×
        if fit > 0.7 and fit.confidence >= 0.75 { emit portfolio, fit, Proposal(request, portfolio) }   // 👤 approves
        else { emit portfolio, fit, ClassicalFallback(request, portfolio) }
    } else {
        emit portfolio, ClassicalFallback(request, portfolio)
    }
}
```

| Built-in tool | What it does | Typical use |
|---|---|---|
| `quantum.run` | Runs an OpenQASM 2.0 circuit and returns measurement counts (built-in simulator or Qiskit Aer) | Teaching, circuit experiments, Qiskit interoperability |
| `quantum.qubo` | Solves a QUBO with QAOA; the answer is `VERIFIED` or reported with its `GAP` to the exact optimum | Portfolio selection, feature selection, facility location |
| `quantum.maxcut` | Splits a weighted graph (`"A-B:3, B-C:1"`) into two groups with QAOA max-cut, verified | Shift and crew scheduling, network partitioning, load balancing |
| `quantum.grover` | Grover search for marked items among 2ⁿ, with the classical query count for comparison | Search and constraint-satisfaction teaching |
| `quantum.random` | Random bits, or "pick k of n" sampling, from measured qubits | Unpredictable audit sampling, randomised controls |
| `quantum.routes` *(v0.3.3)* | One route per shipment at the lowest total cost, with shared-lane clash costs; a QUBO solved by QAOA, `VERIFIED` and checked `FEASIBLE` | Logistics, fleet and crew assignment |
| `quantum.scenarios` *(v0.3.3)* | Monte Carlo value at risk and expected shortfall, plus a quantum amplitude estimation (QAE) of the tail probability with its error bound and oracle-call count | Market and credit risk, limit monitoring |
| `pqc.scan` *(v0.3.3)* | Reads a cryptography inventory and flags what Shor's and Grover's algorithms would break or weaken, with Mosca's harvest-now-decrypt-later test and the NIST FIPS 203/204/205 replacement | Quantum-safe migration planning |
| `circuit.Name` *(v0.3.3)* | Every `circuit` block in the program | Your own algorithms, teaching, OpenQASM export |
| `quantum.vqe` *(v0.6)* | Ground-state energy by VQE (Rotosolve), checked against exact diagonalisation; readout mitigation and zero-noise extrapolation on noisy devices | Chemistry (H₂), materials (Ising, Heisenberg) |
| `quantum.kernel` *(v0.6)* | Quantum-kernel classification against a tuned classical RBF kernel, 5-fold cross-validated | Honest quantum machine learning studies |
| `quantum.amplitude` *(v0.6)* | Tail probability by amplitude estimation within its guaranteed bound, against Monte Carlo | Financial and operational risk |
| `quantum.knapsack` · `quantum.colouring` *(v0.6)* | QUBO builders checked against dynamic programming or a proper colouring | Capital budgeting, frequency and timetable assignment |

### Write circuits in AlgoLang (v0.3.3)

```algo
// Grover search over 4 items for item 3 (|11⟩)
circuit Grover2 {
    qubits 2
    h q0, q1                     // one-qubit gates can list several qubits
    cz q0, q1                    // oracle
    h q0, q1   x q0, q1   cz q0, q1   x q0, q1   h q0, q1     // diffusion
    measure
}

agent Search(question: text) -> text {
    goal   "Run Grover's search and report which item was found, for {question}"
    uses   circuit.Grover2          // the circuit is a tool: declared, granted, audited
    policy { shots 1000  max qubits 4 }
}

flow main(question: text) {
    found = Search(question)
    if found contains "11: 1000 (100%)" { emit found, Verified(found) }    // check the quantum result exactly
    else { emit found, Investigate(found) }
}
```

The compiler checks every circuit (**E124**): known gates (`h x y z s t rx ry rz p u1 u2 u3 cx cy cz ch crz cp swap ccx …`), the right number of qubits and angles, qubits that exist, and angles such as `pi/4`. Then:

```bash
algo quantum list   circuit_lab.algo           # circuits and their sizes
algo quantum run    circuit_lab.algo Grover2   # counts as a histogram
algo quantum export circuit_lab.algo --out qasm/   # OpenQASM 2.0 for Qiskit, IBM Quantum, Braket …
```

### Four quantum applications

```mermaid
flowchart LR
    P["Business problem"] --> M["Quantum model<br/>QUBO · circuit · amplitude estimation"]
    M --> Q["Quantum tool<br/>shots · max qubits"]
    Q --> V{{"Classical check<br/>exact optimum · feasibility · error bound"}}
    V -- "VERIFIED" --> R["Agent review<br/>uncertain&lt;score&gt;"] --> H(["👤 human approves"])
    V -- "GAP · INFEASIBLE · BREACH" --> F["Classical fallback<br/>or escalation"]
    Q --> A[("audit log")]
    classDef navy fill:#0e2140,stroke:#c9a227,color:#f4f1e8;
    classDef gold fill:#c9a227,stroke:#0e2140,color:#0e2140;
    class P,M,Q,R,F navy; class V gold;
```

| Application | Program | Quantum method | The governed decision |
|---|---|---|---|
| **Portfolio optimisation** | [`quantum-optimization-lab/programs/portfolio_optimizer.algo`](enterprise-apps/quantum-optimization-lab/programs/portfolio_optimizer.algo) | QAOA on a portfolio QUBO, one qubit per asset | VERIFIED portfolio → risk review (sampled 5×) → paper proposal for a person to approve |
| **Quantum-safe security** | [`soc-incident-command/programs/pqc_readiness.algo`](enterprise-apps/soc-incident-command/programs/pqc_readiness.algo) | Shor/Grover threat model, Mosca's rule | broken-today crypto opens an incident; URGENT systems need the CISO's sign-off on a migration plan to ML-KEM / ML-DSA / SLH-DSA |
| **Monte Carlo risk** | [`algo-trading-desk/programs/risk_scenarios.algo`](enterprise-apps/algo-trading-desk/programs/risk_scenarios.algo) | One-factor Monte Carlo from qubit draws, plus quantum amplitude estimation of the tail probability | VaR above the desk limit goes to the risk committee (a person decides); otherwise a risk note |
| **Logistics routing** | [`supply-chain-control-tower/programs/route_optimizer.algo`](enterprise-apps/supply-chain-control-tower/programs/route_optimizer.algo) | QAOA on a one-hot routing QUBO with lane-clash costs | VERIFIED and FEASIBLE plan → dispatch (human gate); otherwise the classical optimum |
| Circuit lab | [`quantum-optimization-lab/programs/circuit_lab.algo`](enterprise-apps/quantum-optimization-lab/programs/circuit_lab.algo) | Bell, GHZ and Grover circuits written in AlgoLang | the Grover result is checked exactly before it is reported |

Each program has an `eval` block and behaviour tests that run in CI.

**What makes it trustworthy**

- **Exact verification.** The simulator holds every amplitude, so the true optimum is known up to the qubit limit. The tool reports `VERIFIED`, or `GAP: … % worse`, plus P(optimal) and the approximation ratio.
- **Limits in the policy.** `shots N` and `max qubits N` per agent, `"quantum": {"max_qubits": …}` for the whole organisation; the stricter limit wins. Bigger circuits are `BLOCKED`.
- **Reproducible.** Runs are seeded, so the same request gives the same answer, as audit and `algo replay` require.
- **Honest about the hardware.** Every answer names its backend. The built-in simulator is checked against Qiskit on every CI run (fidelity error below 10⁻¹²). It computes what an ideal quantum computer would return, on a classical computer, so it is correct but not faster. Amplitude estimation is simulated exactly from its phase-estimation statistics; its quadratic speed-up over Monte Carlo needs fault-tolerant hardware. `pqc.scan` applies published rules (it is not a penetration test), and its time-to-quantum-threat is an assumption you set. Since v0.6 the same tools run on noisy simulators and on IBM, Braket and Azure hardware (see [§3](#v06-quantum-ai)).

The [**Quantum Optimization Lab**](enterprise-apps/quantum-optimization-lab/) also has a max-cut shift scheduler and quantum-random audit sampling. Install with `pip install "algolang[quantum]"` (NumPy). For Qiskit Aer, also `pip install qiskit qiskit-aer` and set `"backend": "qiskit-aer"`.

## 9. The language

<p align="center"><img src="docs/images/sections/09-language.svg" alt="From .algo source to a governed run" width="100%"></p>

### The language in one screen

```algo
model smart = "claude-sonnet-5-5"
tool  web.search

agent Researcher(topic: text) -> text {
    role  "Senior research analyst"
    goal  "Find five verified facts about {topic}"
    uses  web.search                 // capability must be declared
    model smart
    policy {
        budget tokens 6000
        retry 2
        require human when confidence < 0.70
        forbid gender, caste, religion
    }
}

flow main(topic: text) {
    facts = Researcher(topic)
    [a, b] = par { Writer(facts), Writer(facts, tone = "simple") }
    notes  = par for c in criteria { Reviewer(c, a) }
    if Reviewer(a) < 0.8 { a = Writer(facts) }
    emit a, b
}
```

**Types:** `text`, `score` (0–1), `list`, `json`, `bool`. Every agent call returns its value together with a confidence and provenance.

### Rust-style types and control flow (v1.6, in development)

Five ideas from Rust that suit agents: a fixed set of answers, failure as a value, "no answer" as an answer,
exhaustive `match`, and bindings that do not change by accident. All of them are checked by the compiler and enforced
by the runtime, on both engines (generated Python and the AlgoVM). Programs that do not use them are unchanged.

```algo
enum Verdict { Approve, Reject, Investigate }      // Decide may only answer one of these

agent Extract(claim: text) -> Result<text> { … }    // Ok(facts), or Err(reason) if the call fails
agent PolicyNumber(claim: text) -> Option<text> { … }   // Some(number), or None: no guessing
agent Decide(facts: text) -> Verdict { … }

flow main(claim: text) {
    let facts = Extract(claim)?              // Err stops the flow here and reports why
    let mut note = "no policy number quoted" // `let` cannot change; `let mut` can
    match PolicyNumber(claim) {
        Some(n) => { note = n }
        None    => { }
    }
    match Decide(facts) {                    // leave out a case and the compiler refuses (E139)
        Approve     => { emit Letter(Verdict.Approve, facts), note }
        Reject      => { emit Letter(Verdict.Reject, facts), note }
        Investigate => { emit "Sent to the fraud team", note }
    }
}
```

| Feature | What it means for an agent | Checked by |
|---|---|---|
| `enum Name { A, B, C }` | The agent must answer exactly one variant. Live models are told the variants; any other answer is retried, then refused. `Verdict.Approve` is a value you can pass to another agent. | E138, runtime |
| `-> Result<T>` | A failed call (over budget, timed out, invalid answer, blocked by policy) becomes `Err(reason)` instead of ending the run. The failure is still in the audit log. | E140 |
| `-> Option<T>` | The model may say there is no answer, and that becomes `None` rather than a made-up value. | E140 |
| `match v { … }` | Works on an enum, a `Result` (`Ok(v)`, `Err(e)`) or an `Option` (`Some(v)`, `None`). Every case must be handled, or `_` given; `Ok(v)` keeps the answer's `.confidence`. | E139 |
| `x = Agent(…)?` | `Ok` / `Some` gives the value; `Err` / `None` stops the flow, emits the error, records a `stopped` line in the audit chain, and the run reports status `stopped`. | E140 |
| `let` / `let mut` | A `let` binding cannot be assigned again; `let mut` can, but keeps its type. A new `let` shadows the old one. Plain `x = …` works as before. | E141 |

A `Result` or `Option` must be unwrapped (with `match` or `?`) before it is compared, passed to another agent or
asked for its `.confidence`. Try it in the [playground](https://drssnaiml1-cell.github.io/algolang/playground.html):
*Rust-style: enum, Result, Option, match* and *Missing case*. Full example:
[`examples/rust_style.algo`](examples/rust_style.algo).

### Compile-time checks

| Code | Rule |
|---|---|
| E100 | Syntax error |
| E101 | Calling something that is not an agent (the core rule) |
| E102 | Wrong number or name of arguments |
| E103 | Undefined variable |
| E104 | Agent uses a tool that was never declared (no ambient capabilities) |
| E105 | Unknown type |
| E106 | Unknown model |
| E107 | Duplicate definition |
| E108 | Agent takes a policy-forbidden attribute as an input |
| E109 | Goal mentions a `{name}` that is not a parameter |
| E110 | Comparing a non-score value |
| E111 | No `flow main` |
| E112 | Agent without a goal |
| E113 | `[a, b] =` does not match the `par` block |
| E114 | `par for` over a non-list |
| E115 | Tool not allowed by the organisation policy (`allowed_tools`) |
| E116 | Circular `use` import |
| E117 | `uncertain<T>` value compared without checking its `.confidence` in the same condition |
| E118 | `.confidence` read on something that is not an agent result, or another attribute read |
| E119 | `eval` block error: unknown flow, input, agent, tool or status |
| E120 | `tool … from mcp "server"` names a server missing from `mcp_servers` in `algo.config.json` |
| E121 | Bad policy value: unknown currency or energy unit, or `samples` outside 1–15 |
| E122 | `stream` block error: unknown flow or input, mapping not read from `event`, a result topic equal to the source topic, or `max in flight` outside 1–256 |
| E123 | Quantum policy or tool error: `shots` outside 1–100000, or `max qubits` outside 1–24 |
| E124 | `circuit` block error: no or too many qubits, unknown gate, wrong number of qubits or angles, a qubit that does not exist, a bad angle, or a duplicate circuit |
| E125 | High-risk flow without human oversight (`require human when …`, `require human for always` or `require approvals N`) |
| E126 | High-risk program without a fairness test (`expect fair across …`) or a robustness test (`expect robust …`) |
| E127 | High-risk program: an agent does not mask personal data (`redact pii`), or a reviewed decision is not explained (`explain with evidence`) |
| E128 | A forbidden attribute reaches an agent through one of its tools |
| E129 | Risk declaration error: unknown level, no `disclose` for limited or high risk, no purpose, or high risk without signed audit logs |
| E130 | Trust value error: `require approvals` outside 1–5, `retain` outside 1–3650 days or not audit/traces, `expect fair` with fewer than two values, unknown perturbation or consistency outside 0–1 |
| E131 | Argument type mismatch (v0.7): a text value passed where an agent declares a `score`, `list`, `bool` or `json` parameter |
| E132 | Typed message error (v1.0): unknown field or type, a field defined twice, a reserved field name, a type that contains itself, or an uncertain typed message |
| E133 | Package error (v1.0): a `use "pkg:…"` file that is not installed, not in algo.lock, or changed since it was installed |
| E134 | Contract error (v1.1): an `ensure` that calls an agent, does not check `result`, or reads an unknown name or field |
| E135 | Consensus error (v1.2): a quorum that is not a true majority, agents that are not independent or answer different kinds of value, or a `within` that does not suit them |
| E136 | Ontology error (v1.3; v1.4 adds passwords in source): a term without a valid column, a measure that does not aggregate or would change data, one word naming two terms, columns or joins missing from the data source, `grounded in` an unknown ontology, or a high-risk program grounded in uncertified terms |
| E137 | Vision error (v1.5 AlgoVision™): an agent returning `image`, an image field in a typed message, `uncertain<image>` or an image parameter with a default, `explain with regions` without an image parameter, more image parameters than `budget images` (1–20), a contract that reads an image, image perturbations without an image input, `expect regions` without a region-explaining agent, and in a high-risk program an image agent without `strip metadata` or a reviewed one without `explain with regions` |
| E138 | Enum error (v1.6): an enum defined twice or with fewer than two variants, a variant listed twice or named `Ok`, `Err`, `Some`, `None` or `_`, an enum with the name of a type, agent or flow, an enum field in a typed message, or a variable named like an enum |
| E139 | Match error (v1.6): a case not handled (add it, or `_`), an unknown variant, a case handled twice, a pattern that does not fit the value (`Some` on a `Result`), a case after `_`, or `match` on a value that is not an enum, `Result` or `Option` |
| E140 | `Result` / `Option` misuse (v1.6): `?` on a plain value, a `Result` or `Option` as an input or nested in another, or `.confidence` read before unwrapping |
| E141 | Immutable binding (v1.6): assigning again to a `let` name or a `match` binding, or giving a `let mut` name a value of another type |

Errors from imported modules are reported with the file name, and the org config is enforced at compile time: a forbidden attribute or an ungranted tool is an error before anything runs.

## 10. Governance and runtime guarantees

<p align="center"><img src="docs/images/sections/10-governance.svg" alt="Defence in depth for every agent call" width="100%"></p>

**The life of one agent call**

```mermaid
flowchart LR
    A(["call Agent(x)"]) --> B{"forbidden<br/>attribute?"}
    B -- yes --> X1["⛔ blocked<br/>(policy violation)"]
    B -- no --> C{"tool allowed<br/>and granted?"}
    C -- no --> X1
    C -- yes --> D{"tokens · $ · Wh<br/>within budget?"}
    D -- no --> X1
    D -- yes --> E{"cached?"}
    E -- yes --> H
    E -- no --> F["model call<br/>(samples N for uncertain types)"]
    F --> G["confidence =<br/>model × agreement"]
    G --> H{"confidence<br/>≥ human gate?"}
    H -- yes --> I(["✅ value + provenance"])
    H -- no --> J(["👤 review queue"])
    X1 --> L[("audit log<br/>prev → hash")]
    I --> L
    J --> L
    classDef ok fill:#0e2140,stroke:#6cc28a,color:#f4f1e8;
    classDef bad fill:#3a1414,stroke:#e0705c,color:#f4f1e8;
    classDef gate fill:#c9a227,stroke:#0e2140,color:#0e2140;
    class I ok; class X1 bad; class B,C,D,E,H gate;
```

- **Policy enforcement:** token budget, retries, timeout, forbidden-attribute blocking, and a human-in-the-loop gate on low confidence.
- **Concurrency:** `par` and `par for` run on a thread pool.
- **Audit trail:** one JSONL record per agent call, holding the model, input hash, confidence, tokens, status, policy and tool calls. Records are hash-chained (`prev` → `hash`) and checked with `algo audit verify`.
- **Org policy:** `algo.config.json` is merged into every agent's policy (stricter wins). It also enforces a run-wide token cap and a list of allowed tools.
- **Human review queue:** escalated calls are written to an event-sourced queue (`algo review`, the Studio Governance tab, `al.review`).
- **Cache:** identical calls are answered from SQLite at zero tokens (`cache` policy, or `"cache": true` in the config).
- **Uncertainty (v0.3):** `uncertain<T>` agents are sampled `samples N` times; scores are averaged, other types are decided by majority vote, and confidence blends the model's own confidence with how much the samples agree. Every audit record shows the number of samples and their spread.
- **Money and energy (v0.3):** each call is priced from the `pricing` table (USD per million input/output tokens, convertible to INR) and the `energy` table (Wh per 1,000 tokens, grid CO₂ intensity). Per-agent budgets and run caps are checked before the call. The default prices and energy figures are placeholders: set your own in `algo.config.json`. Offline runs show the *estimated* live cost.
- **Traces and replay (v0.3):** `--trace` records every call's inputs and outputs, and `ReplayBackend` answers from them.
- **Backends:**
  - `mock` (deterministic, offline) is for teaching and CI.
  - `live` calls Claude via the `anthropic` SDK.
  - `replay` answers from a recorded trace (v0.3).

## 11. Python SDK

<p align="center"><img src="docs/images/sections/11-sdk.svg" alt="The Python SDK workflow" width="100%"></p>

```python
import algolang as al

al.configure(forbid=["salary", "caste"], min_human_below=0.75)       # org policy
best = al.domains.search("our servers are down")[0]                  # → itops.incident_triage
prog = al.pack(best["id"])
r = prog.run(incident="Login API returning 500 for all users")
print(r.status, r.values, r.stats)

results = prog.run_batch([{"incident": t} for t in tickets], workers=16)

@al.tool("company.directory", "Look up an employee's team")
def directory(query): ...

plan = al.compose("screen this CV fairly for a data analyst role")   # prompt → program
al.review.pending(); al.review.approve(item_id, reviewer="Dr. S")    # human in the loop
al.audit.verify("runs/claims_triage.audit.jsonl")                    # tamper check
```

## 12. For developers

<p align="center"><img src="docs/images/sections/12-developers.svg" alt="Three developer tracks" width="100%"></p>

[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) has three tracks:

1. **Application developers:** the SDK, company tools, `*.algotest.json` behaviour tests, and `algo dev ci`.
2. **Language contributors:** the architecture, recipes for new syntax, error codes, tools and packs, and the test suite.
3. **Maintainers:** CI, releases, the website and the container.

Start with [CONTRIBUTING.md](CONTRIBUTING.md). Want to build a whole application? See the [Call for enterprise application developers](#call-for-enterprise-application-developers).

```bash
git clone https://github.com/drssnaiml1-cell/algolang && cd algolang
pip install -e ".[dev]"
make check        # ruff + pytest + lint of every .algo file
```

## 13. Roadmap: from v0.1 to v1.5, and beyond

<p align="center"><img src="docs/images/sections/13-roadmap.svg" alt="Roadmap timeline" width="100%"></p>

**AlgoLang 1.5 is released** (see [§3](#3-whats-new-in-v15-algovision-trustworthy-vision-language-models)): every release planned since v0.1 has shipped, one at a time, each with tests, CI, documentation and figures. What comes next is in **[ROADMAP.md](ROADMAP.md#after-15)**: an AlgoVM for the browser and edge devices, organisation-wide registries with publisher certificates, and federated review across teams.

| Version | Theme | Status |
|---|---|---|
| v0.1 | The language: agents, flows, policies, compiler, runtime | Released |
| v0.2 | Enterprise: modules, org policy, 120 domain packs, audit, review queue, SDK, three modes | Released |
| v0.3 | Uncertainty, evals and replay, MCP, cost and energy budgets, language server, deterministic guards | Released |
| v0.3.1 | Real-time `stream` blocks | Released |
| v0.3.2 | Quantum tools preview: QAOA verified exactly, OpenQASM, Grover, quantum policies | Released |
| v0.3.3 | Quantum circuits in the language; quantum-safe security, Monte Carlo with amplitude estimation, logistics routing | Released |
| v0.3.4 | AlgoPulse™, AlgoLang's own real-time event engine; animated figures for every section and every application | Released |
| v0.4 | Trustworthy AI: risk levels, privacy, explanations, untrusted tools, four-eyes review, signed audit, fairness and robustness tests, system cards, evidence packs, trust reports | Released |
| v0.4.1 | LLM & SLM graph optimisation: SLM-first cascades, exact model assignment over the agent graph, local small models, `agent_models` routing | Released |
| v0.5 | Ten large-scale domain applications: ML & DL, RL, responsible & explainable AI, NLP, Indian languages, digital health, network biology, engineering, smart cities, transport | Released |
| v0.6 | Quantum AI: IBM, Braket and Azure backends, noise and mitigation, QPU budgets, uncertain and bounded quantum results, VQE, kernels, amplitude estimation, post-quantum audit | Released |
| v0.7 | Interoperability: flows and agents as MCP servers, argument types (E131), typed inputs, token streaming, cost and energy dashboard | Released |
| v1.0 | Native runtime and ecosystem: typed agent-to-agent messages, AlgoIR and the AlgoVM, signed packages and a public registry, Studio single sign-on and roles | Released |
| v1.1 | Accountable decisions: agent contracts (`ensure`), what-if audits (`algo whatif`), governance diff (`algo diff`) | Released |
| v1.2 | Collective and adversarial assurance: consensus blocks, red-team testing (`algo redteam`), decision notices (`algo explain`) | Released |
| v1.3 | Ontology as code: certified terms, measures and joins; `grounded in` agents; `algo ontology` discover · certify · ask · validate; MCP tools | Released |
| v1.4 | AlgoOnto™: SQLite, DuckDB and PostgreSQL; drift detection; OWL/RDF and JSON-LD export; graph view in the CLI and Studio · [examples](examples/v14) (1.4.1) | Released |
| **v1.5** | AlgoVision™, trustworthy vision-language models: `image` inputs, `strip metadata`, `explain with regions`, `budget images`, image provenance, image robustness and red teaming · [examples](examples/v15) | **Current · 1.5.0** |

## 14. Repository layout

<p align="center"><img src="docs/images/sections/14-layout.svg" alt="Repository layout" width="100%"></p>

```
RUN_GUIDE.md                  how to install and execute, step by step
algolang/__init__.py          Python SDK (import algolang)
algocli_ext.py                enterprise commands: init, domains, pack, batch, review, audit, report, chat
algoprompt.html               Prompt-based UI (algo ui)
packs/<sector>/*.algo         120 domain packs + packs/catalog.json
tools/make_packs.py           generator for the domain packs (add your own domains here)
tools/build_site.py, web/     the website and browser playground (GitHub Pages)
algodev.py                    developer track: algo dev lint | test | graph | new-tool | new-pack | ci
tests/                        pytest suite (run with make check)
pyproject.toml                packaging: pip install builds the algo command and the SDK
.github/workflows/            CI, releases, Pages and container publishing
DEVELOPER_GUIDE.md            application, contributor and maintainer tracks
AlgoLang_Notebook.ipynb       Jupyter / Google Colab notebook (self-contained)
algomagic.py                  %%algo notebook extension
algoshell.py                  interactive shell (algo shell)
algostudio.py, .html          AlgoLang Studio graphical IDE (algo studio): Domains, Batch, Governance tabs
algoagent.py                  AI program writer and wizard (algo ask, algo wizard)
install.bat / install.sh      one-time installers (Windows / Linux, macOS)
algo.bat / algo               the `algo` command
requirements*.txt             Python dependencies (lark; anthropic for --live; numpy for quantum tools)
Dockerfile                    container environment
grammar.lark                  formal grammar (Lark EBNF)
algoc.py                      compiler: parse → AST → checks → Python codegen
algoruntime.py                runtime engine
algoeval.py                   eval blocks, traces and replay (algo eval, algo replay)        — v0.3
algowhatif.py                 what-if audits: replay a decision with inputs changed (algo whatif) — v1.1
algodiff.py                   governance diff between program versions (algo diff)          — v1.1
algoredteam.py                red-team testing: attacks a program offline (algo redteam)     — v1.2
algoexplain.py                decision notices for the people affected (algo explain)        — v1.2
algoonto.py                   AlgoOnto™ ontology as code: discover, certify, ask, validate, drift, export, graph (algo onto) — v1.3, v1.4
algovision.py                 AlgoVision™ trustworthy vision-language models: image inputs, metadata stripping, region checks, image perturbations — v1.5
examples/v15/                 AlgoVision™ example: a motor-claim photo with planted metadata, assessed, grounded and red-teamed
algomcp.py                    MCP client and tool bindings (algo mcp)                         — v0.3
algolsp.py                    language server (algo lsp)                                      — v0.3
algotrust.py                  privacy, untrusted-tool fencing, Ed25519 signing, retention, perturbations — v0.4
algoassure.py                 system cards, trust reports, evidence packs (algo card / trust / evidence) — v0.4
algostream.py                 stream blocks: routing, metrics, at-least-once (algo stream)    — v0.3.1
algopulse.py                  AlgoPulse™ event engine: durable topics, groups, server (algo pulse) — v0.3.4
algoquantum.py                quantum tools: simulator, OpenQASM, QAOA + exact check, Grover — v0.3.2;
                              circuit blocks, routing, Monte Carlo + QAE, PQC readiness — v0.3.3
algoqpu.py                    Quantum AI: hardware backends, noise, budgets, bounded checks, VQE,
                              kernels, amplitude estimation, provenance and replay — v0.6
algoserve.py                  serve flows and agents as an MCP server (stdio, HTTP) — v0.7
algoir.py                     AlgoIR (portable, signed programs) and the AlgoVM — v1.0
algopkg.py                    packages, registries and algo.lock — v1.0
algoauth.py                   Studio single sign-on (OIDC) and role-based access — v1.0
docs/images/                  animated SVG figures: sections/, apps/ (drawn from the programs), Studio screenshots
tools/make_figures.py         regenerates every figure (CI checks they match the code)
examples/v03/                 tour of v0.3: MCP demo server, uncertain<T>, budgets, eval
examples/50-programs/          the 50 programs from "AlgoLang: 50 Sample Programs" + inputs.json
docs/                         language manual (LaTeX + PDF) and AlgoLang_50_Sample_Programs.pdf
enterprise-apps/              22 governed enterprise applications (incl. Algo Trading Desk, Quantum Optimization Lab, AlgoGraph™, the ten v0.5 domain apps and the v0.6 Quantum AI Lab)
ROADMAP.md                    v0.4 Trustworthy AI, v0.5 domain applications, v0.6 Quantum AI, later releases
examples/*.algo               source programs (bad_example.algo shows every error)
vscode-algolang/              VS Code extension: highlighting + the language server
.vscode/tasks.json            Ctrl+Shift+B to run the open .algo file
```

## 15. Author and licence

<p align="center"><img src="docs/images/sections/15-author.svg" alt="Author and licence" width="100%"></p>

AlgoLang is designed by **Dr. S. Satyanarayana, Ph.D., PDF (AI)**, Founder, CEO & Chief Agentic AI Scientist of **AlgoProfessor AI R&D Solutions**, Hyderabad.

- 🌐 [www.algoprofessor.com](https://www.algoprofessor.com)
- Contact: ceo@algoprofessor.com

### Licence

Apache License 2.0. See [LICENSE](LICENSE). Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
