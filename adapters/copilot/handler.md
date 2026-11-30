# GitHub Copilot Adapter Specification & Runtime Handler

> **Harness:** GitHub Copilot (VS Code Chat, Copilot CLI, GitHub.com Agent Mode)  
> **Adapter Version:** 1.0.0  
> **Status:** Production-Ready Adapter Specification  
> **Spec Reference:** Generic Adapter Contract v1.0, LLD Section 9  

---

## 1. Overview & Architecture

The **GitHub Copilot Adapter** allows repositories to run the Agentic Feature Planning DevKit autonomously within GitHub Copilot. 

It leverages Copilot's **Custom Agents & Subagents** architecture (`.github/agents/*.agent.md`):
- `@feature-planner`: The primary orchestrating custom agent driving Stages 1 to 8.
- `codebase-recon`: An internal specialist subagent (`user-invocable: false`) that handles deep codebase discovery in an isolated context window for large repositories.

---

## 2. Parameter Extraction & Parsing

When the user triggers planning in Copilot Chat:
```text
@feature-planner Plan feature: Add rate limiting to auth endpoints --scope services/auth --depth deep
```

The adapter extracts the canonical parameters:
- `feature_statement`: The verbatim feature request.
- `scope`: Optional targeted directory or subsystem within large repos/monorepos (e.g. `services/auth` or `packages/framework`).
- `depth`: `"auto"` (default), `"shallow"`, or `"deep"`.
- `stack_hint`: Optional advisory stack hints (e.g. `using Redis and FastAPI`).
- `feature_id_override`: Custom slug if provided (e.g. `--slug auth-ratelimit`).
- `base_map`:
  - `--init-base-map`: Build persistent framework map (supports `--scope <path>` to target the framework folder).
  - `--use-cached-recon`: Reuses `.devkit/base-repo-map.md` and performs a delta-scan on the feature scope.
  - `--update-base-map`: Refreshes `.devkit/base-repo-map.md` when the core framework changes.

---

## 3. Sandboxing & Safety Verification

GitHub Copilot is granted `read`, `search`, and `edit` tools. The adapter enforces:
1. **Application Immutability:** Any edit targeting files outside `<repo-root>/.devkit/` is strictly forbidden.
2. **Path Grounding:** Any file path mentioned in architectural plans must be verified against actual files discovered during reconnaissance.

---

## 4. Human Clarification Relay in Copilot Chat

When Stage 1 detects a **Tier 4 Critical Ambiguity**:
1. The planner pauses before advancing to Stage 2.
2. Copilot formats the questions directly in the chat window:
   ```markdown
   ⚠️ **Planning Clarification Needed**
   Before proceeding with the architecture and task breakdown, please clarify:
   
   1. [Question 1] (Default: safe recommendation)
   2. [Question 2] (Default: safe recommendation)
   ```
3. Once the developer responds in chat, `@feature-planner` writes the answers to `.devkit/run-state/intake.md` and resumes Stage 2.

---

## 5. Artifact Delivery Format

Upon completion of Stage 8 (Quality Gate), Copilot outputs the final summary with standard Markdown file links:

```markdown
# 🎯 Feature Planning Complete: `<feature-slug>`

All planning stages passed the 10-point Quality Gate. 
Your implementation Blueprint has been generated without altering any application code:

- 📄 [Feature Specification](file://<repo-root>/.devkit/plans/<slug>/feature-spec.md)
- 🏗️ [Implementation Plan](file://<repo-root>/.devkit/plans/<slug>/implementation-plan.md)
- 📋 [Task Breakdown & DAG](file://<repo-root>/.devkit/plans/<slug>/task-breakdown.md)
- 🧪 [Validation Test Matrix](file://<repo-root>/.devkit/plans/<slug>/validation-plan.md)
- ⚖️ [Architecture Decisions](file://<repo-root>/.devkit/plans/<slug>/decisions.md)
- 📊 [Run Summary & Audit](file://<repo-root>/.devkit/plans/<slug>/run-summary.md)

### Next Steps:
To start coding Phase 1, tell Copilot:
> *"Implement Phase 1, TASK-001 from .devkit/plans/<slug>/task-breakdown.md"*
```
