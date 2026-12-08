# Blueprint Revision & Cascade Sync Protocol

> **Layer:** Portable Core Layer (Harness-Agnostic)  
> **Target Document:** `core/revision_protocol.md`  
> **Status:** Authoritative Post-Plan Editing & Consistency Protocol  

---

## 1. Purpose

Once a Blueprint is generated under `<repo_root>/.devkit/plans/<feature-slug>/`, developers frequently need to refine decisions, adjust requirements, update risks, or tweak tasks after reviewing the `.md` files.

Because Blueprint artifacts are strictly cross-linked (`FR-xxx` → `TASK-xxx`, `AC-xxx` → `TC-xxx`, file paths across `impact-risk.md` / `implementation-plan.md` / `task-breakdown.md`), editing one Markdown file in isolation breaks traceability and Quality Gates.

This protocol defines how the agent applies requested revisions—or syncs manual human edits—**consistently across every Blueprint file** without re-scanning the repository from scratch.

---

## 2. Entry Modes

### Mode A: Prompted Revision (`Revise plan <slug>: <change>`)
Triggered when the user asks the planner to change part of an existing plan (e.g. changing an ADR, adding/removing a requirement, modifying a risk mitigation, or splitting a task).

### Mode B: Manual Edit Sync (`Sync plan <slug> after manual edits`)
Triggered when the developer edits one or more files in `.devkit/plans/<feature-slug>/` directly (for example, editing `feature-spec.md`, `decisions.md`, or `impact-risk.md`) and asks the agent to propagate those edits cleanly across the rest of the Blueprint.

---

## 3. Core Invariants During Revision

1. **Zero Codebase Mutation:** All writes remain strictly sandboxed to `<repo_root>/.devkit/plans/<feature-slug>/`. Never modify application source code or existing tests.
2. **Ground Truth Verification:** Any newly introduced or modified existing file path must still be verified directly on disk (using `READ_FILE` / `LIST_DIR`).
3. **Preserve Unchanged Sections:** Do not rewrite unaffected requirements, tasks, or test cases unnecessarily; make surgical, traceable updates.
4. **Clarify Before Guessing:** If a revision introduces a Tier 3 design choice or Tier 4 ambiguity, ask the developer with a Recommended Default before cascading changes.

---

## 4. Deterministic Top-Down Cascade Order

Always read the entire `.devkit/plans/<feature-slug>/` directory first, identify what changed (or what the user asked to change), and propagate updates strictly from upstream to downstream:

```text
1. decisions.md & feature-spec.md   (ADRs, Assumptions, US-xxx, FR-xxx, AC-xxx)
          │
          ▼
2. impact-risk.md                   (Modified/New files, Compatibility, RISK-xxx)
          │
          ▼
3. implementation-plan.md           (Strategy, Reuse, Summaries linking to impact-risk.md)
          │
          ▼
4. task-breakdown.md                (TASK-xxx cards, FR mappings, Target Files, Mermaid DAG)
          │
          ▼
5. validation-plan.md               (TC-xxx test cases mapped 1:1 to updated AC-xxx)
          │
          ▼
6. Stage 8 Quality Gate Re-Check    (QG-H1..H5, QG-S1..S3) -> update run-summary.md & plan-run.log
```

### Cascade Checklist by Change Type
- **If an ADR or Assumption changed (`decisions.md`):**
  - Update architectural strategy in `implementation-plan.md`.
  - Update affected file targets and risks in `impact-risk.md`.
  - Update impacted `TASK-xxx` cards in `task-breakdown.md` and `TC-xxx` steps/mocks in `validation-plan.md`.
- **If a Requirement or AC changed (`feature-spec.md`):**
  - Ensure every `FR-xxx` is mapped to at least one `TASK-xxx` in `task-breakdown.md` (remove orphaned task links, add tasks for new `FR-xxx`).
  - Ensure every `AC-xxx` is linked to at least one `TC-xxx` in `validation-plan.md`.
  - Update `impact-risk.md` if new files, schema changes, or security risks are introduced.
- **If Impact & Risks changed (`impact-risk.md`):**
  - Sync modified/`[NEW FILE]` paths and any newly impacted downstream consumers or backfill steps into `implementation-plan.md` and `task-breakdown.md`.
  - Ensure risk mitigations and downstream semantic regression checks are reflected in `TASK-xxx` instructions/notes and `TC-xxx` validation tests.
- **If Tasks changed (`task-breakdown.md`):**
  - Re-verify `Depends on:` edges and regenerate the Mermaid DAG so it remains strictly acyclic (`QG-H2`).
  - Re-check `FR-xxx` coverage (`QG-H3`) and file path grounding (`QG-H1`).

---

## 5. Mandatory Post-Revision Quality Gate

A revision is **never complete** until the agent executes Stage 8 (`core/stages/stage8_quality_gate.md`) against the updated `.devkit/plans/<feature-slug>/` files:
1. Verify `QG-H1` (100% Path Grounding), `QG-H2` (Acyclic Task DAG), `QG-H3` (`FR-xxx` traceability), `QG-H4` (`AC-xxx` traceability), and `QG-H5` (Zero source mutation).
2. Verify Soft Gates (`QG-S1` to `QG-S3`).
3. Update front-matter `status` (`approved` / `draft` / `incomplete`), refresh `run-summary.md`, and append a revision entry to `plan-run.log`.
4. Deliver a concise summary listing which Blueprint files were updated and confirming Quality Gate results.
