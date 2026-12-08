# GitHub Copilot Quickstart Guide

> **Agentic Feature Planning DevKit for GitHub Copilot**  
> Go from an idea to a grounded, verified implementation **Blueprint** in GitHub Copilot before writing a single line of code.

---

## ⚡ 1. Overview & Setup Options

You can set up the DevKit in an **existing repository** or a **new repository** in less than 2 minutes.

### Option A: One-Line Installer Script (Fastest & Zero Bloat)
Run the automated installer in your target repository root to install only the runtime files:

```bash
# In your target application repository root:
curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash -s -- --copilot

# (Or run './install.sh --copilot' from a local clone)
```
*This installs `.agents/skills/feature-planner/core` and `.github/agents/*.agent.md` directly. No git submodule overhead and no extra development files.*

### Option B: Git Submodule via `release` Branch (Recommended for Teams)
If your team wants to track DevKit updates via Git without pulling development-only assets (`tests/`, `design/`, `specs/`), point the submodule to the **`release` branch**:

```bash
# 1. Add submodule from the clean release branch:
git submodule add -b release https://github.com/AdityaGahukar/Agentic-Feature-Planning-DevKit.git .agents/skills/feature-planner

# 2. Setup Copilot Custom Agents:
mkdir -p .github/agents
cp .agents/skills/feature-planner/adapters/copilot/*.agent.md .github/agents/
```

### Option C: Direct Copy
```bash
# In your target repository root:
mkdir -p .agents/skills/feature-planner
mkdir -p .github/agents

# Copy only core and copilot agents:
cp -r /path/to/Agentic-Feature-Planning-DevKit/core .agents/skills/feature-planner/
cp /path/to/Agentic-Feature-Planning-DevKit/adapters/copilot/*.agent.md .github/agents/
```

---

## 📁 2. Verify Your Repository Structure

After completing setup, your repository should have the following files:

```text
your-project/
├── .github/
│   └── agents/
│       ├── feature-planner.agent.md   <-- Master planner custom agent
│       └── codebase-recon.agent.md    <-- Stage 2 Recon subagent (for large repos)
├── .agents/skills/feature-planner/
│   └── core/                          <-- Portable orchestrator & stages
├── src/                               <-- Your existing application code
└── .gitignore                         <-- Recommended: Add .devkit/run-state/
```

> [!TIP]
> **Gitignore Recommendation:** Add `.devkit/run-state/` to your `.gitignore` to avoid committing temporary checkpoint logs, but commit `.devkit/plans/` so the team can review feature blueprints in pull requests!
> ```text
> # .gitignore
> .devkit/run-state/
> ```

---

## 🚀 3. How to Plan Features with GitHub Copilot

### Step 1: Open Your Project
Open your project in **VS Code** (with the GitHub Copilot extension enabled) or launch GitHub Copilot in Agent Mode.

### Step 2: Trigger Planning in Copilot Chat
Open the Copilot Chat panel (`Ctrl+Alt+I` / `Cmd+Alt+I`) and call `@feature-planner`:

```text
@feature-planner Plan feature: Add API rate limiting to the authentication routes to prevent brute-force attacks.
```

### Advanced Prompt Options:
- **Planning Depth (`--depth`):**
  - `--depth auto` (Default): Automatically sizes based on repository complexity.
  - `--depth shallow`: Rapid lightweight plan (suitable for small tweaks or bug fixes).
  - `--depth deep`: Comprehensive analysis with deep test matrices and full ADRs.
  ```text
  @feature-planner Plan feature: Migrate database sessions to Redis --depth deep
  ```

- **Large Repositories & Monorepos (`--scope`):**
  Scope down to the target service or package so Copilot focuses reconnaissance where the feature lives:
  ```text
  @feature-planner Plan feature: Add Stripe webhook handler --scope services/billing
  ```

- **Advisory Technology Hints (`using ...`):**
  Guide architecture without overriding existing repository conventions:
  ```text
  @feature-planner Plan feature: Implement audit logging using OpenTelemetry and pino
  ```

- **Framework Pre-Scanning & Base Map Caching (`--init-base-map` / `--use-cached-recon`):**
  Deeply scan your framework's base classes, repositories, and architecture patterns once, then reuse it for all subsequent feature planning sessions:
  ```text
  # 1. Run baseline scan once (optionally targeting the framework folder with --scope):
  @feature-planner Build base framework map --init-base-map --scope packages/core-framework

  # 2. Plan features reusing the pre-scanned framework base (with delta-scan on feature scope):
  @feature-planner Plan feature: Add user profile avatars --scope apps/web --use-cached-recon

  # 3. If the core framework base classes change, refresh the base map:
  @feature-planner Refresh base framework map --update-base-map --scope packages/core-framework
  ```

  *When `--use-cached-recon` is passed, the `codebase-recon` subagent loads the framework baseline from `.devkit/base-repo-map.md`, scans only the feature scope (`apps/web`), and merges them into `.devkit/run-state/repo-map.md`. The base map stays clean and reusable across features!*

- **Review Gate & Clarifications (`--review-gates` / `--clarify`):**
  By default, Copilot asks clarifying questions whenever it hits genuine design choices or risky assumptions (at Intake, after Architecture, or after Impact & Risk) and gives Recommended Defaults—reply `"use defaults"` anytime to go fast.
  - To always pause after `impact-risk.md` before tasks are generated: add `--review-gates`.
  - To skip interactive questions and auto-pick safe defaults: add `--clarify minimal`.

---

## 🔄 4. How the Large Repo Subagent Works

When working in a large repository, `@feature-planner` automatically delegates **Stage 2 (Reconnaissance)** to `codebase-recon`:
1. `codebase-recon` opens in an **isolated context window**.
2. It parses manifests, explores entrypoints, and checks dependencies.
3. It writes `.devkit/run-state/repo-map.md` and `.devkit/run-state/repo-type.md` directly.
4. It returns a concise ~150-token summary back to `@feature-planner`.
5. `@feature-planner` proceeds with Stages 3–8 with maximum available context memory.

---

## 📑 5. Reviewing the Generated Blueprint

All planning artifacts are written to `<repo-root>/.devkit/plans/<feature-slug>/`:

```text
.devkit/plans/auth-rate-limiting/
├── feature-spec.md         # Requirements (FR-xxx), user stories, and acceptance criteria
├── impact-risk.md          # Blast radius, backward compatibility, security & risk register
├── implementation-plan.md  # Architectural approach & file summary
├── task-breakdown.md       # Phased atomic tasks (TASK-001) with dependency DAG
├── validation-plan.md      # Test specifications (TC-xxx) mapped to ACs
├── decisions.md            # Architecture Decision Records (ADRs) & trade-offs
└── run-summary.md          # 10-point Quality Gate verification audit
```

---

## ✏️ 6. Editing or Updating a Plan (Keeping All `.md` Files Consistent)

Because the Blueprint files are cross-linked (`FR-xxx` → `TASK-xxx` and `AC-xxx` → `TC-xxx`), use `@feature-planner` so every file stays in sync:

- **Option 1: Ask Copilot to make the change**
  ```text
  @feature-planner Revise plan auth-rate-limiting: Switch rate limit store from in-memory to Redis
  ```
- **Option 2: Edit the `.md` files yourself, then sync**
  Edit `feature-spec.md`, `decisions.md`, or `impact-risk.md` directly in VS Code, then run:
  ```text
  @feature-planner Sync plan auth-rate-limiting after manual edits
  ```

Copilot updates the affected downstream files (`impact-risk.md`, `implementation-plan.md`, `task-breakdown.md`, `validation-plan.md`) and re-runs the Quality Gate checks automatically.

---

## 🛠️ 7. Executing the Plan with Copilot

After reviewing the Blueprint, use Copilot to implement it task-by-task with zero confusion:

```text
Review .devkit/plans/auth-rate-limiting/task-breakdown.md.
Please implement Phase 1, TASK-001.
```

Because Copilot now references exact grounded file paths, existing repo conventions, and explicit acceptance criteria, implementation is fast, accurate, and won't hallucinate paths or break existing tests.

---

## ⏸️ 8. Crash Recovery & Resuming Interrupted Plans

If your network drops, you hit a rate limit, or the session ends prematurely:
- **In the same chat:** Simply type `continue`.
- **In a fresh chat:** Prompt:
  ```text
  @feature-planner Resume planning from .devkit/run-state/
  ```
The DevKit reads `.devkit/run-state/stage-log.md`, verifies the feature statement hash, skips already-completed stages, and resumes exactly where it stopped.
