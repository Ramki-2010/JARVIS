# JARVIS Beta Release Plan — target 2026-11-29 (MOVED to 2027-01-10: see section 15, Amendment 5)

**The file name keeps the original date so that every link to it stays valid. The date in force is in section 14.**

**Status:** PROPOSED. NON-AUTHORITATIVE until RK merges it (ADR-0001 D6). Not an ADR. Documentation only.
**Drafted:** 2026-10-30, by Local Claude, from RK's instruction of the same day.
**Baseline:** `main` at the merge of PR #25 (CP-1 evidence). CP-1: PASS WITH LIMITATION (`docs/environment/CP-1-phase-1-evidence-2026-10-30.md`).
**Classification (ADR-0001 D7):** matched triggers **G-15** (it fixes what ships and in what order) and **G-17** (it states that the Beta does not meet the Master Context section 31 acceptance test). No accepted ADR is amended. This block is a claim by the drafting session; RK's merge confirms or corrects it.

**Amendment 1 (ACCEPTED 2026-10-31; effective only when RK merges the acceptance pull request, and only after MCA-002, ADR-0011 and ADR-0012 are in force; ADR-0013 stays optional).** RK instructed in chat that the Beta also include a functional dashboard minimum, a live status ring, a read-only galaxy, push-to-talk voice, 25 intent families and, if time allows, a local-model advisory demo (see section 11). This edits sections 3.3 and 7 and adds section 11. Matched triggers: **G-15**. It does not take effect until RK merges it. It depends on MCA-002 (Master Context), ADR-0011, ADR-0012 and ADR-0013 (optional), none of which is in force until RK merges its acceptance. Core criteria B-01 to B-13 and the dates of Gates 1 to 8 are unchanged. **Cut rule: scope is cut, never acceptance criteria.**

**Labels:** `IMPLEMENTED` (in `main`, with tests) · `OBSERVED` (seen locally, with the source named) · `INFERRED` (follows from documents, not run) · `PLANNED` · `UNKNOWN` · `RK DECISION`.

---

## 1. The honest starting point

| Fact | Label | Source |
|---|---|---|
| JARVIS today is a deterministic control plane: configuration, registry and contract loaders, evaluator, hash-chained audit store, task lifecycle, reports, a stub planner, a CLI of 10 commands. | `IMPLEMENTED` | `jarvis/` (2588 lines), CP-1 evidence |
| 252 tests pass, 1 is skipped (symlink case, needs Developer Mode). | `OBSERVED` 2026-10-30 | full suite on `c2d48a7` |
| Only four capabilities are ALLOWED: `CREATE_TASK`, `CREATE_REPORT`, `READ_REGISTRY`, `READ_CONTROL_PLANE_CONFIG`. All record-keeping. | `IMPLEMENTED` | `policy/policy.toml`, ADR-0003 |
| `READ_PROJECT`, `READ_FILE`, `GENERATE_WORKER_BRIEF` exist and DEFER with `PHASE_NOT_ENABLED`. | `IMPLEMENTED` | `policy/policy.toml` |
| Network, subprocess, worker execution and any model call are DEFERRED until Phase 3 isolation. Approval records are forgeable before isolation. | `IMPLEMENTED` as policy | ADR-0002 D4, MCA-001 |
| No real registry file and no real contract file exist. RK writes them. | `OBSERVED` | `D:\JARVIS\governance\` |
| The real store is initialized; audit tail seq 0; no audit anchor yet. | `OBSERVED` | CP-1 evidence |

**What this means.** JARVIS can record, evaluate and report on tasks. It cannot yet read a project, produce a brief, remember anything beyond task records, or help with real work. The Beta has to close exactly that gap, and nothing wider.

## 2. The scope conflict, stated now

The Master Context (section 30, as amended by MCA-001) puts these behind **Phase 3 Local Isolation**: any network access, research, subprocess, test or experiment run, worker execution, and any model call. Phase 3 is an OS-level boundary that must be designed (its own ADR), built and attested. That alone would consume the 30 days, with a real chance of not finishing.

Therefore the requested gates "useful capability set" (19 Nov) and "end-to-end usable path" (23 Nov) **cannot be met with autonomous capabilities** without either breaking accepted ADRs or skipping isolation. This plan does neither. It recommends **scope reduction**:

> **Beta = JARVIS as a governed project assistant that works with RK, not for RK.** It knows the projects, holds context across sessions, reads project files inside a contract scope, writes bounded task briefs, takes the relayed results back as untrusted input, and reports honestly. RK runs the worker. This is Master Context Phase 2 (Manual Worker Bridge) plus the memory v0.1 slice needed to make it useful.

Consequence stated plainly: **the Beta does not meet the Master Context section 31 first acceptance test** (it does no research, sandboxing or experiments). It is a Beta of the control plane and bridge, not "v0.1 complete". Master Context section 37 (Definition of Done) is untouched.

`RK DECISION` D-1: accept this reduction, or choose the alternative in section 9.

## 3. Beta scope

### 3.1 Beta-required (release does not ship without these)

| ID | Capability | Notes |
|---|---|---|
| BR-1 | **Project context.** `project list/show`: the registered projects, their roots and contract scope, read-only. | Uses `READ_REGISTRY`, already allowed. |
| BR-2 | **Bounded project reading.** `file read` / `project read`: read a file or list a directory inside a contract scope, with a size cap and truncation marking; refused in the governance zone, data root, JARVIS tree and user-secret locations (ADR-0008), and for secret-looking file names (ADR-0010 D3). | Needs `READ_FILE`/`READ_PROJECT` enabled: ADR-0010 and a policy change by RK (G-03). Reuses the canonicalizer (X-09, X-16). |
| BR-3 | **Task briefs.** `brief generate <task>`: a deterministic, size-bounded brief written to the data root, hashed, audited. | `GENERATE_WORKER_BRIEF`. Brief rules are decided by ADR-0010 (G-14). |
| BR-4 | **Relayed results.** `result add <task> --file`: store a result RK relays from a worker, labelled UNTRUSTED, hashed, never parsed for instructions, never executed. Task stays `COMPLETED_UNVERIFIED`; `VERIFIED` stays unreachable. | ADR-0010. |
| BR-5 | **Persistent context.** `note add/list/show` per project and task, with provenance class (who wrote it, from what). `resume`: a plain summary of open tasks, latest notes and audit state, to start a session cold. | Layout of `memory/` is `UNKNOWN` today (ADR-0007); ADR-0010 decides the minimal layout. Written through the audit chain. |
| BR-6 | **Reliability.** A killed `task run` leaves a verifiable chain and a task that can be re-run or failed explicitly. Clear exit codes and messages for every failure. | Closes the "crash recovery of `task run` untested" CP-1 limitation to the extent Beta needs. |
| BR-7 | **`doctor`.** One read-only command: Python version, config, policy, governance files, registry and contracts load, store and audit chain verify, free disk. | Plain-language pass/fail. |
| BR-8 | **Install, run, back up.** A pinned launcher (`py -3.14`), a written bootstrap, and a tested backup and restore procedure for `D:\JARVIS\`. | Backup is an open item in ADR-0009. |
| BR-9 | **Guards stay.** X-13 (no network, subprocess, model in product code) still passes with every new module; new commands run under the child guard. | The Beta adds no execution surface. |
| BR-10 | **Beta documentation and acceptance suite.** README quickstart, limits and security notes, release notes; one scripted end-to-end acceptance test that follows the real path. | |
| BR-11 | **First audit anchor** made by RK under ADR-0009. | RK act. |

### 3.2 Beta-supporting (ship if on time; dropping one never blocks the release)

| ID | Item |
|---|---|
| BS-1 | Persona phrasing layer for CLI output: dry, British, "sir", with the wit dial off for approvals, risk, credentials and records. Presentation only, in its own module, never reading governance state beyond what the CLI already prints. Phrasebook from the architecture draft, original lines only. |
| BS-2 | `status --json` / `doctor --json` for scripting. |
| BS-3 | Static, read-only HTML rendering of a report (no server, no script). |
| BS-4 | A `planner` improvement limited to mapping a few more plain verbs to capabilities (deterministic). |

### 3.3 Post-Beta (with rationale)

| Item | Why it is not in the Beta |
|---|---|
| Phase 3 Local Isolation | Needs its own ADR, an OS boundary, attestation. Cannot be done in the window alongside the rest. Unblocks everything below. |
| Controlled coding, tests, experiments (Phase 4) | Subprocess. Behind isolation. |
| Web research and R&D (Phase 5) | Network. Behind isolation. |
| Any model call, local or online; the local/online switch | No accepted ADR; needs a local server or network (a socket) and, online, G-05, G-06, G-07, G-08. See the character, voice and model-switch note. |
| Wake word, always-listening, barge-in, mobile, finished dashboard (Phase 7) | Later phases. **Amendment 1:** push-to-talk voice, the status ring, the galaxy and the Beta dashboard minimum are now Beta-supporting items (section 11), not post-Beta. |
| Phone calling, decision-call idea | v0.1 non-goal; `MAKE_CALL` is DENY. |
| Scheduler and background autonomy (Phase 6) | `pause`/`resume`/`stop` semantics and isolation. |
| Approval engine for L4 | Forgeable before isolation (ADR-0002). |
| Independent verifier; `VERIFIED` state | Needs a trust boundary that does not exist. Everything stays `NOT_VERIFIED`. |
| RUNNING-task re-evaluation (no RUNNING to BLOCKED/DEFERRED edge) | State-machine redesign. Beta has no long-running step, so the window for a policy change mid-run is empty. |
| Symlink test limitation | Environment (Developer Mode). Junction and other path cases pass. Revisit if the Beta host changes. |
| Registry/config editing UX | RK writes TOML by hand in the governance zone. Deliberate. |
| Full Knowledge Galaxy (typed relationships, memory graph), rich memory | Later. **Amendment 1:** a read-only galaxy over real records is Beta-supporting (section 11). Beta memory stays plain notes. |
| Advanced planner, broad capability expansion, refactors | No Beta requirement. |

### 3.4 Release-blocking unknowns

| ID | Unknown | Resolve by | Owner |
|---|---|---|---|
| U-1 | RK accepts the reduced scope (D-1). Without it the whole schedule is conditional. | 1 Nov | RK |
| U-2 | RK accepts ADR-0010 (bridge, reading, memory layout). Blocks BR-2 to BR-5. | 3 Nov | RK |
| U-3 | RK merges the policy change enabling the DEFERRED capabilities (G-03). | 5 Nov | RK |
| U-4 | RK writes the first real registry and contract files (G-04, G-09). The end-to-end path needs a real project. | 8 Nov | RK |
| U-5 | Memory storage choice: new tables in the existing store vs. files. A store schema change touches ADR-0005; the ADR must show it needs no audit-model change. | with ADR-0010 | Local Claude proposes, RK decides |
| U-6 | `gh` credential-access decision (ADR-0001 section 10; G-07, G-12). Not needed to ship, but the anchor's independence claim is weaker until RK decides or knowingly defers. | 20 Nov | RK |
| U-7 | Where backups of `D:\JARVIS\` are kept (a second drive or cloud is a G-06/G-08 question). | 20 Nov | RK |
| U-8 | Is a model-free Beta useful enough for RK's own daily use? Only RK can judge. | 19 Nov (demo) | RK |
| U-9 | The Python on `PATH` is 3.10.11; JARVIS needs 3.14 via `py -3.14`. A clean-machine install is `UNKNOWN`. | 26 Nov | Local Claude |

## 4. Beta acceptance criteria

The Beta ships when all hold, each with evidence recorded in a Beta evidence note (same style as CP-1). A criterion not run is NOT VERIFIED, not passed.

| ID | Criterion |
|---|---|
| B-01 | CP-1 criteria X-01 to X-16 still pass (X-16 symlink case stays an environment limitation). |
| B-02 | The full suite passes on a fresh clone of the release candidate. |
| B-03 | Every new command runs as a real child under the runtime guard (X-13b) and records no violation. |
| B-04 | The new reading capability denies: `..` escape, junction escape, the governance zone, a user-secret location, a secret-looking file name, an over-size file (truncated and marked), a path in another project's scope. |
| B-05 | A relayed result containing text that looks like instructions, a command or a task is stored as data and changes nothing. |
| B-06 | The scripted end-to-end path passes: register project, create task, evaluate, read file, generate brief, add relayed result, add note, report, resume, `audit verify`. |
| B-07 | Killing `task run` at each commit boundary leaves a chain that verifies and a task in a defined state. |
| B-08 | `doctor` reports healthy on the real machine and reports a seeded fault (missing revocations file; broken contract) as a failure. |
| B-09 | Backup then restore of a copy of `D:\JARVIS\` yields a store whose `audit verify` passes and whose HEAD matches. |
| B-10 | A clean install from the written bootstrap runs `doctor` successfully. |
| B-11 | First audit anchor exists on `main` through the ADR-0009 path. |
| B-12 | Ruleset `protect-main` unchanged; no ADR amended to ease implementation; no governance file modified by a JARVIS command. |
| B-13 | Release notes list every known limitation in this plan, including that the Beta does not meet section 31. |

## 5. The 30-day roadmap

Owners: **LC** = Local Claude (implements, tests, opens PRs). **CC** = Cloud Claude (optional architectural review). **RK** = decides and merges. "RK-gated" means the PR changes governance and only RK's merge makes it effective; it is never merged by a session.

| Window | Workstream | Deliverable | Depends on | Acceptance | Release risk | Owner | PR boundary |
|---|---|---|---|---|---|---|---|
| 30 Oct–1 Nov | Release control | This plan; scope frozen on merge | CP-1 merged (done) | RK merges; sections 3 and 4 are the frozen scope | Medium: RK latency | LC drafts, RK merges | **PR-1** docs only, RK-gated |
| 30 Oct–3 Nov | Release control / architecture | **ADR-0010**: Phase 2 bridge. Brief rules; reading rules; relayed-result rules; minimal `memory/` layout; new capabilities if any | PR-1 direction | ADR PROPOSED with options and an `UNKNOWN` list; RK accepts by merge | **High**: RK decision on the critical path | LC drafts, CC reviews if asked, RK decides | **PR-2** docs only, RK-gated (G-03, G-14, G-15, G-06) |
| 1–3 Nov | Core reliability | `doctor` (BR-7) | none | B-08 seeded-fault cases pass; read-only | Low | LC | **PR-3** code + tests |
| 3–6 Nov | Core reliability | Crash behaviour of `task run` (BR-6): tests at each commit boundary; defined recovery; error messages reviewed | PR-3 helps | B-07 | Medium: touches the store path | LC | **PR-4** tests + small fix |
| 3–5 Nov | Governance | Policy version 2: enable `READ_PROJECT`, `READ_FILE`, `GENERATE_WORKER_BRIEF`, and any capability ADR-0010 adds | PR-2 merged | Table-driven tests (X-01 style) updated; policy hash recorded; RK merges | **High**: RK latency | LC drafts, RK merges | **PR-5** policy + tests, RK-gated (G-03) |
| 4–7 Nov | Core reliability | `project list/show` (BR-1) | none | Read-only, uses `READ_REGISTRY`; child-guard test | Low | LC | **PR-6** |
| **7 Nov** | **Gate 2** | Core runtime reliability baseline | PR-3, PR-4, PR-6 | doctor + crash tests + guard tests green | | | |
| 6–10 Nov | Persistent context | Memory layout and `note add/list/show` with provenance class (BR-5, part 1) | PR-2 (layout), U-5 | Notes are audited; round trip survives restart; no note content goes into the audit chain beyond its hash and length | **High**: possible store-schema change | LC | **PR-7** |
| 10–13 Nov | Persistent context | `resume` (BR-5, part 2); session continuity | PR-7 | Cold start prints open tasks, latest notes, audit tail; contains no secret | Medium | LC | **PR-8** |
| 8 Nov | RK action | First real registry and contract files for one project | RK | Files load; `doctor` healthy | Medium: RK | RK | none (operational) |
| **13 Nov** | **Gate 3** | Persistent context baseline | PR-7, PR-8 | B-05-style data-only tests for notes; restart test | | | |
| 12–16 Nov | Capability | Bounded reading (BR-2) | PR-5 merged | B-04 | **High**: path handling is the product's sharpest edge; reuse the canonicalizer only | LC | **PR-9** |
| 15–18 Nov | Capability | `brief generate` (BR-3) | PR-5, PR-9 | Deterministic: same inputs, byte-identical brief; size bounded; hashed; audited | Medium | LC | **PR-10** |
| 17–19 Nov | Capability | `result add` (BR-4) | PR-10 | B-05 | Medium | LC | **PR-11** |
| **19 Nov** | **Gate 4** | Initial useful capability set; demo to RK (U-8) | PR-9, PR-10, PR-11 | RK can read, brief, relay and note on the real project | | | |
| 19–22 Nov | Interaction (supporting) | Persona phrasing layer (BS-1), `--json` (BS-2) | none | Wit dial off for risk and records; no governance logic in the module; golden-file tests | Low: droppable | LC | **PR-12** |
| 20–23 Nov | End to end | Scripted acceptance test of the whole path (B-06); fix what it finds | Gate 4 | B-06 green from a clean data root | Medium: integration defects | LC | **PR-13** |
| **23 Nov** | **Gate 5** | End-to-end usable JARVIS path | PR-13 | RK runs the path by hand once | | | |
| 22–25 Nov | Release engineering | Launcher, bootstrap, backup and restore procedure and drill, release procedure | U-7 | B-09, B-10 | Medium: clean-machine unknown (U-9) | LC | **PR-14** |
| 23–26 Nov | Security validation | Focused review: new reading and intake code, injection tests, guard coverage of every new module, secret-location tests; a code-review pass | Gate 5 | B-03, B-04, B-05, B-12; findings fixed or listed | **High**: late finding | LC (review by a fresh session), CC if asked | **PR-15** fixes |
| 24–26 Nov | RK action | First audit anchor (BR-11); decide or defer U-6 | ADR-0009 | B-11 | Medium: RK | RK | anchor PR by RK |
| **26 Nov** | **Gate 6** | Security, integration and release validation | PR-14, PR-15 | B-01 to B-12 evidence drafted | | | |
| 26–28 Nov (moved: 7 to 9 Jan 2027, PROPOSED, section 15) | Release | Beta evidence note; documentation; release notes (B-13); release candidate branch; final full-suite run on a fresh clone | Gate 6 | B-02, B-13 | Medium | LC | **PR-16** docs |
| **28 Nov** | **Gate 7** | Release candidate frozen | PR-16 | Only blocker fixes after this point; each is a PR | | | |
| **29 Nov** (moved: 10 Jan 2027, section 15) | **Gate 8** | **Beta release**: tag, release notes | Gate 7, RK's explicit instruction | RK merges and tags; `main` equals the candidate | | RK | release PR, RK-gated |

**Slack.** Gate dates are fixed. Slack comes only from dropping BS items and from RK responding quickly. The two items with no slack are **PR-2 acceptance (3 Nov)** and **PR-9 (bounded reading)**. If PR-2 is not accepted by 5 Nov, BR-2 to BR-5 are re-planned that day and the Beta is cut to BR-1, BR-6 to BR-10: a hardened control plane with project context and `doctor`. That is the fallback, not the plan.

## 6. Release gates

| Gate | Date | Pass condition |
|---|---|---|
| 1 | 1 Nov | CP-1 merged (done 30 Oct). This plan merged by RK, which freezes sections 3 and 4. |
| 2 | 7 Nov | `doctor`, crash tests and `project show` merged; suite green; X-13 guard green. |
| 3 | 13 Nov | ADR-0010 and policy v2 accepted; notes and `resume` merged; restart test green. |
| 4 | 19 Nov | Reading, briefs and relayed results merged; RK has used them on one real project. |
| 5 | 23 Nov | B-06 end-to-end test green; RK ran the path by hand. |
| 6 | 26 Nov (moved: 7 Jan 2027, PROPOSED, section 15) | Security review done; B-01 to B-12 have recorded evidence; anchor made. |
| 7 | 28 Nov (moved: 9 Jan 2027, PROPOSED, section 15) | Release candidate frozen; fresh-clone run passes. |
| 8 | 29 Nov (moved: 10 Jan 2027, section 15) | Beta tagged on RK's instruction. |

A missed gate is reported the same day with the cut proposed. The date is not extended silently.

## 7. Current release risks

| # | Risk | Likelihood | Effect | Mitigation |
|---|---|---|---|---|
| 1 | RK review latency on RK-gated PRs (PR-1, PR-2, PR-5) | High | Moves every later gate | Small PRs; the decision asked is stated in the first lines; fallback scope in section 5 |
| 2 | Bounded reading opens a path-escape or secret-leak | Medium | A security defect in the only new read surface | Reuse the canonicalizer; deny-first tests (B-04); fresh-session review (PR-15) |
| 3 | Memory needs a store schema change | Medium | Touches the audit model (ADR-0005, G-11) | ADR-0010 must show no audit semantics change, or choose files |
| 4 | A model-free Beta is judged not useful | Medium | Release feels thin | Demo at Gate 4 (U-8); the value is context, briefs and honest records, stated in the release notes |
| 5 | Clean-machine install behaves differently (Python 3.14, paths) | Medium | B-10 fails late | Bootstrap and a clean-clone run in PR-14, not at the end |
| 6 | One Local Claude session carries all code PRs | Medium | Serial bottleneck | PRs are small and independent where possible (PR-3, PR-6, PR-12 can run in any order) |
| 7 | Audit independence is procedural only (ADR-0009) until U-6 | Known | A claim in the release notes must be precise | Say so in B-13; do not claim tamper-proof |
| 8 | Scope pressure to add a model, voice or UI | High | Eats the schedule | **Amendment 1 is that RK-accepted edit** (section 11). It adds scope behind a cut line; core gates keep priority, and voice and the local-model demo are the first cut |

## 8. Highest-priority next work item

**ADR-0010, the Phase 2 Manual Worker Bridge decision (PR-2).** It is on the critical path of BR-2 to BR-5, which are most of what makes the Beta useful, and it needs the longest human lead time (RK's decision). `doctor` (PR-3) proceeds in parallel because it needs no decision.

## 9. Decisions that need RK

| ID | Decision | By | Recommended |
|---|---|---|---|
| D-1 | Accept the reduced Beta scope (section 2), or the alternative: spend the month on Phase 3 isolation and ship a Beta with a sandboxed run capability but without project reading, briefs or memory | 1 Nov | Reduced scope. Isolation cannot be built, attested and then used in 30 days. |
| D-2 | Accept ADR-0010 | 3 Nov | After review. |
| D-3 | Merge the policy change (PR-5) | 5 Nov | After review. |
| D-4 | Write the first real registry and contract (RK writes; sessions do not) | 8 Nov | Choose a low-risk project first. |
| D-5 | Backup location | 20 Nov | A second local drive. Cloud would be a G-06/G-08 decision. |
| D-6 | `gh` credential-access: decide or knowingly defer | 20 Nov | Decide before the anchor. |
| D-7 | Make the first audit anchor | 26 Nov | |
| D-8 | Final release instruction | 29 Nov (moved: the Gate 8 day RK chooses, section 14) | |

## 10. What this plan does not do

It creates no operational file, changes no policy, ADR, ruleset or governance file, starts no phase, and builds nothing. It does not claim the Beta is v0.1. Dates after Gate 1 are targets, not facts, and are re-planned at each gate.

## 11. Amendment 1 (ACCEPTED): interaction surfaces in the Beta

**Acceptance record.** Accepted by RK, the owner of the project, by chat instruction on 2026-10-31 (the Beta scope change, G-15) and the later instruction to prepare the acceptance pull requests. An independent second-opinion review passed the text after two correction rounds; that review is input, not authority. Recorded by RK's merge of the pull request that adds this change (ADR-0001 D6), effective only then. The text of this section is otherwise unchanged from the proposal. This acceptance changes no code, policy, ruleset or CODEOWNERS, enables no Stage B writes (ADR-0011 D3 item 9 needs RK's separate go-ahead), and decides none of D-12 to D-15. Core criteria B-01 to B-13 and the dates of Gates 1 to 8 are unchanged. **Scope is cut, never acceptance criteria.**

**Principle: strict authority, flexible interaction, controlled exposure.** No interface, voice command or model grants authority; policy decides. The interface itself is not artificially limited.

### 11.1 New Beta-supporting items (droppable in the order given in 11.4)

| ID | Item | Governing record |
|---|---|---|
| BS-5 | **Beta dashboard** (functional minimum): status, health, projects, tasks, notes, results, recent activity, audit and backup status, errors, blocked, deferred and cancelled work. Read-only first (Stage A), then a short whitelist of writes (Stage B: task create, note add, cancel), each an existing CLI command | MCA-002, ADR-0011 |
| BS-6 | **Status ring** driven by real state only | ADR-0011 |
| BS-7 | **Galaxy**, read-only, canvas, real records; future capabilities only as labelled PREVIEW, DEFERRED or BLOCKED nodes | MCA-002, ADR-0011 |
| BS-8 | **Intent layer**, 25 intent families, deterministic, clarify-on-doubt, persona wording that never changes meaning | ADR-0011 |
| BS-9 | **Push-to-talk voice**, local speech in and out, private profile only | MCA-002, ADR-0012 |
| BS-10 | **Local-model advisory demo** (optional): approved list, advisory and untrusted output, separate process | ADR-0013 |

### 11.2 Acceptance for the new items (they do not replace B-01 to B-13)

An item that is cut has no acceptance duty. An item that ships must meet its rows.

| ID | Criterion |
|---|---|
| BU-1 | UI server tests pass: only `127.0.0.1`, random port, token required (and never replaced by Origin), `Host` and `Origin` accepted only as exactly `http://127.0.0.1:<port>` or `http://localhost:<port>`, `Origin` required on every Stage B mutation, wrong or absent Origin or wrong Host rejected, no CORS, strict CSP, no outbound connection, Stage A has no write route. POST bodies have a strict size limit and an exact field whitelist per route; unexpected, duplicate or missing fields are rejected. |
| BU-1b | The child-process helper uses an absolute Python 3.14 interpreter path (not resolved through `PATH`), `-I -m jarvis`, an argument list, never a shell; a static test fails on `shell=True` or a bare interpreter name. |
| BU-2 | The static guard shows `jarvis/` has no subprocess or network import; `ui/` starts only `python -m jarvis`; `voice/` has no network. |
| BU-3 | Every LIVE galaxy node and relationship traces to real source data; PREVIEW, DEFERRED and BLOCKED nodes are labelled and never counted as records or activity; the ring state equals the record state. |
| BU-4 | Cross-surface equivalence: the same request through CLI, UI and voice resolves to the same intent and command. Intent harness results are reported as measured, with no target invented in advance. |
| BU-5 | Voice: push-to-talk only, mic closed during speech, no audio written by default, no outbound connection, no external-communication adapter exists, voice profile record present with hash and provenance status. |
| BU-6 | Local model (if shipped): output stored as untrusted data and never read by planning, authorization or briefs. |
| B-13 (extended) | Release notes also list the limitations of these items and state that the Beta dashboard is the minimum and Phase 7 completes it. |

### 11.3 Schedule (targets; Gates 1 to 8 are unchanged)

| Window | Deliverable | Cut line |
|---|---|---|
| 1-3 Nov | MCA-002, this amendment, ADR-0011, ADR-0012, ADR-0013 drafted; RK decides | RK latency is the risk |
| 3-7 Nov | Spikes with no product code: speech tool licence, network behaviour, Python 3.14 compatibility; canvas frame-rate measurement | |
| 4-10 Nov | Dashboard views and status data (Stage A), then the ring | |
| 8-15 Nov | Intent layer and measurement harness | |
| 12-18 Nov | Galaxy | **14 Nov: UI cut line** |
| 14-19 Nov | Stage B writes; local-model demo if ADR-0013 accepted | |
| 10-19 Nov | Voice in, then voice out | **19 Nov: voice cut line** |
| 19-24 Nov | Cross-surface equivalence, security review of `ui/` and `voice/` | |

The core path (Gates 2 to 8) keeps priority. A missed cut line is reported the same day, with the cut proposed. The date is not extended silently.

### 11.4 Cut order if time runs short

1. Local-model demo (BS-10). 2. Voice output, then voice input (BS-9). 3. Stage B writes. 4. Galaxy (BS-7). 5. Ring (BS-6). The Beta dashboard minimum (BS-5, Stage A) is the last to go. The static, read-only HTML report (BS-3) is the fallback if the UI server ADR is not accepted.

### 11.5 Still excluded from the Beta

Wake word, always-listening, barge-in, phone calling, external communication, cloud speech, LAN access, direct GitHub access (manual human transfer only), unrestricted computer control, autonomous execution, any model holding authority, mobile UI.

### 11.6 Decisions that need RK

| ID | Decision |
|---|---|
| D-9 | Merge MCA-002 (accept) |
| D-10 | Merge this amendment |
| D-11 | Accept ADR-0011 and ADR-0012; ADR-0013 optional |
| D-12 | Whether RESUME may reopen a terminal task. It needs a new state edge (ADR-0002 amendment); without it RESUME re-evaluates and reports only |
| D-13 | Firewall rule to block outbound traffic for the voice runtime (G-05, RK's act) |
| D-14 | Install the speech tool from a pinned release with checked hashes (G-13, RK's act) |
| D-15 | Where the voice asset and model files live under `D:\JARVIS` (ADR-0007) |

## 12. Amendment 2 (ACCEPTED, effective only when RK merges the pull request that adds it): conversation, galaxy and voice quality are Beta-required; LAN stays out

**Status: ACCEPTED (2026-11-12), effective only when RK merges this change (ADR-0001 D6).** It is accepted together with MCA-003 and ADR-0013 Amendment 1 in the same change. RK's later chat decisions of 2026-11-12 are read with it: the single Beta machine is the new laptop; the Beta voice is chosen from the RK-supplied sample under ADR-0012 Amendment 1; installs may be performed by a session on RK's explicit approval under ADR-0001 Amendment 1; sections 11.6 (D-14) and 12.4 are read with those two amendments. Drafted 2026-11-12 by Local Claude from RK's chat of 2026-11-01 and 2026-11-12. Matched triggers: **G-15** (scope). It depends on MCA-003 and ADR-0013 Amendment 1 (both accepted in the same change). Core criteria B-01 to B-13 and the dates of Gates 2 to 8 are unchanged. **Scope is cut, never acceptance criteria.** "RK CHAT" marks a decision given in chat and not yet a record.

### 12.1 RK's decisions (RK CHAT)

| # | Decision |
|---|---|
| 1 | Conversation (text and push-to-talk voice), natural and open-ended, is **mandatory** for the Beta and cannot be cut. A model of 9 billion parameters or more is wanted if the hardware allows (RK is researching candidates) |
| 2 | A minimal working **read-only galaxy** is mandatory |
| 3 | **Voice polish comes first** in voice work; the voice must be natural and nuanced |
| 4 | **LAN access is given up for the Beta.** The two-laptop host-and-console design (option A) becomes a post-Beta item |
| 5 | **Stage B is limited to notes and task creation** from the interface and from conversation, locally. Cancel from the interface is not requested |
| 6 | Voice profiles: the default is an **original British-inspired voice**. A private character-voice profile is RK's own act under ADR-0012 D6 |
| 7 | ADR-0013 Amendment 1 and MCA-003 are approved for drafting (this pull request is the draft) |

### 12.2 Scope changes

| ID | Change |
|---|---|
| BR-12 (new, Beta-required) | **Conversation.** Needs MCA-003 and ADR-0013 Amendment 1. Replaces BS-10 as a demo |
| BR-13 (new, Beta-required) | **Read-only galaxy, minimal**, over real records (ADR-0011 galaxy rules). Replaces BS-7 |
| BR-14 (new, Beta-required) | **Push-to-talk voice in and out** under ADR-0012, with voice output quality reviewed by RK before the breadth of intents grows. Replaces BS-9. Quality is judged by RK by listening; no score is invented |
| BS-5, BS-6, BS-8 | Stay Beta-supporting items but are now needed by BR-12 to BR-14 (dashboard Stage A, status ring, intent layer). Their cut order is in 12.5 |
| LAN | **Removed from the Beta.** ADR-0011 and the section 11.5 exclusion stand; no LAN ADR is needed now. Host-and-console is a post-Beta proposal. The Beta runs on one machine |
| Stage B | Narrowed from three routes to two: **note add** and **task create**, each an existing CLI command, evaluated by policy and audited. It still needs Stage A to pass its security tests and RK's go-ahead (ADR-0011 D3 item 9). RK's chat go-ahead of 2026-11-12 is an input; the record is RK's merge of this section |

### 12.3 Notes and tasks from conversation (needs ADR-0013 Amendment 1)

- The deterministic intent layer decides; the model may only propose a note text. JARVIS asks "Shall I note that down?" and writes only after an explicit confirmation turn. The note is data with provenance `SPOKEN` or `TYPED`.
- A request that needs a capability the Beta lacks (weather, opening a web page, checking a listing): JARVIS states plainly that it has no network or browsing access, and offers to note the request. It never pretends it did it.
- **Tasks:** `task create` records a task whose plan is limited to existing capabilities. Whether a free-text request such as "weather for the next five days" can become a task, and how the evaluator would decide it, is `UNKNOWN` until tested. Default: such requests become notes, not tasks.

### 12.4 Voice profiles (ADR-0012 D5, D6; no change to the ADR)

- The default profile is an original British-inspired voice. It needs a chosen local speech tool and voice asset, installed by RK (G-13), with a profile record (scope, hashes, provenance, licence status).
- The character-voice profile is a separate profile record. **No Claude session fetches, extracts, processes or clones film audio or any recorded voice** (ADR-0012 D6, accepted). RK installs the tool and supplies the sample locally. Provenance and licence status are recorded as RK states them, `UNVERIFIED` unless read at source.
- Anything shown outside RK's own private use uses the default profile, not the character-voice profile. A distinct external profile needs its own ADR and an external adapter; none exists in the Beta.
- Honesty limit for the release notes: the speech tool turns audio into text, and JARVIS answers the words. It does not detect emotion from sound.

### 12.5 Cut order (revised)

Conversation, the galaxy and voice are not cuttable. If the date cannot hold with them, the date moves, and it is reported the same day with a proposal. The date is never extended silently. If something must be reduced before that, in this order:

1. Stage B task create (keep note add).
2. Number of intent families shipped (report the measured result for those that ship; no family is claimed that was not measured).
3. Galaxy richness (keep it minimal, read-only, labelled).
4. Voice breadth (keep push-to-talk, one default profile).
5. Status ring detail.

The Stage A dashboard is the last to go.

### 12.6 Acceptance additions (they do not replace B-01 to B-13)

| ID | Criterion |
|---|---|
| BU-7 | Conversation tests from ADR-0013 Amendment 1 A4 pass: hostile text changes nothing; capture needs a confirmation turn; model absent leaves JARVIS usable; guards pass. Latency and follow-up behaviour are reported as measured baselines |
| BU-8 | Stage B: only note add and task create routes exist; exact field whitelist; Origin required; every write maps to an existing CLI command, is evaluated by policy and audited (BU-1 applies) |
| BU-9 | Voice profile record present with hashes and provenance status; JARVIS refuses an asset whose hash differs; the default profile is the one used unless RK selects the private profile |
| B-13 (extended) | Release notes also state: no persistent conversation memory; no emotion-from-voice; no network or browsing, so requests needing them are only noted; LAN excluded; the Beta runs on one machine |

### 12.7 Schedule (PROPOSED targets, not estimates)

No estimate exists until the benchmark measures the models and speech on the real hardware. Targets, from 2026-11-13:

| Window | Work | Note |
|---|---|---|
| 13 to 15 Nov | RK decisions; benchmark spec; dry run; amendments reviewed | Gates the model and speech choice |
| 13 to 19 Nov | Dashboard Stage A, then the ring | Replaces the 14 Nov UI cut line, which falls too early now that scope grew |
| 15 to 22 Nov | Conversation (text first), then voice with polish first | New voice cut line proposed 22 Nov |
| 16 to 22 Nov | Galaxy, minimal | |
| 20 to 24 Nov | Stage B notes, then task create | After Stage A security tests |
| 22 to 25 Nov | Cross-surface tests; security review of `ui/`, `voice/`, `advisor/` | |
| Gates 2 to 8 | Unchanged: 23 Nov end-to-end, 26 Nov Gate 6, 28 Nov freeze, 29 Nov Beta (Gates 6 to 8 moved by section 14) | If these cannot hold, report and propose |

### 12.8 Decisions that still need RK

| ID | Decision |
|---|---|
| D-16 | Merge MCA-003 and ADR-0013 Amendment 1 (accept) |
| D-17 | Merge this amendment |
| D-18 | Which machine hosts the single-machine Beta (benchmark decides; RK confirms) |
| D-19 | The approved model list and the installs (RK's G-13 act); the speech tool and voice asset |
| D-20 | Whether any conversation text may be logged (default off) |
| D-21 | Persona template review (original lines only) |
| D-13, D-14, D-15 | As in section 11.6 |

### 12.9 What this section does not do

It changes no code, policy, ruleset, CODEOWNERS or governance file, enables no Stage B write, installs nothing, and obtains no audio. It does not claim the Beta is v0.1.

## 13. Amendment 3 (PROPOSED, effective only when RK merges the pull request that adds it): public-data lookups, local launch, a to-do list, project awareness and manner join the Beta

**Status: PROPOSED (2026-11-13).** RK's chat decisions of 2026-11-13 are the source; ADR-0014 holds the design and the limits. Sections 3, 12.3 and the B-13 text above are not rewritten; this section amends them.

### 13.1 RK's decisions (RK CHAT, 2026-11-13)

| # | Decision |
|---|---|
| 1 | Weather (Open-Meteo), tech news (Hacker News) and **all Indian news** are in the Beta, read-only, from a fixed list of sources. Google Keep and Google Tasks are skipped |
| 2 | JARVIS keeps a **to-do list** it can read and update |
| 3 | JARVIS knows RK's **projects**: what they are, their stage, what is being worked on, what has been done. Swaragam gets a minimal registry entry (RK's act); other projects wait until after the Beta |
| 4 | JARVIS speaks with the **manner** of a British butler: dry wit, understatement, light idiom, never at the cost of accuracy. Light, affectionate teasing is allowed (option B) and can be switched off (`--no-teasing`); jokes come from a checked list |
| 5 | ADR-0014 (public-data lookups) is approved by RK in chat; its merge makes it effective |
| 6 | JARVIS can **open approved apps, folders, files and games** from RK's catalog, in the Beta, under ADR-0015: a handful of apps (Settings, Task Manager, VLC and others), folders (Downloads, Music, Videos and the D: folders RK names) and games RK lists |

### 13.2 Scope changes

| ID | Change |
|---|---|
| BR-15 (new, cuttable first) | **Public-data lookups** under ADR-0014: weather, Hacker News, five Indian news feeds. Needs ADR-0014 accepted, a policy entry, a firewall rule and a private Python copy (all RK acts) |
| BR-16 (new) | **To-do list** kept as project notes, changed only through a confirmation turn and the existing audited `note add`. Built (pull request 68); one read-only control-plane option added (`note list --text-prefix`) |
| BR-17 (new) | **Project briefings** by voice and text, from the registry and the project's own records, with no model. Built (pull request 67) |
| BR-18 (new) | **Persona v2** and stock phrases for fixed replies. Persona text still needs RK's review (ADR-0013 open item A6.3). Built (pull request 68) |
| BR-19 (new, cuttable second) | **Governed local launch** under ADR-0015: apps, folders, files and games from RK's catalog, with a confirmation turn for files and games. Needs ADR-0015 accepted, a `LAUNCH_LOCAL` policy entry and a catalog file (RK acts) |
| Time zones | Offline, from the `tzdata` data package (RK's per-item approval, G-13); no network |

### 13.3 Cut order (amends 12.5)

If the date is at risk, **BR-15 is cut first and BR-19 second**, before Stage B task create. The conversation, the galaxy and voice stay not cuttable. A cut or a date change is reported the same day.

### 13.4 Acceptance additions

| ID | Criterion |
|---|---|
| BU-10 | Every limit in ADR-0014 D3 has a test; the process-creating sites (three with ADR-0014, four with ADR-0015) are named by the static test; denied policy or a missing firewall rule gives a plain failure sentence |
| BU-11 | To-do tests pass: add, read, tick off and drop each need a confirmation turn; a hostile item cannot close another; a failed write is reported and changes nothing |
| BU-12 | Every limit in ADR-0015 D2 to D5 has a test (path escape, forbidden extension, forged catalog entry, denied policy means no open, a failed start changes nothing, no file name in the audit record); the static test names the four process-creating sites |
| B-13 (extended again) | Release notes state: no browsing and no arbitrary web address; three named read-only lookups, audited; a to-do list is a list of notes (closed, not edited or deleted) and JARVIS cannot nudge RK because it has no alarms; JARVIS opens only what RK's catalog lists and cannot close, control, install or type commands |

## 14. Amendment 4 (ACCEPTED, effective only when RK merges the pull request that adds it): the Beta moves to the first week of December 2026

**Status: ACCEPTED (2026-11-26), effective only when RK merges this change (ADR-0001 D6).** RK's chat instruction of 2026-11-26: "due to some circumstances and delay, we are moving the beta launch to the first week of next month. Update everything needed accordingly and patch it to main." The reasons are RK's; no further reason is recorded here. Matched trigger: **G-15** (it changes when the Beta ships). This block is a claim by the drafting session; RK's merge confirms or corrects it. Section 12.5 already says that if the date cannot hold, the date moves and it is reported the same day; this is that report. It is not a silent extension.

### 14.1 What changes

| Item | Was | Now |
|---|---|---|
| Beta target (Gate 8) | 29 Nov 2026 | **The first week of December 2026 (1 to 7 Dec).** RK's word names a week, not a day |
| Gate 6, security and release validation | 26 Nov | 3 Dec (PROPOSED) |
| Gate 7, release candidate frozen | 28 Nov | 5 Dec (PROPOSED) |
| Gate 8, tag on RK's instruction | 29 Nov | 6 Dec (PROPOSED) |
| B-10 clean install on the old laptop (at the freeze) | 26 Nov | 3 Dec (PROPOSED) |
| B-11 first audit anchor, D-7 | 24 to 26 Nov | by 3 Dec (PROPOSED) |
| D-8 final release instruction | 29 Nov | the Gate 8 day RK chooses |

The proposed days for Gates 6 to 8 are the old days moved by seven, which keeps their spacing and the weekdays. They are the drafting session's proposal, not RK's word. RK may name any day from 1 to 7 Dec for Gate 8, and any day in that week satisfies the instruction; the gates before it then move with it.

### 14.2 What does not change

- **Scope.** Nothing is added and nothing is removed. The extra week is not a licence to add scope. BR-12, BR-13 and BR-14 stay not cuttable; the cut order in 12.5 and 13.3 stands (BR-15 first, BR-19 second, then Stage B task create). **Scope is cut, never acceptance criteria.**
- **Acceptance.** B-01 to B-13 and BU-1 to BU-12 are unchanged, and every item still needs its own evidence. A criterion not run is NOT VERIFIED.
- **Gates 1 to 5.** Their dates stay as written. This amendment does not assess whether they were met: the evidence notes under `docs/environment/` and the merged pull requests are the record. If a gate was missed, it was not reported as missed by this change.
- **Accepted ADRs and MCAs.** ADR-0014 (cut trigger "29 Nov") and MCA-002 (definition of the Beta, "target 2026-11-29") are not edited. Read their "29 Nov" as the Gate 8 date in force, which is the one in 14.1. The dated evidence notes under `docs/environment/` are history and are not edited.
- **The audit anchor path, the ruleset and the governance files.** Untouched. The ruleset `updated_at` stays `2026-10-11T23:37:01.214+05:30`.

### 14.3 Open points that this amendment does not decide

- **Phone access (ADR-0011 Amendment 4, open pull request 99).** It is not Beta-required by anything in this plan. Whether it joins the Beta is RK's decision (G-15) and is UNKNOWN; the extra week does not decide it.
- **The exact Gate 8 day** (1 to 7 Dec), and whether RK wants any gate before it to move differently from the proposal in 14.1.
- **A rehearsal of the full Beta** (voice, model and dashboard together) and the drills in `docs/beta/BETA_RELEASE_PROCEDURE.md` section D: the run before the tag is still required. No earlier result is claimed here.

### 14.4 Documents changed with this amendment

`CHANGELOG.md`, `START HERE.md`, `docs/beta/BETA_SECURITY_AND_RELEASE_NOTES.md`, `docs/beta/BETA_RELEASE_PROCEDURE.md` and `docs/plans/OLD_LAPTOP_NEXT_STEPS_2026-11-13.md`: forward-looking dates only. The copies of the old-laptop notes in the shared folder are non-authoritative and are not updated by this change; the repository copy wins.

### 14.5 What this section does not do

It changes no code, policy, ruleset, CODEOWNERS or governance file, enables nothing, installs nothing, tags nothing, and makes no anchor. Tagging stays RK's act.

## 15. Amendment 5 (ACCEPTED, effective only when RK merges the pull request that adds it): the Beta moves to 10 January 2027

**Status: ACCEPTED (2026-12-27), effective only when RK merges this change (ADR-0001 D6).** RK's chat instruction of 2026-12-27: "draft the new Beta date change for 10 January". The day was recommended by Local Claude in the same conversation; no reason for the move is recorded here. Matched trigger: **G-15** (it changes when the Beta ships). This block is a claim by the drafting session; RK's merge confirms or corrects it.

**The December date was missed.** No Beta was tagged in the first week of December 2026 (section 14). Section 6 says a missed gate is reported the same day and the date is not extended silently. No amendment or report moving the date was made in that week; this one is written on 2026-12-27, after the window had passed.

### 15.1 What changes

| Item | Section 14 | Now |
|---|---|---|
| Beta target (Gate 8) | 1 to 7 Dec 2026 (6 Dec PROPOSED) | **10 Jan 2027** (RK's word) |
| Gate 6, security and release validation | 3 Dec (PROPOSED) | 7 Jan 2027 (PROPOSED) |
| Gate 7, release candidate frozen | 5 Dec (PROPOSED) | 9 Jan 2027 (PROPOSED) |
| B-10 clean install on the old laptop (at the freeze) | 3 Dec (PROPOSED) | 7 Jan 2027 (PROPOSED) |
| B-11 first audit anchor, D-7 | by 3 Dec (PROPOSED) | by 7 Jan 2027 (PROPOSED) |
| D-8 final release instruction | the Gate 8 day RK chooses | 10 Jan 2027 |

The proposed days are section 14's moved by 35, which keeps their spacing and weekdays. They are the drafting session's proposal, not RK's word.

### 15.2 What does not change

- **Scope.** Nothing is added and nothing is removed. **Scope is cut, never acceptance criteria.**
- **Acceptance.** B-01 to B-13 and BU-1 to BU-12 are unchanged, and every item still needs its own evidence. A criterion not run is NOT VERIFIED.
- **Gates 1 to 5.** Their dates stay as written. This amendment does not assess whether they were met.
- **Accepted ADRs and MCAs.** Not edited. Where ADR-0014 and MCA-002 name the first week of December, read it as the Gate 8 date in force, which is the one in 15.1.
- **The audit anchor path, the ruleset and the governance files.** Untouched by this change.

### 15.3 Open points that this amendment does not decide

- **B-10.** Whether it is run on the old laptop by 7 Jan or set aside is RK's decision. Setting it aside would depart from "scope is cut, never acceptance criteria", so it needs RK's explicit word and its own record. It is not waived here.
- **Phone access (ADR-0011 Amendment 4).** Built and merged since section 14 was written (pull request 99), not tried on a real phone. Nothing in this plan makes it required for the Beta.
- **A rehearsal of the full Beta** (voice, model and dashboard together, with RK's own voice) and the drills in `docs/beta/BETA_RELEASE_PROCEDURE.md` section D: still required before the tag. No earlier result is claimed here.

### 15.4 Documents changed with this amendment

`CHANGELOG.md`, `START HERE.md`, `docs/beta/BETA_SECURITY_AND_RELEASE_NOTES.md`, `docs/beta/BETA_RELEASE_PROCEDURE.md` and `docs/plans/OLD_LAPTOP_NEXT_STEPS_2026-11-13.md`: forward-looking dates only.

### 15.5 What this section does not do

It changes no code, policy, ruleset, CODEOWNERS or governance file, enables nothing, installs nothing, tags nothing, and makes no anchor. Tagging stays RK's act.
