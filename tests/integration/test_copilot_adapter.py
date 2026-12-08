"""
Integration test for GitHub Copilot Adapter packaging, manifest validity, and subagent configuration.
"""

import os
import unittest

class TestCopilotAdapter(unittest.TestCase):
    def setUp(self):
        self.root_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..")
        )
        self.copilot_dir = os.path.join(self.root_dir, "adapters", "copilot")
        self.planner_path = os.path.join(self.copilot_dir, "feature-planner.agent.md")
        self.recon_path = os.path.join(self.copilot_dir, "codebase-recon.agent.md")
        self.handler_path = os.path.join(self.copilot_dir, "handler.md")

    def test_feature_planner_agent_manifest(self):
        self.assertTrue(os.path.exists(self.planner_path), "feature-planner.agent.md must exist")
        with open(self.planner_path, "r") as f:
            content = f.read()

        # Frontmatter assertions
        self.assertIn("name: feature-planner", content)
        self.assertIn("target: vscode", content)
        self.assertIn("- read", content)
        self.assertIn("- search", content)
        self.assertIn("- edit", content)
        self.assertIn("- runSubagent", content)

        # Core instructions & safety assertions
        self.assertIn("Zero Application Mutation", content)
        self.assertIn(".devkit/", content)
        self.assertIn("codebase-recon", content)
        self.assertIn("stage1_intake.md", content)
        self.assertIn("stage8_quality_gate.md", content)
        self.assertIn("--init-base-map", content)
        self.assertIn("--use-cached-recon", content)

    def test_recon_subagent_manifest(self):
        self.assertTrue(os.path.exists(self.recon_path), "codebase-recon.agent.md must exist")
        with open(self.recon_path, "r") as f:
            content = f.read()

        # Frontmatter assertions
        self.assertIn("name: codebase-recon", content)
        self.assertIn("user-invocable: false", content)
        self.assertIn("- read", content)
        self.assertIn("- search", content)

        # Guardrails for large repos
        self.assertIn("node_modules", content)
        self.assertIn("repo-map.md", content)
        self.assertIn("repo-type.md", content)
        self.assertIn("50 relevant files", content)
        self.assertIn("base-repo-map.md", content)
        self.assertIn("BaseController", content)

    def test_copilot_handler_specification(self):
        self.assertTrue(os.path.exists(self.handler_path), "handler.md must exist")
        with open(self.handler_path, "r") as f:
            content = f.read()

        self.assertIn("@feature-planner", content)
        self.assertIn("--scope", content)
        self.assertIn("--init-base-map", content)
        self.assertIn("--use-cached-recon", content)
        self.assertIn("--update-base-map", content)
        self.assertIn("Tier 4 Critical Ambiguity", content)
        self.assertIn("file://", content)
        self.assertIn("task-breakdown.md", content)

    def test_recon_subagent_delta_merge_protocol(self):
        with open(self.recon_path, "r") as f:
            content = f.read()

        self.assertIn("Delta-Merging During Feature Planning", content)
        self.assertIn("--update-base-map", content)
        self.assertIn("--framework-path", content)
        self.assertIn("Pass 5", content)

    def test_core_stage2_and_schema_updates(self):
        stage2_path = os.path.join(self.root_dir, "core", "stages", "stage2_recon.md")
        schema_path = os.path.join(self.root_dir, "core", "schemas", "repo_map_schema.md")
        orch_path = os.path.join(self.root_dir, "core", "orchestrator.md")

        with open(stage2_path, "r") as f:
            stage2_content = f.read()
        with open(schema_path, "r") as f:
            schema_content = f.read()
        with open(orch_path, "r") as f:
            orch_content = f.read()

        # Stage 2 checks
        self.assertIn("Pass 5: Framework Pattern & Base Abstraction Deep-Scan", stage2_content)
        self.assertIn("base-repo-map.md", stage2_content)
        self.assertIn("--use-cached-recon", stage2_content)
        self.assertIn("--init-base-map", stage2_content)

        # Schema checks
        self.assertIn("Framework Architecture & Base Abstractions", schema_content)
        self.assertIn("BaseController", schema_content)

        # Orchestrator checks
        self.assertIn("scope", orch_content)
        self.assertIn("base_map_mode", orch_content)
        self.assertIn("base-repo-map.md", orch_content)

    def test_documentation_sync(self):
        quickstart_path = os.path.join(self.root_dir, "docs", "COPILOT_QUICKSTART.md")
        large_repo_path = os.path.join(self.root_dir, "docs", "LARGE_REPO_GUIDELINES.md")
        user_guide_path = os.path.join(self.root_dir, "docs", "USER_GUIDE.md")
        readme_path = os.path.join(self.root_dir, "README.md")

        with open(quickstart_path, "r") as f:
            qs_content = f.read()
        with open(large_repo_path, "r") as f:
            lr_content = f.read()
        with open(user_guide_path, "r") as f:
            ug_content = f.read()
        with open(readme_path, "r") as f:
            rm_content = f.read()

        # Quickstart assertions
        self.assertIn("--init-base-map", qs_content)
        self.assertIn("--use-cached-recon", qs_content)
        self.assertIn("--update-base-map", qs_content)
        self.assertIn("codebase-recon.agent.md", qs_content)

        # Large repo assertions
        self.assertIn("Strategy 6: Framework Pre-Scanning", lr_content)
        self.assertIn("--update-base-map", lr_content)
        self.assertIn("Delta-Merge", lr_content)

        # User guide assertions
        self.assertIn("adapters/copilot/", ug_content)
        self.assertIn("@feature-planner", ug_content)

        # Readme assertions
        self.assertIn("GitHub Copilot", rm_content)
        self.assertIn("--init-base-map", rm_content)
        self.assertIn("impact-risk.md", rm_content)
        self.assertIn("Revise plan", rm_content)
        self.assertIn("Sync plan", rm_content)
        self.assertIn("Revise plan", qs_content)
        self.assertIn("Sync plan", qs_content)
        self.assertIn("impact-risk.md", ug_content)

    def test_persistent_impact_risk_and_revision_protocol(self):
        impact_tpl = os.path.join(self.root_dir, "core", "templates", "impact_risk_template.md")
        revision_doc = os.path.join(self.root_dir, "core", "revision_protocol.md")
        stage5_doc = os.path.join(self.root_dir, "core", "stages", "stage5_impact_risk.md")
        rubric_doc = os.path.join(self.root_dir, "core", "rubrics", "evidence_rubric.md")

        self.assertTrue(os.path.exists(impact_tpl), "impact_risk_template.md must exist")
        self.assertTrue(os.path.exists(revision_doc), "revision_protocol.md must exist")

        with open(stage5_doc, "r") as f:
            s5 = f.read()
        with open(rubric_doc, "r") as f:
            rubric = f.read()
        with open(revision_doc, "r") as f:
            rev = f.read()

        self.assertIn("impact-risk.md", s5)
        self.assertIn("--review-gates", s5)
        self.assertNotIn("maximum 5", rubric.lower())
        self.assertIn("Stages 1, 3, 4, 5", rubric)
        self.assertIn("Revise plan", rev)
        self.assertIn("Sync plan", rev)
        self.assertIn("Stage 8", rev)

    def test_downstream_logical_propagation_analysis(self):
        impact_tpl = os.path.join(self.root_dir, "core", "templates", "impact_risk_template.md")
        stage5_doc = os.path.join(self.root_dir, "core", "stages", "stage5_impact_risk.md")
        stage6_doc = os.path.join(self.root_dir, "core", "stages", "stage6_tasks.md")
        stage7_doc = os.path.join(self.root_dir, "core", "stages", "stage7_validation.md")

        with open(impact_tpl, "r") as f:
            tpl = f.read()
        with open(stage5_doc, "r") as f:
            s5 = f.read()
        with open(stage6_doc, "r") as f:
            s6 = f.read()
        with open(stage7_doc, "r") as f:
            s7 = f.read()

        self.assertIn("Downstream Logical & Data Propagation", tpl)
        self.assertIn("[EXTERNAL CONSUMER RISK]", tpl)
        self.assertIn("Downstream Logical & Data Propagation Analysis", s5)
        self.assertIn("[EXTERNAL CONSUMER RISK]", s5)
        self.assertIn("Downstream Consumers, Backfills & Verification", s6)
        self.assertIn("Downstream Logical & Data Regression Cases", s7)

if __name__ == "__main__":
    unittest.main()
