# Feature Planning DevKit — Quickstart Guide

> **Get from a feature idea to a validated, repository-aware implementation plan in under 5 minutes.**

---

## 1. What is the DevKit?

When you ask an AI coding assistant to implement a new feature, it often jumps immediately into writing code. This causes hallucinated file paths, broken existing conventions, and failed tests.

The **Feature Planning DevKit** solves this by adding an autonomous **planning step** before coding begins. It inspects your project, extracts existing architecture patterns, and writes a complete, actionable **Blueprint** into your project without modifying any of your application source code.

- **Primary MVP Target:** Packaged natively for **Google Antigravity** as an autonomous skill.
- **Cross-Harness Portability:** The core engine (`core/`) is 100% portable Markdown instructions and can be executed in **Claude Code**, **Cursor**, or **Copilot** via direct instruction injection.

---

## 2. What do I need before using it?

1. An **AI coding assistant** (Google Antigravity for the native experience, or Claude Code / Cursor).
2. An **existing project codebase** where you want to plan a feature.
3. Access to this **`agentic-feature-planning-devkit`** repository (on GitHub or your local machine).

*(Note: Planning requires no databases, background daemons, or binary CLI installations. It runs entirely within your agentic environment.)*

---

## 3. How do I obtain and configure it?

You have two clean options to add the DevKit to your project:

### Option A: One-Line Installer Script (Universal for All AI Assistants)
Install only the lightweight runtime files (~170 KB) directly into your project in seconds:

```bash
# Universal for Google Antigravity, Cursor, Claude Code, Windsurf, Cline:
curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash

# For GitHub Copilot (also automatically sets up .github/agents/):
curl -fsSL https://raw.githubusercontent.com/AdityaGahukar/Agentic-Feature-Planning-DevKit/main/install.sh | bash -s -- --copilot
```
*Because this installs the portable `core/` engine into `.agents/skills/feature-planner/core/`, it works out of the box with any AI assistant!*

### Option B: Git Submodule via `release` Branch (Recommended for Teams)
Keep the DevKit pinned inside your project repository without pulling development assets (`tests/`, `design/`, `specs/`):

```bash
# In your target application repository root:
cd /path/to/my-project

# Add DevKit from the clean distribution branch:
git submodule add -b release https://github.com/AdityaGahukar/Agentic-Feature-Planning-DevKit.git .agents/skills/feature-planner
```

### Option C: Direct Local Copy
If you already have this DevKit cloned on your machine:

```bash
# In your target application repository root:
mkdir -p .agents/skills/feature-planner
cp -r /path/to/Agentic-Feature-Planning-DevKit/core .agents/skills/feature-planner/
cp -r /path/to/Agentic-Feature-Planning-DevKit/adapters/antigravity/* .agents/skills/feature-planner/

# For Copilot:
mkdir -p .github/agents
cp /path/to/Agentic-Feature-Planning-DevKit/adapters/copilot/*.agent.md .github/agents/
```

---

## 4. How do I plan a feature?

### In Google Antigravity (Native Skill)

1. Open your target project in Antigravity or launch the CLI:
   ```bash
   cd /path/to/my-project
   agy
   ```
2. Simply ask in chat using natural language:
   ```text
   Plan feature: Add rate limiting to the login endpoint to prevent brute-force attacks.
   ```
   Antigravity will automatically detect the `.agents/skills/feature-planner` skill, inspect your codebase (read-only), and generate the complete plan.

### In GitHub Copilot (Native Custom Agent Experience)

1. Open your target project in VS Code with the Copilot extension.
2. In Copilot Chat, invoke the agent:
   ```text
   @feature-planner Plan feature: Add rate limiting to the login endpoint to prevent brute-force attacks.
   ```
3. For large repositories / monorepos, use subsystem scoping and base map caching:
   ```text
   # Initialize framework base map once:
   @feature-planner Build base framework map --init-base-map --scope packages/core-framework

   # Plan feature reusing the framework baseline:
   @feature-planner Plan feature: Add user profile avatars --scope apps/web --use-cached-recon
   ```

### In Other Tools (Claude Code / Cursor / Windsurf)

The core planning instructions in `core/orchestrator.md` are completely tool-agnostic. To run the DevKit in Claude Code or Cursor:

1. Open your target project in Claude Code or Cursor.
2. Provide the following prompt (pointing to where `core/orchestrator.md` is located):
   ```markdown
   Act as an autonomous Feature Planner. Follow the instructions in:
   .agents/skills/feature-planner/core/orchestrator.md

   Target Repository: Current directory
   Feature Statement: "Add rate limiting to the login endpoint to prevent brute-force attacks."
   
   Safety Constraint: Planning is read-only. Write all outputs strictly into .devkit/.
   ```

---

## 5. Where will the generated plans appear?

The DevKit generates all planning artifacts inside a **`.devkit/`** directory at the root of your target project. 

**You do NOT need to create this directory manually.** The DevKit creates it automatically.

Your project will look like this:

```text
my-project/
├── src/                    <-- Untouched (0 modifications)
├── tests/                  <-- Untouched (0 modifications)
├── package.json            <-- Untouched (0 modifications)
├── README.md
└── .devkit/                <-- Created automatically by DevKit
    └── plans/
        └── login-rate-limiting/
            ├── feature-spec.md         # Requirements (US, FR, and testable ACs)
            ├── impact-risk.md          # Blast radius, compatibility, security & risk register
            ├── implementation-plan.md  # Architecture approach & file summary
            ├── task-breakdown.md       # Phased TASK cards with dependency DAG
            ├── validation-plan.md      # Test specifications mapped to ACs
            ├── decisions.md            # Architecture decisions & assumptions
            └── run-summary.md          # Quality Gate audit results
```

---

## 6. What should I do with the plans?

Review the generated files in `.devkit/plans/login-rate-limiting/` (including `impact-risk.md` and `decisions.md`).

### ✏️ Need to change something in the plan?
If you want to update a requirement, decision, or risk after reviewing the `.md` files, keep all files consistent with one prompt:
- **Ask the planner to revise it:**
  - *Copilot:* `@feature-planner Revise plan login-rate-limiting: <what to change>`
  - *Antigravity / Other:* `Revise plan login-rate-limiting: <what to change>`
- **Or edit the `.md` files yourself, then sync:**
  - *Copilot:* `@feature-planner Sync plan login-rate-limiting after manual edits`
  - *Antigravity / Other:* `Sync plan login-rate-limiting after manual edits`

### 🛠️ Ready to implement?
Once you are satisfied with the acceptance criteria and task breakdown, ask Copilot, Antigravity, Claude Code, or Cursor to implement the first task:

```text
"Review .devkit/plans/login-rate-limiting/task-breakdown.md. 
Please implement Phase 1, TASK-001."
```

Because every file path is grounded in your actual codebase and every requirement has an explicit test case, the implementation proceeds quickly and reliably.

### ⏸️ Resuming an Interrupted Plan
If planning is interrupted:
- **In the same chat:** Type `continue` to resume immediately.
- **In a fresh chat:** Re-enter the **exact same feature statement** or prompt `Resume planning from .devkit/run-state/`.
- **Starting fresh:** Modifying prompt wording creates a new SHA-256 hash, automatically clearing temporary run-state and starting fresh.

---

## 7. Should I commit `.devkit/` to Git?

Choose whichever fits your workflow:

### Choice A: Team Planning (Recommended)
Commit the generated plans so your teammates can review, discuss, and implement them, while ignoring temporary runtime checkpoints:

Add this to your project's `.gitignore`:
```gitignore
# Ignore temporary planning run-state, but keep finished plans
.devkit/run-state/
```

### Choice B: Personal Planning
If you only want personal scratchpad plans and do not want `.devkit` pushed to GitHub at all:

Add this to your project's `.gitignore`:
```gitignore
# Ignore all DevKit plans and temporary state
.devkit/
```
