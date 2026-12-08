# Blind-test verdict v2 — QNX Lifeline Lab

Date: 2026-12-08

Method: Blind scoring of candidates A and B, labels only. Each candidate was judged solely on the content of its candidate file, against the four official QNX Global Hackathon criteria (equal weight, 25 points each), scored 1–10 per criterion. No other files were read, and no attempt was made to determine which candidate is newer or which one anyone prefers.

## Scores

| Criterion | A | B |
|---|---:|---:|
| 1. Technological Implementation | 8 | 7 |
| 2. Design | 8 | 7 |
| 3. Potential Impact | 8 | 6 |
| 4. Innovation & AI Creativity | 6 | 5 |
| **Average** | **7.50** | **6.25** |

## Reasons

### Candidate A
- Technological Implementation (8): Real native QNX 8.0 binaries, resource manager and message passing in QEMU, with measured fault-injection results and an added deterministic evidence-generation tool that regenerates the pack byte-identically from the raw log alone.
- Design (8): Coherent, complete product for its audience — live dashboard, 15-minute codelab, run tables including a failing session, plus a filed one-page evidence summary a safety reviewer can actually use.
- Potential Impact (8): Credible, specific use case — a safety reviewer verifying that one dead process cannot kill the system — strengthened by verifiable per-kill artefacts with SHA-256 log hashes and an honestly stated scope (evidence for a safety case, not certification).
- Innovation & AI Creativity (6): The verifiable-evidence-pack idea is a genuinely useful twist on the isolation demo, but the project itself states it has no AI/ML element and the core demo is a straightforward fault-injection visualisation.

### Candidate B
- Technological Implementation (7): Same real QNX 8.0 engineering as A — native server/client, resource manager, message passing, verified 5-run sessions — but without the additional evidence tooling.
- Design (7): Complete and understandable product with dashboard, codelab and raw logs, but it stops at showing the demo rather than producing a filed artefact for its stated reviewer audience.
- Potential Impact (6): Same credible audience as A, but the impact is limited to demonstration and learning; without the evidence file it does not give a safety reviewer anything they can file or independently verify.
- Innovation & AI Creativity (5): The microkernel-isolation visualisation is clear and well executed, but it is an expected demonstration of QNX's core property rather than a non-obvious idea, and it has no AI element.

## WINNER: A

Candidate A wins with an average of 7.50 against candidate B's 6.25. The deciding difference is the Safety-Case Evidence File, which improves A on implementation, design, and especially impact, while the shared core project is otherwise identical.

## Unblinding (added after judging, by the entry author — the judge never saw this)

- Candidate A = **v2 correction** (entry + Safety-Case Evidence File).
- Candidate B = **v1 as submitted** to Devpost on 8 Dec 2026 11:40 WIB.
- The A/B assignment was fixed before judging by a SHA-256 hash coin
  flip (`sha256("blind-test-v2-qnx-20261208")` → A is v2); the judge
  was given only the two candidate files and the four official
  criteria, with no mapping and no instruction about which version
  either one is.
- Result for Force_Last: the new entry (v2) wins the blind test, so
  it may replace the submitted v1 entry.
