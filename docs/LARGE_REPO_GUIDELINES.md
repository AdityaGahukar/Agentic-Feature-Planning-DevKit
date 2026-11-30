# Large Repository & Monorepo Optimization Guidelines

> **Target:** Large Codebases, Monorepos (Nx, Turborepo, Bazel, Gradle Multi-Project, Go Workspaces)  
> **Status:** Production Guidelines  

---

## 1. Challenges of Feature Planning in Large Repositories

When applying AI agentic planning to large repositories (100k+ lines of code, dozens of packages or microservices), several failure modes commonly arise:

1. **Context Window Saturation:** Recursively traversing folders loads hundreds of unimportant file paths and manifests, drowning out the core requirements.
2. **Loss of Focus / Dilution:** The agent tries to understand the entire monorepo rather than the subsystem where the feature actually lives.
3. **Budget Exhaustion:** Blind file exploration hits tool-call iteration limits before finding relevant code.
4. **Slow Turnaround:** Processing unnecessary modules inflates token costs and agent latency.

---

## 2. DevKit Architecture Adaptations for Large Repositories

The DevKit incorporates 5 key strategies to handle large codebases seamlessly:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      Large Repository Strategies                       │
├─────────────────────┬───────────────────────────┬──────────────────────┤
│ 1. Subagent Context │ 2. Subsystem Scoping      │ 3. Search-First      │
│    Isolation        │    (--scope <dir>)        │    Discovery         │
├─────────────────────┼───────────────────────────┼──────────────────────┤
│ 4. Extended Ignore  │ 5. Modular Checkpoint     │ 6. Strict File       │
│    Patterns         │    Consumption            │    Budget (50 files) │
└─────────────────────┴───────────────────────────┴──────────────────────┘
```

### Strategy 1: Subagent Context Isolation (`codebase-recon`)
- **How it works:** Stage 2 is offloaded to the internal `codebase-recon` subagent.
- **Why it matters:** The reconnaissance subagent scans files, examines configs, and writes `.devkit/run-state/repo-map.md` in its own isolated context window. It returns a concise ~150-token summary back to the master `@feature-planner`.
- **Result:** The primary planner's context remains 95%+ free for detailed architecture, task DAG breakdown, and quality gating.

### Strategy 2: Subsystem Scoping (`--scope <path>`)
In a monorepo containing multiple apps or services (e.g. `apps/web`, `services/billing`, `packages/shared-ui`):
- Pass an explicit subsystem scope:
  ```text
  @feature-planner Plan feature: Add webhook retry queue --scope services/billing
  ```
- The reconnaissance agent prioritizes manifests, configs, and dependencies inside `services/billing/` while acknowledging root-level workspace tooling.

### Strategy 3: Search-First Discovery Protocol
In massive repositories, standard directory walks miss needle-in-a-haystack dependencies:
- Instead of opening arbitrary folders, the agent executes targeted `search` queries on symbols, endpoints, and data models mentioned in the feature statement (e.g., `"UserController"`, `"/api/v1/auth"`, `"createPaymentIntent"`).
- The agent locates the exact module boundaries before deep file inspection.

### Strategy 4: Aggressive Enterprise Ignore List
Ensure your environment and recon tools ignore large build caches, generated assets, and third-party binaries:
- **Build & Artifacts:** `.turbo/`, `.nx/`, `bazel-*/`, `buck-out/`, `.gradle/`, `target/`, `dist/`, `build/`, `out/`, `bin/`, `obj/`
- **Package Managers:** `node_modules/`, `vendor/`, `packages/*/dist/`, `Pods/`
- **Infrastructure & Cloud:** `.terraform/`, `.serverless/`, `.aws-sam/`, `.cdk.staging/`
- **Generated Code:** `*.min.js`, `*.bundle.js`, `*.generated.*`, `*pb.go`, `*_grpc.pb.go`
- **Caches & Virtualenvs:** `.venv/`, `env/`, `__pycache__/`, `.pytest_cache/`, `coverage/`

### Strategy 5: Modular Checkpoint Consumption
Downstream stages (Stage 3 through 8) **never re-scan the entire codebase**.
They read the summarized checkpoints already written to:
- `.devkit/run-state/repo-map.md`
- `.devkit/run-state/repo-type.md`
- `.devkit/run-state/architecture.md`

This prevents redundant file searches and maintains lightning-fast execution even in multi-gigabyte repositories.

### Strategy 6: Framework Pre-Scanning & Persistent Base Repo Map
In repositories that build on an internal or complex architectural framework (e.g. Clean Architecture, NestJS, Spring Boot, Custom Core SDK):
- **Why it matters:** If the agent doesn't scan the core framework base classes before designing the feature, it risks creating generic implementations rather than inheriting existing base controllers, models, and repositories.
- **Targeting Framework Paths:** When the framework or SDK lives in a specific folder (e.g., `packages/core` or `libs/shared-framework`), pass `--scope <framework-folder>` to avoid scanning unrelated folders.
- **Delta-Merge Execution:** When planning subsequent features, the `codebase-recon` subagent:
  1. Loads framework base classes from `.devkit/base-repo-map.md`.
  2. Runs a fast delta-scan **only on the feature scope** (e.g. `services/billing`).
  3. Merges them into `.devkit/run-state/repo-map.md`. The baseline map `.devkit/base-repo-map.md` remains clean and unchanged!
- **How to use it:**
  1. Generate the base framework map once (targeting the framework folder):
     ```text
     @feature-planner Build base framework map --init-base-map --scope packages/core-framework
     ```
  2. For subsequent features, pass `--use-cached-recon`:
     ```text
     @feature-planner Plan feature: Add audit logger --scope services/billing --use-cached-recon
     ```
  3. If the framework base classes are updated, refresh the map:
     ```text
     @feature-planner Refresh framework base map --update-base-map --scope packages/core-framework
     ```

---

## 3. Recommended Prompts for Large Repositories

#### Standard Monorepo Feature:
```text
@feature-planner Plan feature: Add idempotency keys to checkout API --scope apps/api --depth deep
```

#### Cross-Cutting Monorepo Feature (Shared Library + Service):
```text
@feature-planner Plan feature: Upgrade logging to structured OpenTelemetry tracing --scope packages/logger,services/orders
```

#### Resuming an Interrupted Plan in a Large Repo:
```text
@feature-planner Resume planning from .devkit/run-state/
```
