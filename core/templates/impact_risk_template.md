---
devkit_version: "0.2.0"
artifact_type: "impact-risk"
feature_id: "{{feature_slug}}"
feature_name: "{{feature_name}}"
repo: "{{repo_path}}"
generated_at: "{{iso_timestamp}}"
planning_depth: "{{depth}}"
status: "{{status}}"
schema_version: "1"
---

# Impact & Risk Analysis: {{feature_name}}

## 1. File Target Inventory (Blast Radius)

### 1.1 Existing Files to Modify
| File Path | Nature of Changes | Risk Level |
|---|---|---|
| `{{existing_file_path_1}}` | {{change_description_1}} | Low / Medium / High |

### 1.2 Prospective Files to Create `[NEW FILE]`
| Prospective File Path | Purpose | Convention Basis |
|---|---|---|
| `[NEW FILE: {{new_file_path_1}}]` | {{new_file_purpose_1}} | `{{conventions_reference}}` |

---

## 2. Downstream Logical & Data Propagation (Semantic Blast Radius)

> Traces indirect downstream consumers affected by changes to business logic, data semantics, state rules, or shared contracts—even when schemas or signatures stay syntactically unchanged.

### 2.1 Downstream Consumer & Lineage Matrix
| Modified / Introduced Entity | Logical or Semantic Change | Downstream Consumers (Files / Models / Services) | Backfill / Cache / Migration Required? | Required Downstream Action |
|---|---|---|---|---|
| `{{upstream_entity}}` | {{logical_change_summary}} | {{downstream_consumers_list}} | Yes / No (`{{backfill_note}}`) | {{required_action}} |

### 2.2 External & Cross-Repo Consumer Risks
- **Unobserved External Consumers:** {{external_consumer_risk_or_none}} *(flag `[EXTERNAL CONSUMER RISK]` if shared tables, events, or public APIs may have readers outside this repo)*.

---

## 3. Cross-Cutting & Backward Compatibility Assessment

### 3.1 Cross-Cutting Concerns
- **Authentication & Authorization:** {{auth_impact}}
- **Logging & Telemetry:** {{logging_impact}}
- **Transactions & Caching:** {{transaction_cache_impact}}

### 3.2 Backward Compatibility
- **Database & Schema Changes:** {{schema_compatibility}}
- **API & Contract Changes:** {{api_compatibility}}
- **Client & Downstream Impact:** {{client_compatibility}}

---

## 4. Security & Performance Blast Radius

### 4.1 Security Vulnerability Surface
- **Input Validation & Sanitization:** {{input_validation_notes}}
- **Access Control & Auth Guards:** {{access_control_notes}}
- **Data Privacy & Secret Masking:** {{data_privacy_notes}}

### 4.2 Resource & Performance Constraints
- **Database Queries & Indexing:** {{db_perf_notes}}
- **Memory, CPU & I/O:** {{compute_perf_notes}}

---

## 5. Technical Risk Register

| Risk ID | Description | Likelihood | Impact | Mitigation Strategy |
|---|---|---|---|---|
| RISK-001 | {{risk_description}} | Low / Medium / High | Low / Medium / High | {{mitigation_strategy}} |

---

## 6. Related Artifacts
- [Feature Specification](./feature-spec.md)
- [Implementation Plan](./implementation-plan.md)
- [Task Breakdown](./task-breakdown.md)
- [Validation Plan](./validation-plan.md)
- [Decisions & ADRs](./decisions.md)
