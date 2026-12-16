# Feature Planning DevKit — Practical User Guide

> **A straightforward guide to using the Feature Planning DevKit across your projects and agentic environments.**

---

## 1. What is the DevKit?

The **Feature Planning DevKit** is an autonomous planning engine that analyzes your codebase and writes a complete, structured implementation plan (called a **Blueprint**) before any coding begins.

When you give it a feature request, it:
1. **Scans your project (read-only):** Detects existing code structure, naming conventions, and test setups.
2. **Generates requirements & tasks:** Writes clear acceptance criteria, atomic tasks, and test specifications.
3. **Guarantees zero code modifications:** Writes strictly to `.devkit/`. It never edits or breaks your existing application code during planning.

---

## 2. Multi-Harness Architecture: MVP vs. Universal Portability

A key design feature of the DevKit is the strict separation between its **Core Intelligence** and its **Harness Adapters**:

```
agentic-feature-planning-devkit/
├── core/                  <-- 100% PORTABLE: Markdown instructions, schemas, rubrics.
│                              Zero proprietary dependencies. Runs on ANY LLM harness.
└── adapters/
    ├── antigravity/       <-- GOOGLE ANTIGRAVITY: Native skill discovery (.agents/skills/)
    ├── copilot/           <-- GITHUB COPILOT: Custom agent & Stage 2 recon subagent
    └── generic_contract.md<-- Standard interface for future Claude/Cursor native plugins
```

- **Google Antigravity:** Fully supported with native skill auto-discovery (`SKILL.md`). You can simply talk to the agent in chat and it activates automatically. See the [Google Antigravity Quickstart](ANTIGRAVITY_QUICKSTART.md).
- **GitHub Copilot:** Fully supported with native custom agents (`.github/agents/feature-planner.agent.md` and `codebase-recon.agent.md`). See the [GitHub Copilot Quickstart](COPILOT_QUICKSTART.md).
- **Other Runtimes (Claude Code, Cursor, Cline):** Fully compatible! Because `core/orchestrator.md` is pure Markdown, any tool can execute it via instruction injection.

---

## 3. How do I get it?

### Publishing / Sourcing from GitHub
The DevKit is published on GitHub at:
```text
https://github.com/AdityaGahukar/Agentic-Feature-Planning-DevKit
```

Developers can obtain and install the DevKit into any project using one of the methods below.

---

## 4. How do I set it up in my project?

You do **not** need a separate repository containing just `core/` and `adapters/`. Because the DevKit is lightweight (~680 KB total), you can install it using any of these methods:

### Method 1: Git Submodule via `release` Branch (Best for Teams)
Keep the DevKit pinned inside your application repository without pulling development assets (`tests/`, `design/`, `specs/`):

```bash
# In your target application repository:
git submodule add -b release https://github.com/AdityaGahukar/Agentic-Feature-Planning-DevKit.git .agents/skills/feature-planner
```

### Method 2: One-Line Installer Script (Universal for Any AI Assistant)
Run the automated installer in your target project root:
```bash
# Universal for Google Antigravity, Cursor, Claude Code, Windsurf, Cline:
curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash

# For GitHub Copilot (also configures .github/agents/):
curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash -s -- --copilot

# OR from a local clone on your machine:
/path/to/Agentic-Feature-Planning-DevKit/install.sh --copilot
```
This automatically places the skill files and portable core into `.agents/skills/feature-planner/` (enabling Antigravity and any instruction-injected LLM), and copies `adapters/copilot/*.agent.md` into `.github/agents/` for GitHub Copilot.

### Method 3: Global Installation (Available across all local projects)
To make the skill automatically available in every project on your machine:
```bash
mkdir -p ~/.gemini/config/skills/feature-planner
cp -r /path/to/agentic-feature-planning-devkit/adapters/antigravity/* ~/.gemini/config/skills/feature-planner/
cp -r /path/to/agentic-feature-planning-devkit/core ~/.gemini/config/skills/feature-planner/
```

---

## 5. How do I plan a feature?

### In Google Antigravity (Native Skill Experience)

1. Open your target project:
   ```bash
   cd /path/to/my-project
   agy
   ```
2. Request feature planning in chat:
   ```text
   Plan feature: Add retry handling with exponential backoff to the Stripe payment client.
   ```
3. Antigravity detects the skill, scans your repository (read-only), and generates the complete Blueprint under `.devkit/plans/`.

### In GitHub Copilot (Native Custom Agent Experience)

1. Open your target repository in VS Code (with GitHub Copilot enabled).
2. Ensure `.github/agents/feature-planner.agent.md` and `codebase-recon.agent.md` are present.
3. Open Copilot Chat and request feature planning:
   ```text
   @feature-planner Plan feature: Add retry handling with exponential backoff to the Stripe payment client.
   ```
4. For large repositories or monorepos:
   ```text
   # Target a specific subsystem:
   @feature-planner Plan feature: Add webhook retry queue --scope services/billing

   # Pre-scan framework base classes once:
   @feature-planner Build base framework map --init-base-map --scope packages/core-framework

   # Plan features reusing the framework base:
   @feature-planner Plan feature: Add refund workflow --scope services/billing --use-cached-recon
   ```

### In Claude Code, Cursor, or Windsurf (Instruction Injection)

Because `core/orchestrator.md` is pure Markdown, you can run the DevKit directly:

1. Open your project in Claude Code or Cursor.
2. In the chat prompt (or in your project's `.cursorrules` / `CLAUDE.md`), provide this instruction:
   ```markdown
   Act as an autonomous Feature Planner. Follow the instructions in:
   .agents/skills/feature-planner/core/orchestrator.md

   Target Repository: Current workspace
   Feature Statement: "Add retry handling with exponential backoff to the Stripe payment client."
   
   Constraint: Planning is read-only. Write all outputs strictly into .devkit/.
   ```

---

## 6. What will it generate?

Every planning run produces seven cohesive documents:

| Document | Purpose |
|---|---|
| **`feature-spec.md`** | User stories, functional requirements (`FR-xxx`), and testable acceptance criteria (`AC-xxx`). |
| **`impact-risk.md`** | Persistent blast radius (files to modify/create), compatibility, security analysis, and `RISK-xxx` register. |
| **`implementation-plan.md`** | Architecture strategy, code reuse opportunities, and summary linking to `impact-risk.md`. |
| **`task-breakdown.md`** | Phased task cards (`TASK-xxx`) with file paths, instructions, and an editable Mermaid dependency diagram. |
| **`validation-plan.md`** | Concrete test cases (`TC-xxx`) mapped 1-to-1 to each acceptance criterion using your project's test framework. |
| **`decisions.md`** | Architecture Decision Records (ADRs) explaining choices made and alternative options rejected. |
| **`run-summary.md`** | Executive summary and quality gate audit results confirming zero circular tasks or invalid file paths. |

---

## 7. Where are the generated files stored?

All files are created inside a **`.devkit/`** directory in your project's root:

```text
my-project/
├── src/
├── tests/
├── package.json
└── .devkit/                         <-- Created automatically by DevKit
    ├── run-state/                   <-- Temporary checkpoint files (purged on completion)
    └── plans/
        └── retry-handling-stripe/   <-- Permanent Blueprint folder
            ├── feature-spec.md
            ├── impact-risk.md
            ├── implementation-plan.md
            ├── task-breakdown.md
            ├── validation-plan.md
            ├── decisions.md
            └── run-summary.md
```

You do not need to create `.devkit/` manually; the DevKit creates it automatically.

### Editing or Updating a Plan Later
If you want to change decisions, requirements, or risks after reviewing the `.md` files:
- **Ask the planner to revise it:** `@feature-planner Revise plan retry-handling-stripe: <what to change>` (or `Revise plan <slug>: <change>` in Antigravity)
- **Or edit the `.md` files manually and sync:** `@feature-planner Sync plan retry-handling-stripe after manual edits` (or `Sync plan <slug> after manual edits` in Antigravity)

The planner cascades your changes through downstream tasks and test cases and re-verifies the Quality Gate automatically.

---

## 8. Should I push the generated files to GitHub?

You have two simple options:

### Choice A: Team Collaboration (Recommended)
Keep your plans in Git so that code reviewers, team members, or other AI agents can inspect and follow the Blueprint.

Add this line to your project's `.gitignore`:
```gitignore
# Keep generated plans, ignore temporary checkpoint files
.devkit/run-state/
```

### Choice B: Local / Personal Only
If you prefer not to check any planning files into version control:

Add this line to your project's `.gitignore`:
```gitignore
# Ignore all DevKit files
.devkit/
```

---

## 9. What if planning is interrupted?

If your session disconnects, hits a token limit, or pauses midway through planning:

1. **Your progress is preserved:** After every stage, intermediate state is saved inside `.devkit/run-state/`.
2. **In the same chat session:** Simply type `continue`. The agent retains session context and resumes the orchestrator loop where it left off.
3. **In a brand-new chat session:**
   - **Send the exact same feature prompt:**
     ```text
     Plan feature: Add retry handling with exponential backoff to the Stripe payment client.
     ```
     The DevKit validates the statement's SHA-256 hash against `stage-log.md` and resumes immediately from the interrupted stage without re-running prior stages.
   - **Or explicitly resume:**
     ```text
     Resume the in-progress planning run from .devkit/run-state/
     ```
4. **Why changing the prompt starts fresh:**
   If you modify the prompt wording (e.g., adding words like *"in this project"*), the SHA-256 hash changes. The DevKit's stale-state safeguard (Algorithm 3) intentionally clears `.devkit/run-state/` and starts a brand-new plan to avoid cross-feature contamination. (Typing only `continue` in a brand-new chat will also fail because the new session lacks context and the hash check fails).

---

## 10. How do I update the DevKit?

- **If using Git Submodule:**
  ```bash
  git submodule update --remote .agents/skills/feature-planner
  ```
- **If using Installer / Copy:**
  ```bash
  curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash
  ```

Because all generated plans are self-contained Markdown files inside `.devkit/plans/`, updating the DevKit will never modify or break your existing plans.
