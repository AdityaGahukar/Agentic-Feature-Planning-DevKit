# Generic Harness Adapter Contract (v1.0)

> **Document Version:** 1.0.0  
> **Status:** Standard Interface Contract for Future Agent Runtimes  
> **Applicable Runtimes:** Claude Code, Cursor, GitHub Copilot CLI, Cline, Aider, Custom LLM Harnesses  

---

## 1. Objective & Design Philosophy

The **Agentic Feature Planning DevKit** maintains a strictly harness-agnostic core. Any AI coding assistant or autonomous agent platform can execute the DevKit without rewriting planning logic, provided it implements the four primitive integration capabilities outlined in this contract.

---

## 2. The Four Adapter Primitives

Any conforming harness adapter must fulfill the following four capabilities:

### Primitive 1: Workspace Access & Sandboxed I/O
- **Repository Read Access:** The agent must be granted filesystem read access to inspect files, manifests, directories, and configuration profiles within the target repository.
- **Sandboxed Write Access:** The agent must be granted write access **strictly restricted to `<repo-root>/.devkit/`**. The harness or adapter must prevent write operations to application source files, existing tests, or build outputs during planning runs.

### Primitive 2: Instruction Injection
- The adapter must inject [`core/orchestrator.md`](../core/orchestrator.md) as the driving prompt or system instruction for the planning session.
- The agent must be directed to read individual stage instructions from `core/stages/` as instructed by the master orchestrator.

### Primitive 3: Human Clarification Relay (Interactive Harnesses)
- If any planning stage boundary (Stages 1, 3, 4, or 5) detects unresolved **Tier 4 Critical Ambiguities**, **Tier 3 Design Choices**, or non-trivial assumptions per `core/rubrics/evidence_rubric.md`, the adapter relays the batched question list (uncapped, each with a Recommended Default) to the user and waits for input.
- Once user input is received (or `"use defaults"`), the adapter injects the answers into the session context to resume the pipeline.
- **Headless Fallback:** In non-interactive or batch environments (`clarifyMode: "minimal"`), the adapter instructs the agent to select the safe recommended default automatically and log each choice under `decisions.md`.

### Primitive 4: CLI & Tool Independence & Revision Sync
- The harness must **not** require an external compiled binary, database, or background service.
- Standard LLM tool-calling capabilities (`read_file`, `write_file`, and optionally a command runner for directory listings or `git status`) are completely sufficient.
- **Blueprint Revisions:** The harness should support `core/revision_protocol.md` so post-plan edits cascade consistently across all `.devkit/plans/<slug>/` files and re-run Stage 8 Quality Gates.

### Primitive 5 (Optional / Scaling): Large Codebase & Subagent Context Offloading
For large repositories, monorepos, and multi-tier systems:
- **Subsystem Scoping:** The adapter may accept a `--scope <directory>` parameter to constrain Stage 2 reconnaissance to specific subsystems or packages.
- **Subagent Offloading:** The harness may delegate Stage 2 reconnaissance to an isolated subagent (e.g., Copilot `codebase-recon`, Antigravity `research`, or background worker) so that large file inspections do not exhaust the master planner's context window.
- **Persistent Framework Base Map:** The adapter should support writing and loading `<repo-root>/.devkit/base-repo-map.md`. When present, Stage 2 skips re-crawling the filesystem and reuses the pre-analyzed framework abstractions.

---

## 3. Reference Implementation: Headless / Scripted Adapter (TypeScript / Python)

Below is an abstract reference implementation demonstrating how a future harness executes the DevKit:

```typescript
/**
 * Conforming Harness Adapter Skeleton
 */
interface DevKitInputs {
  repoRoot: string;
  featureStatement: string;
  stackHint?: string;
  scope?: string; // Subsystem scoping for monorepos
  depth?: "auto" | "shallow" | "deep";
  featureIdOverride?: string;
  baseMapMode?: "use-cached" | "init" | "standard";
}

class GenericDevKitAdapter {
  constructor(private agent: HostAgentClient, private fs: FileSystemTool) {}

  async executePlanning(inputs: DevKitInputs): Promise<void> {
    // 1. Validate Target Repository
    if (!this.fs.exists(inputs.repoRoot)) {
      throw new Error(`Repository root not found: ${inputs.repoRoot}`);
    }

    // 2. Prepare Sandbox Directory
    const devkitDir = `${inputs.repoRoot}/.devkit`;
    this.fs.ensureDir(`${devkitDir}/run-state`);

    // 3. Construct System Prompt with Core Orchestrator
    const orchestratorPrompt = this.fs.readFile("core/orchestrator.md");
    const sessionPrompt = `
      ${orchestratorPrompt}

      TARGET REPOSITORY: ${inputs.repoRoot}
      FEATURE STATEMENT: "${inputs.featureStatement}"
      STACK HINT: ${inputs.stackHint || "none"}
      PLANNING DEPTH: ${inputs.depth || "auto"}
      SLUG OVERRIDE: ${inputs.featureIdOverride || "none"}
    `;

    // 4. Delegate to Host Agent
    await this.agent.runSession({
      systemPrompt: sessionPrompt,
      tools: {
        readFile: (path) => this.fs.readFile(path),
        writeFile: (path, content) => {
          // Strictly enforce sandboxing
          if (!path.startsWith(devkitDir)) {
            throw new Error(`Write operation rejected outside sandbox: ${path}`);
          }
          return this.fs.writeFile(path, content);
        },
        runCommand: (cmd) => this.agent.executeShell(cmd)
      }
    });
  }
}
```

---

## 4. Verification & Conformance Checklist
A harness adapter is certified DevKit-compliant when:
- [ ] Core instructions in `core/` are invoked without modifications.
- [ ] No file outside `.devkit/` is written or modified during planning.
- [ ] The generated output in `.devkit/plans/<slug>/` contains all 7 Blueprint files.
- [ ] All Hard Quality Gates (`QG-H1` through `QG-H5`) pass successfully.
