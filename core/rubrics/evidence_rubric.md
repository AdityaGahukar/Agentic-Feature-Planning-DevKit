# The Evidence Rubric & Human Intervention Rules

This rubric defines the deterministic rules by which the DevKit evaluates technical choices, assumptions, and clarifying questions. The agent must NEVER fabricate confidence percentages (e.g. "I am 75% confident"). Every choice must be grounded in observable codebase evidence according to this 4-tier hierarchy.

---

## 1. The Four Evidence Tiers

### Tier 1: Evidence-Supported
- **Definition:** The decision is directly corroborated by existing repository code, dependency manifests, configuration files, or automated tests. At least two distinct signals in the repository support the choice.
- **Agent Action:** 
  - Adopt the choice immediately without asking the developer.
  - Record the decision in artifacts as `[ASSUMPTION: evidence-supported]`.
  - Cite the exact corroborating file paths in the assumption note.
- **Example:** The repository contains `prisma/schema.prisma` and imports `@prisma/client` in 5 service files. The feature requires database queries. The agent adopts Prisma.

### Tier 2: Reasonable Assumption
- **Definition:** The codebase is silent or provides no direct signal, but a standard industry convention provides a safe, low-risk, conservative default.
- **Agent Action:**
  - In **`interactive` mode** (default for chat harnesses): if the assumption has **Medium/High impact** or could meaningfully diverge from developer preferences, include it in the current stage's batched clarification prompt with the safe default pre-selected. If **Low risk / trivial** (e.g., standard HTTP status codes), adopt the default and log it as `[ASSUMPTION: reasonable-default]`.
  - In **`minimal` / headless mode**: adopt the default choice without pausing, document risk as "Low", and log as `[ASSUMPTION: reasonable-default]`.
- **Example:** The repository has REST endpoints with no pagination standard defined. The feature adds a listing endpoint. The agent defaults to standard `limit` and `offset` query parameters (or asks if pagination style is non-trivial).

### Tier 3: Design Choice
- **Definition:** Multiple valid technical or architectural approaches exist with meaningful trade-offs. The codebase does not dictate the choice.
- **Agent Action:**
  - In **`interactive` mode** (default for chat harnesses): **PAUSE at the stage boundary** and ask the developer to choose (with a clear Recommended Default and trade-offs), then record the confirmed choice as an Architecture Decision Record (ADR) in `decisions.md`.
  - In **`minimal` / headless mode**: select the most conservative, modular, and reversible option, create an ADR in `decisions.md` listing rejected alternatives, and do NOT pause.
- **Example:** A new service needs to parse CSV files or store rate-limit counters. It could use an external library/Redis or in-memory/standard parser.

### Tier 4: Critical Ambiguity
- **Definition:** A fundamental contradiction in requirements or missing core business logic that prevents deterministic planning. ALL THREE of the following conditions must be met:
  1. The answer fundamentally alters the technical architecture or implementation approach.
  2. The answer cannot be inferred from repository code or safe defaults.
  3. A wrong assumption would require rewriting major portions of the feature.
- **Agent Action:**
  - **PAUSE** execution immediately at the end of the stage where the ambiguity is discovered (Stage 1, Stage 3, Stage 4, or Stage 5).
  - Present **all** genuine unresolved questions (no artificial 5-question cap), formatted clearly with context, options, and a Recommended Default.
  - Await developer answers, record them in the stage checkpoint (`intake.md`, `architecture.md`, or `decisions.md`), and resume automatically.

---

## 2. Multi-Stage Batched Clarification Protocol & Constraints

When ambiguities, design choices (Tier 3), or non-trivial assumptions (Tier 2) arise, the agent must adhere to these rules:
1. **Never Spam Tier 1 Facts:** Never ask the developer about decisions already corroborated by existing repository code (`Tier 1: Evidence-Supported`).
2. **Stage-Boundary Batching (Stages 1, 3, 4, 5):** Clarifications are **not restricted to Stage 1 only**. Whenever new unknowns or architectural trade-offs are uncovered after inspecting real code (e.g. after Stage 3 Architecture or Stage 5 Impact & Risk), batch all questions for that stage together and pause once at that stage boundary rather than interrupting mid-step.
3. **Uncapped Questions When Needed:** Ask every genuine unresolved question rather than truncating at an arbitrary limit. Keep each question concise so the developer can answer rapidly (e.g. `1A, 2B, or "use defaults"`).
4. **Structured Question Format:**
   ```markdown
   ### ⚠️ Clarification & Design Decisions Needed (Stage <N>)

   Please confirm the following choices before I proceed (reply with option letters, custom notes, or `"use defaults"`):

   1. [Question Title] *(Tier 3 Design Choice / Tier 4 Critical Ambiguity)*
      - **Context:** Why this cannot be inferred from the codebase.
      - **Option A:** [Description and architectural impact]
      - **Option B:** [Description and architectural impact]
      - **Recommended Default:** [Option selected if unanswered or `"use defaults"`]
   ```
5. **Fast-Reply & Headless Fallback:** If the developer replies `"use defaults"` (or the harness runs in `--clarify minimal` / non-interactive mode), the agent adopts the recommended defaults, logs each choice as `[ASSUMPTION: reasonable-default (default-accepted)]` or an ADR in `decisions.md`, and proceeds autonomously.
