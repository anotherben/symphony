#!/usr/bin/env python3
"""Self-tests for enterprise mechanical gate scripts."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from datetime import datetime, timezone
from pathlib import Path


REPO = Path(__file__).resolve().parents[3]
ENTERPRISE = REPO / "tools" / "enterprise-skills"
HARNESS_SCRIPTS = ENTERPRISE / "enterprise-harness" / "scripts"
GENERIC_SCRIPTS = ENTERPRISE / "scripts"
ENTERPRISE_SCRIPTS = ENTERPRISE / "enterprise" / "scripts"


def run(args: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=cwd or REPO,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )


def must_run(
    args: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    completed = run(args, cwd=cwd, env=env)
    if completed.returncode != 0:
        raise AssertionError(f"command failed: {' '.join(args)}\n{completed.stdout}")
    return completed


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, payload: object) -> None:
    write(path, json.dumps(payload, indent=2))


def make_executable(path: Path, text: str) -> None:
    write(path, text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def init_git_repo(root: Path) -> None:
    must_run(["git", "init"], cwd=root)
    must_run(["git", "config", "user.email", "enterprise-tests@example.test"], cwd=root)
    must_run(["git", "config", "user.name", "Enterprise Tests"], cwd=root)
    write(root / "README.md", "test repo\n")
    must_run(["git", "add", "README.md"], cwd=root)
    must_run(["git", "commit", "-m", "initial"], cwd=root)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


class GateScriptTests(unittest.TestCase):
    def test_validate_evals_current_suite_passes(self) -> None:
        completed = run(
            [sys.executable, str(GENERIC_SCRIPTS / "validate_evals.py"), "--root", str(ENTERPRISE)]
        )
        self.assertEqual(completed.returncode, 0, completed.stdout)
        self.assertIn("enterprise eval validation OK", completed.stdout)

    def test_run_with_receipt_writes_pass_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_git_repo(root)
            completed = must_run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "run_with_receipt.py"),
                    "--repo-root",
                    str(root),
                    "--receipt-log",
                    ".codex/enterprise-state/receipts.jsonl",
                    "--id",
                    "PC-1",
                    "--proof-type",
                    "unit",
                    "--test-file",
                    "tests/example.test.py",
                    "--test-name",
                    "test example",
                    "--changed-runtime-path",
                    "src/example.py",
                    "--",
                    sys.executable,
                    "-c",
                    "print('PASS PC-1')",
                ],
                cwd=root,
            )
            receipt = json.loads(completed.stdout)
            self.assertEqual(receipt["command_status"], "PASS")
            self.assertEqual(receipt["id"], "PC-1")
            log_path = root / ".codex/enterprise-state/receipts.jsonl"
            self.assertTrue(log_path.is_file())

    def test_check_pc_trace_requires_receipted_pc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_git_repo(root)
            receipt_output = must_run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "run_with_receipt.py"),
                    "--repo-root",
                    str(root),
                    "--receipt-log",
                    "receipts.jsonl",
                    "--id",
                    "PC-1",
                    "--proof-type",
                    "unit",
                    "--test-file",
                    "tests/example.test.py",
                    "--test-name",
                    "test example",
                    "--changed-runtime-path",
                    "src/example.py",
                    "--edge-case",
                    "empty input",
                    "--",
                    sys.executable,
                    "-c",
                    "print('PASS PC-1')",
                ],
                cwd=root,
            )
            receipt = json.loads(receipt_output.stdout)
            postconditions = root / "postconditions.json"
            evidence = root / "evidence.md"
            write_json(
                postconditions,
                {
                    "postconditions": [
                        {
                            "id": "PC-1",
                            "test_file": "tests/example.test.py",
                            "test_name": "test example",
                        }
                    ]
                },
            )
            write(
                evidence,
                "```json\n"
                + json.dumps(
                    {
                        "enterprise_pc_trace": {
                            "id": "PC-1",
                            "command": receipt["command"],
                            "command_status": "PASS",
                            "verified_at": now_iso(),
                            "head_sha": receipt["head_sha"],
                            "test_file": "tests/example.test.py",
                            "test_name": "test example",
                            "changed_runtime_paths": ["src/example.py"],
                            "proof_type": "unit",
                            "pass_output": "PASS PC-1",
                            "edge_cases": ["empty input"],
                            "receipt_id": receipt["receipt_id"],
                        }
                    }
                )
                + "\n```\n",
            )
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "check_pc_trace.py"),
                    "--postconditions",
                    str(postconditions),
                    "--evidence",
                    str(evidence),
                    "--repo-root",
                    str(root),
                    "--receipt-log",
                    str(root / "receipts.jsonl"),
                ],
                cwd=root,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn('"result": "PASS"', completed.stdout)

    def test_changed_file_proof_map_maps_runtime_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_git_repo(root)
            write(root / "src/example.py", "print('v1')\n")
            must_run(["git", "add", "src/example.py"], cwd=root)
            must_run(["git", "commit", "-m", "add runtime"], cwd=root)
            write(root / "src/example.py", "print('v2')\n")
            must_run(["git", "add", "src/example.py"], cwd=root)
            must_run(["git", "commit", "-m", "change runtime"], cwd=root)
            receipt_output = must_run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "run_with_receipt.py"),
                    "--repo-root",
                    str(root),
                    "--receipt-log",
                    "receipts.jsonl",
                    "--id",
                    "PC-CHANGED",
                    "--proof-type",
                    "code_execution",
                    "--test-file",
                    "tests/example.test.py",
                    "--test-name",
                    "test runtime change",
                    "--changed-runtime-path",
                    "src/example.py",
                    "--",
                    sys.executable,
                    "src/example.py",
                ],
                cwd=root,
            )
            receipt = json.loads(receipt_output.stdout)
            evidence = root / "evidence.md"
            write(
                evidence,
                "```json\n"
                + json.dumps(
                    {
                        "enterprise_changed_file_proof": {
                            "id": "PC-CHANGED",
                            "command": receipt["command"],
                            "command_status": "PASS",
                            "verified_at": now_iso(),
                            "head_sha": receipt["head_sha"],
                            "test_file": "tests/example.test.py",
                            "test_name": "test runtime change",
                            "changed_runtime_paths": ["src/example.py"],
                            "proof_type": "code_execution",
                            "pass_output": "v2",
                            "receipt_id": receipt["receipt_id"],
                        }
                    }
                )
                + "\n```\n",
            )
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "changed_file_proof_map.py"),
                    "--repo-root",
                    str(root),
                    "--base",
                    "HEAD~1",
                    "--head",
                    "HEAD",
                    "--evidence",
                    str(evidence),
                    "--receipt-log",
                    str(root / "receipts.jsonl"),
                ],
                cwd=root,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn('"result": "PASS"', completed.stdout)

    def test_validate_structured_proof_rejects_unreceipted_verify(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "review.md"
            write(
                artifact,
                "Verification Report\n```json\n"
                + json.dumps(
                    {
                        "enterprise_pc_trace": {
                            "id": "PC-1",
                            "command": "pytest",
                            "command_status": "PASS",
                            "head_sha": "abc",
                            "test_file": "tests/example.test.py",
                            "test_name": "test example",
                            "proof_type": "unit",
                            "pass_output": "PASS",
                        },
                        "enterprise_changed_file_proof": {
                            "id": "PC-1",
                            "changed_runtime_paths": ["src/example.py"],
                        },
                    }
                )
                + "\n```\n",
            )
            completed = run(
                [
                    sys.executable,
                    str(GENERIC_SCRIPTS / "validate_structured_proof.py"),
                    "--artifact",
                    str(artifact),
                    "--path",
                    "docs/reviews/example-review.md",
                ]
            )
            self.assertNotEqual(completed.returncode, 0, completed.stdout)
            self.assertIn("missing receipt_id", completed.stdout)

    def test_validate_overlay_manifest_current_manifest_passes(self) -> None:
        completed = run(
            [
                sys.executable,
                str(ENTERPRISE / "enterprise-discover/scripts/validate_overlay_manifest.py"),
                "--repo-root",
                str(REPO),
                "--manifest",
                str(REPO / ".codex/repo-skills/helpdesk-enterprise-manifest.json"),
            ]
        )
        self.assertEqual(completed.returncode, 0, completed.stdout)
        manifest = json.loads((REPO / ".codex/repo-skills/helpdesk-enterprise-manifest.json").read_text(encoding="utf-8"))
        self.assertIn("helpdesk-enterprise-stack-review", manifest["generated_skills"])

    def test_pr_readiness_uses_repo_profile_risk_classes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_bin = root / "bin"
            fake_bin.mkdir()
            make_executable(
                fake_bin / "gh",
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['api', 'graphql']:\n"
                "    print(json.dumps({'data': {'repository': {'pullRequest': {\n"
                "        'number': 1,\n"
                "        'isDraft': True,\n"
                "        'headRefOid': 'HEAD123',\n"
                "        'reviewDecision': None,\n"
                "        'mergeStateStatus': 'CLEAN',\n"
                "        'files': {'nodes': [{'path': 'custom/risky.txt'}]},\n"
                "        'reviewThreads': {'nodes': []},\n"
                "    }}}}))\n"
                "else:\n"
                "    print('unexpected gh args: ' + ' '.join(sys.argv[1:]), file=sys.stderr)\n"
                "    sys.exit(2)\n",
            )
            profile = root / "profile.json"
            evidence = root / "evidence.md"
            write_json(
                profile,
                {
                    "pr_readiness": {
                        "risk_classes": [
                            {
                                "name": "custom-profile-risk",
                                "path_patterns": ["custom/risky\\.txt"],
                                "advisory_terms": ["bespoke correctness"],
                            }
                        ]
                    }
                },
            )
            write(
                evidence,
                "```json\n"
                + json.dumps(
                    {
                        "enterprise_pr_readiness": {
                            "head_sha": "HEAD123",
                            "mode": "high-risk-draft",
                            "advisory_disposition": "none",
                        }
                    }
                )
                + "\n```\n",
            )
            env = dict(os.environ)
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "pr_readiness_gate.py"),
                    "--repo",
                    "owner/repo",
                    "--pr",
                    "1",
                    "--repo-profile",
                    str(profile),
                    "--evidence",
                    str(evidence),
                ],
                env=env,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            payload = json.loads(completed.stdout)
            self.assertEqual(payload["result"], "PASS")
            self.assertEqual(payload["high_risk_paths"], ["custom/risky.txt"])
            self.assertEqual(payload["high_risk_details"][0]["risk_classes"], ["custom-profile-risk"])

    def test_pr_readiness_fails_closed_without_repo_profile(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_bin = root / "bin"
            fake_bin.mkdir()
            make_executable(
                fake_bin / "gh",
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['api', 'graphql']:\n"
                "    print(json.dumps({'data': {'repository': {'pullRequest': {\n"
                "        'number': 1,\n"
                "        'isDraft': False,\n"
                "        'headRefOid': 'HEAD123',\n"
                "        'reviewDecision': None,\n"
                "        'mergeStateStatus': 'CLEAN',\n"
                "        'files': {'nodes': [{'path': 'apps/api/database/migrations/999.sql'}]},\n"
                "        'reviewThreads': {'nodes': []},\n"
                "    }}}}))\n"
                "else:\n"
                "    sys.exit(2)\n",
            )
            env = dict(os.environ)
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "pr_readiness_gate.py"),
                    "--repo",
                    "owner/repo",
                    "--pr",
                    "1",
                    "--repo-profile",
                    str(root / "missing-profile.json"),
                ],
                env=env,
            )
            self.assertNotEqual(completed.returncode, 0, completed.stdout)
            self.assertIn("missing repo profile", completed.stdout)

    def test_pr_readiness_profile_patterns_avoid_substring_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_bin = root / "bin"
            fake_bin.mkdir()
            make_executable(
                fake_bin / "gh",
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['api', 'graphql']:\n"
                "    print(json.dumps({'data': {'repository': {'pullRequest': {\n"
                "        'number': 1,\n"
                "        'isDraft': False,\n"
                "        'headRefOid': 'HEAD123',\n"
                "        'reviewDecision': None,\n"
                "        'mergeStateStatus': 'CLEAN',\n"
                "        'files': {'nodes': [\n"
                "          {'path': '.codex/enterprise-state/repo-profile.json'},\n"
                "          {'path': 'tests/enterprise-regression-workflow.test.cjs'}\n"
                "        ]},\n"
                "        'reviewThreads': {'nodes': []},\n"
                "    }}}}))\n"
                "else:\n"
                "    sys.exit(2)\n",
            )
            env = dict(os.environ)
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "pr_readiness_gate.py"),
                    "--repo",
                    "owner/repo",
                    "--pr",
                    "1",
                    "--repo-profile",
                    str(REPO / ".codex/enterprise-state/repo-profile.json"),
                ],
                env=env,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            payload = json.loads(completed.stdout)
            self.assertEqual(payload["high_risk_paths"], [])

    def test_pr_readiness_profile_terms_catch_camel_case_high_risk_paths(self) -> None:
        high_risk_paths = [
            "apps/api/src/socket/ordersSocket.js",
            "apps/api/src/routes/shopifyWebhookRoutes.js",
            "apps/api/src/services/shopifyGraphQLClient.js",
            "apps/api/src/services/paymentLedgerService.js",
            "apps/api/src/services/orderIdentityService.js",
            "apps/api/src/services/invoiceUploadService.js",
            "apps/api/src/services/rexProductSyncService.js",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake_bin = root / "bin"
            fake_bin.mkdir()
            nodes = ",\n".join("{'path': " + repr(path) + "}" for path in high_risk_paths)
            make_executable(
                fake_bin / "gh",
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:3] == ['api', 'graphql']:\n"
                f"    files = [{nodes}]\n"
                "    print(json.dumps({'data': {'repository': {'pullRequest': {\n"
                "        'number': 1,\n"
                "        'isDraft': False,\n"
                "        'headRefOid': 'HEAD123',\n"
                "        'reviewDecision': None,\n"
                "        'mergeStateStatus': 'CLEAN',\n"
                "        'files': {'nodes': files},\n"
                "        'reviewThreads': {'nodes': []},\n"
                "    }}}}))\n"
                "else:\n"
                "    sys.exit(2)\n",
            )
            env = dict(os.environ)
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            completed = run(
                [
                    sys.executable,
                    str(HARNESS_SCRIPTS / "pr_readiness_gate.py"),
                    "--repo",
                    "owner/repo",
                    "--pr",
                    "1",
                    "--repo-profile",
                    str(REPO / ".codex/enterprise-state/repo-profile.json"),
                ],
                env=env,
            )
            self.assertNotEqual(completed.returncode, 0, completed.stdout)
            payload = json.loads(completed.stdout)
            self.assertEqual(sorted(payload["high_risk_paths"]), sorted(high_risk_paths))

    def test_agent_session_accepts_stack_review_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = root / "docs/designs/example-tdd.md"
            write(design, "# TDD\n")
            agent_session = ENTERPRISE_SCRIPTS / "agent_session.py"
            must_run(
                [
                    sys.executable,
                    str(agent_session),
                    "ensure",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-a",
                    "--path-classification",
                    "FULL",
                    "--task-slug",
                    "example",
                ],
                cwd=root,
            )
            must_run(
                [
                    sys.executable,
                    str(agent_session),
                    "record-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-a",
                    "--stage",
                    "brainstorm",
                    "--artifact",
                    "design=docs/designs/example-tdd.md",
                ],
                cwd=root,
            )
            completed = run(
                [
                    sys.executable,
                    str(agent_session),
                    "check-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-a",
                    "--stage",
                    "stack-review",
                ],
                cwd=root,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)

    def test_full_plan_gate_requires_stack_review_and_stack_decisions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = root / "docs/designs/example-tdd.md"
            stack_decisions = root / ".codex/enterprise-state/stack-decisions.json"
            write(design, "# TDD\n")
            write_json(stack_decisions, {"decisions": []})
            agent_session = ENTERPRISE_SCRIPTS / "agent_session.py"
            must_run(
                [
                    sys.executable,
                    str(agent_session),
                    "ensure",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-b",
                    "--path-classification",
                    "FULL",
                    "--task-slug",
                    "example",
                ],
                cwd=root,
            )
            must_run(
                [
                    sys.executable,
                    str(agent_session),
                    "record-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-b",
                    "--stage",
                    "brainstorm",
                    "--artifact",
                    "design=docs/designs/example-tdd.md",
                ],
                cwd=root,
            )
            blocked = run(
                [
                    sys.executable,
                    str(agent_session),
                    "check-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-b",
                    "--stage",
                    "plan",
                ],
                cwd=root,
            )
            self.assertNotEqual(blocked.returncode, 0, blocked.stdout)
            self.assertIn("missing FULL-path upstream stage", blocked.stdout)
            must_run(
                [
                    sys.executable,
                    str(agent_session),
                    "record-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-b",
                    "--stage",
                    "stack-review",
                    "--artifact",
                    "stack_decisions=.codex/enterprise-state/stack-decisions.json",
                ],
                cwd=root,
            )
            allowed = run(
                [
                    sys.executable,
                    str(agent_session),
                    "check-stage",
                    "--repo-root",
                    str(root),
                    "--agent-id",
                    "agent-b",
                    "--stage",
                    "plan",
                ],
                cwd=root,
            )
            self.assertEqual(allowed.returncode, 0, allowed.stdout)

    def test_validate_worker_artifacts_accepts_structured_codex_result(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_git_repo(root)
            head = must_run(["git", "rev-parse", "HEAD"], cwd=root).stdout.strip()
            artifact = root / "worker.out.md"
            write(
                artifact,
                "```json\n"
                + json.dumps(
                    {
                        "enterprise_worker_result": {
                            "worker_id": "builder-1",
                            "runtime": "codex-headless",
                            "model": "gpt-5.4",
                            "worktree": str(root),
                            "head_sha": head,
                            "stage": "build",
                            "status": "PASS",
                            "assigned_ids": ["PC-1"],
                            "commands": [
                                {
                                    "command": "python -m pytest tests/example.test.py",
                                    "status": "PASS",
                                    "receipt_id": "receipt-1",
                                }
                            ],
                            "evidence": "PC-1 passed with receipt-backed command proof.",
                        }
                    }
                )
                + "\n```\n",
            )
            completed = run(
                [
                    sys.executable,
                    str(ENTERPRISE_SCRIPTS / "validate_worker_artifacts.py"),
                    "--artifact",
                    str(artifact),
                    "--repo-root",
                    str(root),
                    "--stage",
                    "build",
                    "--worker-id",
                    "builder-1",
                ]
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertIn('"result": "PASS"', completed.stdout)

    def test_codex_worker_dispatch_dry_run_probes_mcp(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init_git_repo(root)
            fake_bin = root / "bin"
            fake_bin.mkdir()
            fake_codex = fake_bin / "codex"
            make_executable(
                fake_codex,
                "#!/usr/bin/env python3\n"
                "import json, sys\n"
                "if sys.argv[1:4] == ['mcp', 'list', '--json']:\n"
                "    print(json.dumps([\n"
                "      {'name': 'skills-index', 'enabled': True},\n"
                "      {'name': 'vault-index', 'enabled': True},\n"
                "      {'name': 'cortex-engine', 'enabled': True},\n"
                "    ]))\n"
                "else:\n"
                "    print('unexpected codex args: ' + ' '.join(sys.argv[1:]), file=sys.stderr)\n"
                "    sys.exit(2)\n",
            )
            prompt = root / "prompt.md"
            output_dir = root / "dispatch"
            write(prompt, "Do the worker task.\n")
            completed = run(
                [
                    sys.executable,
                    str(ENTERPRISE_SCRIPTS / "codex_worker_dispatch.py"),
                    "--slug",
                    "example",
                    "--stage",
                    "build",
                    "--worker-id",
                    "builder-1",
                    "--prompt-file",
                    str(prompt),
                    "--worktree",
                    str(root),
                    "--output-dir",
                    str(output_dir),
                    "--codex-command",
                    str(fake_codex),
                    "--dry-run",
                ],
                cwd=root,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertTrue((output_dir / "codex-mcp-list.json").is_file())
            dispatch = json.loads((output_dir / "builder-1.dispatch.json").read_text(encoding="utf-8"))
            self.assertEqual(dispatch["status"] if "status" in dispatch else "DRY_RUN", "DRY_RUN")
            self.assertEqual(dispatch["runtime"], "codex-headless")


if __name__ == "__main__":
    unittest.main()
