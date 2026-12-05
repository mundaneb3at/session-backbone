# Active AI-Walker & Receipt-Checked Workflow Playbooks

Sanitized **Setup Lite** operational playbooks for running multi-step AI coding and browser/CLI workflows without silent drift or private-data leakage. Zero local paths or private infrastructure details appear here.

## 1. DOM-First & Tool-Output Checks (Active AI-Walker)

- **Verify before claiming:** Inspect actual DOM state, file diffs, or exit codes before reporting a step complete. Never infer success from a prior turn's plan.
- **Deterministic probes over screenshots:** Prefer structured text, DOM attributes, or unit assertions as the primary gate; use visual captures only as secondary confirmation.
- **Bounded retries:** Cap automated retries (e.g., two failed attempts), then halt with a concise failure receipt for human review.

## 2. Context Hygiene

- **One job per card:** Hand off multi-session work via a bounded job card (`templates/card.md` in `ai-starter-kit`) listing exact inputs, allowed paths, and done criteria.
- **Separate human and AI layers:** Keep top-level READMEs short and scannable (`<= 45` lines); place dense tables, schemas, and full logs in `docs/` so neither humans nor agents burn context on boilerplate.
- **Privacy boundary:** Never copy credentials, personal emails, hardcoded user directories, or private-tier notes into public repositories or handoff artifacts.

## 3. Receipt-Checked Routing & Audit Gates

- **Package handoff gate (`ai-courier`):** Every incoming update package is checked against an explicit manifest and SHA-256 digests in isolation before acceptance.
- **Delivery idempotency (`coach-cue-engine`):** Scheduled actions claim a stable ID before firing and emit a delivery receipt so retries skip cleanly.
- **Session audit ledger (`session-backbone`):** Completed sessions convert into verified, searchable ledger entries so open items and prior decisions remain traceable across tools.

## Cross-Links

- Workspace setup & 21 skills: [`mundaneb3at/ai-starter-kit`](https://github.com/mundaneb3at/ai-starter-kit)
- Isolated package gate: [`mundaneb3at/ai-courier`](https://github.com/mundaneb3at/ai-courier)
- Auditable session ledger: [`mundaneb3at/session-backbone`](https://github.com/mundaneb3at/session-backbone)
- Learning Harness companion: [`mundaneb3at/sim-maker-kit`](https://github.com/mundaneb3at/sim-maker-kit)
