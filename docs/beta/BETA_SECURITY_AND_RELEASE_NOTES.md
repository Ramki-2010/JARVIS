# JARVIS Beta: security notes and release notes

**Status:** release documentation, drafted 2026-10-30 for the Beta (target moved on 2026-11-26 from 2026-11-29 to the first week of December 2026, plan Amendment 4). Non-authoritative: the accepted ADRs and the Master Context govern. It records facts and open items so they can be decided at Gate 6 (proposed 3 Dec).
**Labels:** `IMPLEMENTED`, `TESTED`, `OBSERVED` (on the real install, dated), `PLANNED`, `RK DECISION`.

## 1. Scope

The Beta is JARVIS as a governed, human-in-the-loop project assistant (Beta plan, accepted by RK 2026-10-30). It implements Master Context Phase 2 (manual worker bridge) with the memory slice it needs. **It does not meet the Master Context section 31 first acceptance test** (it does no research, sandboxing or experiments) and is not "v0.1 complete".

## 2. What the Beta enforces

| Boundary | How | Evidence |
|---|---|---|
| Only nine capabilities can be allowed: `CREATE_TASK`, `CREATE_REPORT`, `READ_REGISTRY`, `READ_CONTROL_PLANE_CONFIG`, `READ_PROJECT`, `READ_FILE`, `GENERATE_WORKER_BRIEF`, `RECORD_RESULT`, `RECORD_NOTE` | policy version 2; a test derives the implemented set from the code and requires it to equal the policy's allowable set | `TESTED` |
| No network, subprocess, model, worker execution, scheduler, isolation-gated work or L4/L5 action | every other row keeps its version 1 verdict; unknown capabilities are denied; static guard (X-13a) and runtime guard in every child test (X-13b) | `TESTED` |
| A missing or invalid policy denies everything | evaluator, and the read step re-checks the policy when it runs | `TESTED` |
| Reads stay inside the contract | strict canonicalization, scope roots, always-deny classes (governance zone, data root, JARVIS tree, user-secret locations), re-evaluation at run time, 64 KiB cap, regular text files only, secret-looking names refused, path re-resolved before and after the read | `TESTED` (B-04) |
| A relayed result is inert | stored verbatim, labelled untrusted, hash only in the chain, never imported by planner, evaluator, authorizer or brief builder, never changes a task, display escaped | `TESTED` (B-05) including a hostile result |
| Briefs grant no authority and are deterministic | built only from the task record, the contract and the bytes read in the same run; every excerpt line is prefixed so file text cannot forge structure | `TESTED` |
| Notes, briefs and results are tamper-evident | SHA-256 in the audit record, rechecked by `show` and `doctor`; unrecorded files reported | `TESTED` |
| Crash behaviour of `task run` | a kill on either side of the completing commit leaves a defined state; the report file is repaired from the committed state | `TESTED` (B-07) |
| Governance is untouched by any command | no JARVIS command writes to the governance zone, a project, or a ruleset | `TESTED` (end-to-end test compares the files) |

## 3. Known limitations (stated, not hidden)

- **Audit integrity is tamper-evident, not tamper-proof** (ADR-0005 D10). The actor field is the OS user and does not establish a human. Anchor independence is procedural (ADR-0009) and the `gh` credential-access decision is open. The first anchor does not exist yet. `RK DECISION`.
- **Worker reads are not captured.** `files_read` records only what JARVIS itself mediated (ADR-0005 D9).
- **Nothing is verified.** There is no independent verifier; `VERIFIED` is unreachable.
- **RUNNING tasks are not re-evaluated** by the state machine. The read step re-checks authority itself and, if it is gone, reads nothing and leaves the task RUNNING (it can be cancelled).
- **Symlink path case** is untested on this machine (needs Developer Mode or elevation). Junctions, 8.3 names, dot-dot, case and non-ASCII roots are tested. Environment limitation.
- **Secret-looking file names** is a heuristic list, not a secret scanner. A secret inside an ordinary-named file in scope can be read and quoted into a brief.
- **Notes are plain text** in the data root. Do not type credentials into them. Refusing secret-looking note text is undecided.
- **A local actor who can replace files inside the project during a read** is a residual race; the double re-resolve and identity check narrow it.
- **A crash between writing a note, brief or result file and committing its record** leaves an unrecorded file that `doctor` reports, and a gap in brief numbering. Harmless, visible.
- **The read-only skill and wrapper are guidance and a convenience guard, not a lock.** A Claude Code session that may run shell commands can still run the normal launcher; only a Claude Code permission rule (RK's, G-07) prevents it. The audit log cannot tell a Claude session from RK (ADR-0005 D8), which is why the skill is read-only and omits `result show`. `RK DECISION` (G-14, G-06).
- **Single user, single machine.** No multi-user model. The Beta machine is the new laptop (RK decision, 2026-11-13).
- **The audit anchor's independence is procedural, not enforced.** Sessions use RK's GitHub and Git credentials, and RK decided on 2026-11-13 **not** to sign out of them for B-11 (ADR-0009, ADR-0001 sections 5 and 10 hold the open question). `RK DECISION`.
- **Local conversation is slower than a cloud assistant, and its speed depends on the mode.** With the voice on, the 9B model runs on the CPU (about 11 tok/s, a reply in about 7 s) so the cloned voice can use the GPU (it needs about 7 of 8 GiB). With the voice off (a text session) the server places the model on the GPU as far as memory allows: measured 37 tok/s with 87% of the model on the GPU (a reply in about 2 s), 45 to 58 tok/s when it fits entirely (`docs/environment/beta-build-and-runtime-evidence-2026-11-16.md`). Sharing the GPU between model and voice was measured and makes both slower (evidence note 2026-11-13, section 6).
- **Windows Smart App Control is OFF on the Beta laptop.** It blocked the voice libraries (torch, transformers, ctranslate2, voxcpm) with error 4551; no torch build tested avoided the block (`MEASURED`, 2026-11-28; evidence in `docs/environment/voice-smart-app-control-block-2026-11-28.md` once that note is merged). RK turned it off themselves, and with it off the voice loads and speaks (`MEASURED`). **JARVIS therefore does not rely on Smart App Control as a protection during the Beta**, and the browser, the model server and every other program on the laptop lose that protection too. Whether it can be turned back on afterwards is `UNKNOWN` (reports are mixed); doing so is RK's act, through the Windows Security toggle only.
- **Voice and model software still use pinned library builds.** They were chosen under the Smart App Control block. Upgrading a pinned package needs a re-test.
- **Speech recognition runs on the GPU (torch) first, with faster-whisper on the CPU as the fallback** (`MEASURED` 2026-12-20: about 0.1-0.9 s per 5 s clip against 1.0 s when the machine is quiet and 5.7-7.5 s when other heavy programs are running). A silent microphone press reports "only background noise" instead of inventing words (checked on the real microphone, PR #104); a very quiet voice or a very noisy room may be misjudged (`UNVERIFIED` beyond RK's laptop microphone in a quiet room).
- **A long spoken reply can take about 13 s to start** (`MEASURED` 2026-12-20, a four-sentence reply, model on the CPU at about 10 tok/s). Short answers start in about 1-2 s.
- **The outbound firewall rules cover three programs by path** (a private Python copy, the voice launcher, `ollama.exe`), applied by RK on 2026-11-13. They are not a general network sandbox. Reversible by RK as administrator.
- **The cloned voice's sample provenance is UNVERIFIED** (RK described it in two ways; ADR-0012 Amendment 1).
- **Weather and news stop on a network that answers with private addresses** (home router quirks, hotel or captive-portal Wi-Fi), by design: the fetcher refuses any non-public address (ADR-0014 Amendment 4). Behind a proxy or an address-rewriting VPN it is `UNVERIFIED`.
- **The time-zone data package is a test and runtime dependency.** `tzdata` (pinned 2026.6) is not part of Python on Windows. A clean machine without it fails 21 tests in `tests/test_clock.py` and cannot answer the time in other zones (seen on the old laptop, 2026-11-26). Installing it is RK's per-item approval (G-13); the B-10 and B-02 clean-machine runs must say whether it was installed.
- **Unit tests run on every pull request as an advisory check**, not a required one; the ruleset is unchanged (#94).
- **Notes about sir (ADR-0016) are proposed and not built.**
- **Planner is minimal**: fixed action per capability, reads before writes.

## 4. Implementation deviations for Gate 6 decision

**RK DECISION, 2026-11-13: proceed with these deviations as documented limitations.** No ADR text is amended and no code is changed because of them. The four items below stay recorded as facts.

These are recorded as facts. The accepted ADR and the implementation are unchanged; RK decides at Gate 6 whether to amend the ADR text or the code.

1. **ADR-0010 D7 event names.** D7 lists the new audit event names `FILE_READ`, `BRIEF_GENERATED`, `RESULT_RECORDED`, `NOTE_RECORDED`. The implementation uses `RESULT_RECORDED` and `NOTE_RECORDED` as separate events. It records file reads (`files_read`, provenance MEDIATED) and the brief (`detail.brief`: path, size, SHA-256) **inside the atomic task-completion transition** (`TASK_TRANSITION`), not as separate `FILE_READ` and `BRIEF_GENERATED` events. The wording is "new event names", which permits but does not require them. Effect: the read, the brief and the task state commit together, with the same hashes and provenance; nothing is lost. Security impact: none identified. Options at Gate 6: (a) amend ADR-0010 D7 to match; (b) add separate events later.
2. **Relative paths in records (added 2026-10-30, release-engineering PR).** Records for notes, briefs and results also carry `rel`, the path under the data root, so a restore to another location verifies. ADR-0010 says the record carries "the path, size and SHA-256"; `rel` is an addition, and the absolute `path` is still recorded. Found by the restore test before any such record existed on the real install.
3. **Excerpts.** ADR-0010 D4 says excerpts are included "only if the task asked for them". The implementation includes the content (within the cap) of every file the task requested with `READ_FILE`; a task that wants only names uses `READ_PROJECT`.
4. **Reads are task steps; no one-shot read command exists.** ADR-0010 D3 allowed a one-shot command that creates an ordinary task; none was built.

## 5. Acceptance status (Beta plan B-01 to B-13)

| ID | Status 2026-10-30 |
|---|---|
| B-01 X-01 to X-16 | automated suite passes (X-16 symlink case is the environment limitation) |
| B-02 fresh-clone full suite | dry run done 2026-11-13 (new laptop); final run `PLANNED` (Gate 7) |
| B-03 every command runs guarded | `TESTED` |
| B-04 read denial cases | `TESTED` |
| B-05 hostile result inert | `TESTED` |
| B-06 end-to-end workflow | `TESTED` in a temporary install; `OBSERVED` PASSED on the real install with RK's registry and contract, 2026-11-13 (audit verify OK at seq 29) |
| B-07 kill at each commit boundary | `TESTED` |
| B-08 doctor healthy / seeded faults | `OBSERVED` healthy on the real install 2026-10-30 (one warning: no registry); seeded faults `TESTED` |
| B-09 backup then restore | `TESTED`; first real backup taken 2026-11-13 (`E:\JARVIS-BACKUPS6-11-13`); restore drill on the real install `PLANNED` |
| B-10 clean install runs doctor | `PLANNED`; runbook written; to be run on the old laptop at release-candidate freeze (proposed 3 Dec; was 26 Nov), see `docs/plans/OLD_LAPTOP_NEXT_STEPS_2026-11-13.md` |
| B-11 first audit anchor | `RK DECISION`, scheduled by 3 Dec (was 26 Nov) |
| B-12 ruleset unchanged; no ADR amended to ease implementation | ruleset: `OBSERVED` unchanged (`updated_at` 2026-10-11T23:37:01.214+05:30, checked 2026-11-13). ADR text: see the note below the table. |
| B-13 release notes list every limitation | this document, to be finalised at Gate 7 |

**B-12, ADR wording (checked 2026-11-13 against `phase-0-freeze`).** Accepted records changed since the freeze: ADR-0001 (Amendment 1, installs), ADR-0006 (one line, the 2026-10-21 Python option), ADR-0011, ADR-0012 and ADR-0013 (new, each with an Amendment 1), MCA-002, MCA-003 and Master Context 0.1-r3. No existing ADR text was deleted or weakened except through those RK-merged amendments. Two amendments were RK's process decisions made to reduce hand-offs: ADR-0001 Amendment 1 (a session may install on RK's per-item chat approval) and ADR-0012 Amendment 1 (a session may use an RK-supplied local sample). They can be read as easing implementation, so they are stated openly here as **deliberate RK decisions** (RK's words: "what I say goes above everything"; the install amendment was requested by RK in chat). Whether B-12 is met under that reading is for RK to confirm at Gate 7. JARVIS commands never modified governance (hash-compared before and after B-06).

## 6. Real-install activation (2026-10-30)

Policy version 2 became the repository's default policy when PR #37 merged. On the real install `doctor` loaded policy version 2, `audit verify` was OK at tail seq 0, and `jarvis.db`, `HEAD`, `jarvis.toml` and `revocations.toml` were byte-identical before and after. The version 2 hash is recorded in the store at the first evaluation. No registry or contract exists yet (RK writes them).

## 7. Beta build additions (2026-11-13)

Merged: the read-only dashboard and status ring (PR #61, ADR-0011 Stage A) and the unencodable-character fix (PR #60). Installed on RK's approval: the local voice (cloned voice, Kokoro fallback, speech-to-text) and the local model runtime with `qwen3.5:9b`. Outbound firewall rules for the voice and model programs applied by RK. Evidence, measurements and decisions: `docs/environment/new-laptop-beta-evidence-2026-11-13.md`. Not yet built at that date: Stage B, the read-only galaxy, the intent layer and the conversation loop (all since built; see section 8).

## 8. Beta build additions (2026-11-14 to 2026-11-16)

Merged: pull requests #62 to #85 (the list, measurements and UNVERIFIED items are in `docs/environment/beta-build-and-runtime-evidence-2026-11-16.md`). What changed for the security and release picture:

- **The dashboard is no longer read-only when the advisor serves it** (`advisor --dashboard`). Two POST routes exist: `/api/say` (one line of text into the same conversation as the terminal, one exchange at a time) and `/api/mic` (start or stop the voice worker's listen; audio never passes through the browser). Both carry every ADR-0011 D3 rule: exact Host, Origin required, the per-launch token, a strict body, size and rate limits. `python -m ui` on its own stays read-only. (ADR-0011 Amendments 2 and 3, `IMPLEMENTED`, `TESTED`.)
- **New exposure, stated plainly.** Anything on this machine holding a valid token and a correct Origin can cause what a typed line can cause (a note proposal that still needs the confirmation turn, opening a catalog item, a lookup) and can open the microphone for up to 30 seconds. The audio stays in the voice worker's memory and is discarded after local transcription. Nothing is reachable from the network: LAN and remote access remain excluded. Since then, phone access over a private network was built (ADR-0011 A4.6 to A4.8, PR #99); it is off unless `JARVIS_REMOTE=1` is set and has not been tried on a real phone.
- **Rate bounds (ADR-0011 D3.7).** The tight bound, 40 requests per 5 seconds, is unchanged for every route that starts a command and for every POST. The page's cheap state reads (in memory, no process) have a separate bound of 400 per 5 seconds, because one tab measured 31 of 40 and lost replies at the limit.
- **Lookups** (weather, Hacker News, Indian headlines) are recognised in natural speech clause by clause, several in one sentence. Each is still authorised by policy, fetched by the fetcher and recorded in the audit chain; the arguments can only be a fixed place key or a fixed news-source key.
- **A deterministic output guard** (`advisor/guard.py`) removes disclaimer and "your kind" phrasing from a reply before it is shown or spoken. The persona text review (ADR-0013 A6.3) is still open.
- **The memory-freeing launcher** (`scripts/start-jarvis.cmd` and `scripts/free_memory.py`) is RK's own tool, not a JARVIS capability: no JARVIS package contains the means to close a program (a test checks), it reads only RK's list in the governance folder, a fixed set is never touched (Windows' own processes, Python and the shells, Ollama, Claude, the antivirus), it closes politely first and by force after a short wait on RK's instruction, and it is not recorded in the audit chain (it keeps its own log). Closing a program can lose unsaved work. Run for real on 2026-12-20: it force-closed the three listed programs that were running (Settings, WhatsApp, Phone Link); the others on the list were not running, so how they close is unverified.
- **Model placement is automatic** (voice on: CPU; voice off: the server decides and uses the GPU); the advisor prints where the model really is, taken from the server.
- **Not verified:** RK's own speech through the microphone on the final voice code (on 2026-12-20 it was pressed through the dashboard with speech played from the speakers), any phone browser, the closer on most of RK's programs.
