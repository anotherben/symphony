#!/usr/bin/env python3
import argparse
import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple


DEFAULT_SESSION_ROOT = ".codex/enterprise-state/agent-sessions"
AGENT_ENV_KEYS = (
    "CODEX_ENTERPRISE_AGENT_ID",
    "CODEX_SESSION_ID",
    "OPENAI_SESSION_ID",
    "SESSION_ID",
    "TERM_SESSION_ID",
)
LOCKED_STATUS_PATTERN = re.compile(r"^\*\*Status\*\*:\s*LOCKED\s*$", re.MULTILINE)

STAGE_GATES = {
    "contract": {
        "all_history": ["plan"],
        "artifacts": ["plan"],
    },
    "build": {
        "all_history": ["plan", "contract"],
        "artifacts": ["plan", "contract"],
        "checks": ["contract_locked"],
    },
    "stack-review": {
        "all_history": ["brainstorm"],
        "artifacts": ["design"],
    },
    "plan": {
        "all_history": ["brainstorm"],
        "artifacts": ["design"],
        "full_history": ["stack-review"],
        "full_artifacts": ["stack_decisions"],
    },
    "review": {
        "all_history": ["build", "contract"],
        "artifacts": ["plan", "contract"],
        "checks": ["contract_locked"],
    },
    "forge": {
        "all_history": ["review"],
        "artifacts": ["plan", "contract", "review"],
        "checks": ["contract_locked"],
    },
    "verify": {
        "all_history": ["build", "contract"],
        "artifacts": ["plan", "contract"],
        "checks": ["contract_locked"],
        "quick_history_any": ["review", "forge"],
    },
    "harness": {
        "all_history": ["verify"],
        "artifacts": ["verification"],
    },
    "compound": {
        "all_history": ["verify"],
        "artifacts": ["verification"],
    },
    "pr-review": {},
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sanitize_agent_id(agent_id: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", agent_id).strip("-.")
    if not cleaned:
        raise ValueError("agent id resolved to an empty value")
    return cleaned


def resolve_agent_id(explicit_agent_id: Optional[str]) -> str:
    if explicit_agent_id:
        return explicit_agent_id
    for key in AGENT_ENV_KEYS:
        value = os.environ.get(key)
        if value:
            return value
    return f"agent-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"


def repo_root_from(value: str) -> Path:
    return Path(value).resolve()


def session_root_from(repo_root: Path, value: str) -> Path:
    session_root = Path(value)
    if not session_root.is_absolute():
        session_root = repo_root / session_root
    return session_root.resolve()


def session_path_for(session_root: Path, agent_id: str) -> Path:
    return session_root / f"{sanitize_agent_id(agent_id)}.json"


def load_session(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def write_session(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def default_session(agent_id: str, repo_root: Path) -> dict:
    now = utc_now()
    return {
        "schema_version": 1,
        "agent_id": agent_id,
        "repo_root": str(repo_root),
        "created_at": now,
        "updated_at": now,
        "path_classification": None,
        "task_slug": None,
        "proof_scope_target": None,
        "current_stage": None,
        "artifacts": {},
        "history": [],
    }


def normalize_path(repo_root: Path, raw_path: str) -> str:
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        return candidate.as_posix()
    resolved = candidate.resolve()
    try:
        return resolved.relative_to(repo_root).as_posix()
    except ValueError:
        return str(resolved)


def resolve_artifact_path(repo_root: Path, raw_path: str) -> Path:
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate.resolve()
    return (repo_root / candidate).resolve()


def parse_artifact_pairs(values: List[str], repo_root: Path) -> Dict[str, str]:
    artifacts: Dict[str, str] = {}
    for value in values:
        if "=" not in value:
            raise ValueError(f"artifact must use kind=path form: {value}")
        key, raw_path = value.split("=", 1)
        key = key.strip()
        raw_path = raw_path.strip()
        if not key or not raw_path:
            raise ValueError(f"artifact must use kind=path form: {value}")
        artifacts[key] = normalize_path(repo_root, raw_path)
    return artifacts


def history_stages(session: dict) -> set:
    stages = set()
    for entry in session.get("history", []):
        stage = entry.get("stage")
        if stage:
            stages.add(stage)
    current_stage = session.get("current_stage")
    if current_stage:
        stages.add(current_stage)
    return stages


def file_exists_for_artifact(repo_root: Path, session: dict, artifact_key: str) -> Tuple[bool, Optional[str]]:
    artifact_path = session.get("artifacts", {}).get(artifact_key)
    if not artifact_path:
        return False, None
    resolved = resolve_artifact_path(repo_root, artifact_path)
    return resolved.exists(), artifact_path


def contract_is_locked(repo_root: Path, session: dict) -> bool:
    contract_path = session.get("artifacts", {}).get("contract")
    if not contract_path:
        return False
    resolved = resolve_artifact_path(repo_root, contract_path)
    if not resolved.exists():
        return False
    content = resolved.read_text(encoding="utf-8")
    return bool(LOCKED_STATUS_PATTERN.search(content))


def quick_path_allows_verify_without_review(session: dict) -> bool:
    return session.get("path_classification") == "QUICK"


def ensure_command(args: argparse.Namespace) -> int:
    repo_root = repo_root_from(args.repo_root)
    agent_id = resolve_agent_id(args.agent_id)
    session_root = session_root_from(repo_root, args.session_root)
    session_path = session_path_for(session_root, agent_id)
    session = load_session(session_path) or default_session(agent_id, repo_root)

    if args.path_classification:
        session["path_classification"] = args.path_classification
    if args.task_slug:
        session["task_slug"] = args.task_slug
    if args.proof_scope_target:
        session["proof_scope_target"] = args.proof_scope_target
    session["updated_at"] = utc_now()

    write_session(session_path, session)
    print(
        json.dumps(
            {
                "ok": True,
                "action": "ensure",
                "agent_id": agent_id,
                "session_path": str(session_path),
                "created": len(session.get("history", [])) == 0 and session.get("current_stage") is None,
                "path_classification": session.get("path_classification"),
                "task_slug": session.get("task_slug"),
            },
            indent=2,
        )
    )
    return 0


def record_stage_command(args: argparse.Namespace) -> int:
    repo_root = repo_root_from(args.repo_root)
    agent_id = resolve_agent_id(args.agent_id)
    session_root = session_root_from(repo_root, args.session_root)
    session_path = session_path_for(session_root, agent_id)
    session = load_session(session_path)
    if session is None:
        print(
            json.dumps(
                {
                    "ok": False,
                    "action": "record-stage",
                    "agent_id": agent_id,
                    "session_path": str(session_path),
                    "failures": ["agent session does not exist; run ensure first"],
                },
                indent=2,
            )
        )
        return 1

    artifact_updates = parse_artifact_pairs(args.artifact, repo_root)
    session.setdefault("artifacts", {}).update(artifact_updates)
    session["current_stage"] = args.stage
    session["updated_at"] = utc_now()
    if args.path_classification:
        session["path_classification"] = args.path_classification
    if args.task_slug:
        session["task_slug"] = args.task_slug
    if args.proof_scope_target:
        session["proof_scope_target"] = args.proof_scope_target

    session.setdefault("history", []).append(
        {
            "stage": args.stage,
            "timestamp": utc_now(),
            "artifacts": artifact_updates,
            "note": args.note or "",
        }
    )

    write_session(session_path, session)
    print(
        json.dumps(
            {
                "ok": True,
                "action": "record-stage",
                "agent_id": agent_id,
                "session_path": str(session_path),
                "current_stage": session.get("current_stage"),
                "artifacts": session.get("artifacts", {}),
            },
            indent=2,
        )
    )
    return 0


def check_stage_command(args: argparse.Namespace) -> int:
    repo_root = repo_root_from(args.repo_root)
    agent_id = resolve_agent_id(args.agent_id)
    session_root = session_root_from(repo_root, args.session_root)
    session_path = session_path_for(session_root, agent_id)
    session = load_session(session_path)
    failures: List[str] = []

    if session is None:
        failures.append("agent session does not exist; run ensure first")
    else:
        rules = STAGE_GATES.get(args.stage, {})
        seen_history = history_stages(session)
        for stage in rules.get("all_history", []):
            if stage not in seen_history:
                failures.append(f"missing upstream stage in this agent session: {stage}")

        if session.get("path_classification") == "FULL":
            for stage in rules.get("full_history", []):
                if stage not in seen_history:
                    failures.append(f"missing FULL-path upstream stage in this agent session: {stage}")
            for artifact_key in rules.get("full_artifacts", []):
                exists, stored_path = file_exists_for_artifact(repo_root, session, artifact_key)
                if not stored_path:
                    failures.append(f"missing FULL-path artifact in this agent session: {artifact_key}")
                elif not exists:
                    failures.append(f"FULL-path artifact path does not exist: {artifact_key} -> {stored_path}")

        quick_history_any = rules.get("quick_history_any", [])
        if quick_history_any and not quick_path_allows_verify_without_review(session):
            if not any(stage in seen_history for stage in quick_history_any):
                joined = " or ".join(quick_history_any)
                failures.append(f"missing required upstream stage in this agent session: {joined}")

        for artifact_key in rules.get("artifacts", []):
            exists, stored_path = file_exists_for_artifact(repo_root, session, artifact_key)
            if not stored_path:
                failures.append(f"missing artifact in this agent session: {artifact_key}")
            elif not exists:
                failures.append(f"artifact path does not exist: {artifact_key} -> {stored_path}")

        for check_name in rules.get("checks", []):
            if check_name == "contract_locked" and not contract_is_locked(repo_root, session):
                failures.append("contract is not present and LOCKED for this agent session")

    ok = not failures
    print(
        json.dumps(
            {
                "ok": ok,
                "action": "check-stage",
                "stage": args.stage,
                "agent_id": agent_id,
                "session_path": str(session_path),
                "failures": failures,
            },
            indent=2,
        )
    )
    return 0 if ok else 1


def show_command(args: argparse.Namespace) -> int:
    repo_root = repo_root_from(args.repo_root)
    agent_id = resolve_agent_id(args.agent_id)
    session_root = session_root_from(repo_root, args.session_root)
    session_path = session_path_for(session_root, agent_id)
    session = load_session(session_path)
    if session is None:
        print(
            json.dumps(
                {
                    "ok": False,
                    "action": "show",
                    "agent_id": agent_id,
                    "session_path": str(session_path),
                    "failures": ["agent session does not exist"],
                },
                indent=2,
            )
        )
        return 1
    print(json.dumps(session, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage agent-bound enterprise workflow session state.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common_flags(command_parser: argparse.ArgumentParser) -> None:
        command_parser.add_argument("--repo-root", default=".")
        command_parser.add_argument("--session-root", default=DEFAULT_SESSION_ROOT)
        command_parser.add_argument("--agent-id")

    ensure_parser = subparsers.add_parser("ensure")
    add_common_flags(ensure_parser)
    ensure_parser.add_argument("--path-classification")
    ensure_parser.add_argument("--task-slug")
    ensure_parser.add_argument("--proof-scope-target")
    ensure_parser.set_defaults(func=ensure_command)

    record_parser = subparsers.add_parser("record-stage")
    add_common_flags(record_parser)
    record_parser.add_argument("--stage", required=True)
    record_parser.add_argument("--artifact", action="append", default=[])
    record_parser.add_argument("--path-classification")
    record_parser.add_argument("--task-slug")
    record_parser.add_argument("--proof-scope-target")
    record_parser.add_argument("--note")
    record_parser.set_defaults(func=record_stage_command)

    check_parser = subparsers.add_parser("check-stage")
    add_common_flags(check_parser)
    check_parser.add_argument("--stage", required=True, choices=sorted(STAGE_GATES.keys()))
    check_parser.set_defaults(func=check_stage_command)

    show_parser = subparsers.add_parser("show")
    add_common_flags(show_parser)
    show_parser.set_defaults(func=show_command)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
