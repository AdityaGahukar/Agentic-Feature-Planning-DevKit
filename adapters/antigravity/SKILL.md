---
name: feature-planner
description: Autonomous, repository-aware feature planning devkit. Analyzes feature requirements and repository context to generate complete, actionable implementation blueprints (the Blueprint) without modifying application source code.
version: 0.2.0
tools:
  - read_file
  - write_file
  - run_command
  - invoke_subagent
---

# Feature Planner Skill (Antigravity Adapter)

This skill packages the portable **Agentic Feature Planning DevKit** for autonomous execution within the Google Antigravity environment.

## When to Activate
Activate this skill whenever the developer requests feature planning, architecture planning, or implementation blueprints for a new or existing feature in a repository.

---

## 1. Input Parameter Mapping

When triggered by developer chat or command, extract the following canonical parameters:
- `feature_statement`: The verbatim feature request or problem statement.
- `repo_root`: The active workspace directory (or explicit path if specified by developer).
- `stack_hint`: Optional technology stack hint provided by the developer (or `null`).
- `scope`: Optional targeted directory or subsystem constraint for large repos / monorepos (or `null`).
- `depth`: Planning depth (`auto` default, or `shallow` / `deep` if specified).
- `feature_id_override`: Custom slug override if specified (or `null`).
- `base_map`: `--use-cached-recon` (reuse `.devkit/base-repo-map.md`) or `--init-base-map` (generate persistent baseline).
- `clarify_mode`: `interactive` (default) or `--clarify minimal`.
- `review_gates`: Optional `--review-gates` (pauses after Stage 5 `impact-risk.md`).

---

## 2. Execution Instructions

The executing agent must strictly follow the portable core orchestrator:

1. **Load Master Orchestrator:** Read and follow [`core/orchestrator.md`](../../core/orchestrator.md).
2. **Execute Stages 1 through 8 Sequentially:**
   - Advance through stage boundaries autonomously unless a clarification or review gate is triggered.
   - Strictly sandbox all file write operations to `<repo_root>/.devkit/`.
   - **Never create, modify, or delete application source code or existing tests during planning.**
   - **Large Repo Subagent Delegation (Stage 2):** For large repositories (> 50 files or monorepos), the executing agent should delegate Stage 2 reconnaissance to the built-in `research` subagent (or define a `codebase-recon` subagent with `define_subagent`). This offloads deep file and framework scanning and writes `.devkit/run-state/repo-map.md`, keeping the master agent's context clean.
   - **Framework Deep-Scan & Base Map:** If `--init-base-map` is requested, run full framework pattern scanning (Passes 1–5) and persist to `<repo_root>/.devkit/base-repo-map.md`. If `--use-cached-recon` is requested, reuse `.devkit/base-repo-map.md`.
   - **Persistent Impact & Risk (`impact-risk.md`):** Stage 5 persists `<repo_root>/.devkit/plans/<feature-slug>/impact-risk.md` before Stage 6 decomposes tasks.
3. **Interactive Clarification Relay (Stages 1, 3, 4, 5):**
   - Per [`core/rubrics/evidence_rubric.md`](../../core/rubrics/evidence_rubric.md), whenever Tier 4 Critical Ambiguities, Tier 3 Design Choices, or Medium/High-risk assumptions arise at a stage boundary (Stages 1, 3, 4, or 5), batch **all** unresolved questions (no 5-question cap) with Recommended Defaults, present them in chat, and wait for user response.
   - Upon receiving user answers (or `"use defaults"`), record them in the stage checkpoint / `decisions.md` and resume automatically.
4. **Post-Plan Revisions & Manual Edit Sync:**
   - If the developer requests `Revise plan <slug>: <change>` or `Sync plan <slug> after manual edits`, follow [`core/revision_protocol.md`](../../core/revision_protocol.md) to cascade updates across all Blueprint `.md` files and re-run Stage 8 Quality Gates.
5. **Completion Delivery:**
   - Follow instructions in [`adapters/antigravity/handler.md`](./handler.md) to format the final execution summary with clickable links.
