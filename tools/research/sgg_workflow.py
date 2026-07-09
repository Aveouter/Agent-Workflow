#!/usr/bin/env python3
"""State machine for the Codex SGG research workflow.

This tool does not run model evaluation and does not call an LLM by itself.
It gives Codex and human operators a deterministic workflow state, gate checks,
and the exact next agent prompt to run.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


RESEARCH_FILES = {
    "idea": "research/idea.md",
    "hypothesis": "research/hypothesis.md",
    "experiment": "research/experiment_spec.md",
    "implementation": "research/implementation_spec.md",
    "results": "research/results.md",
    "analysis": "research/analysis.md",
    "review": "research/review.md",
    "decision": "research/decision.md",
}

STATE_PATH = Path("research/workflow_state.json")
VALID_GATES = ("hypothesis", "experiment", "implementation")
VALID_GATE_STATUSES = ("pending", "approved", "blocked")


@dataclass(frozen=True)
class Step:
    stage: str
    agent: str
    reason: str
    prompt: str
    blocked: bool = False


def git_root(start: Path) -> Path:
    try:
        result = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise RuntimeError(f"could not resolve git root from {start}") from exc
    return Path(result.stdout.strip())


def read_text(root: Path, rel_path: str) -> str:
    path = root / rel_path
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def load_state(root: Path) -> dict[str, Any]:
    path = root / STATE_PATH
    if not path.is_file():
        return default_state()
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"{path} is invalid JSON: {exc}") from exc
    return apply_decision_overlay(root, normalize_state(state))


def default_state() -> dict[str, Any]:
    return {
        "current_stage": "idea",
        "gates": {
            gate: {
                "status": "pending",
                "approved_by": None,
                "updated_at": None,
                "notes": "",
            }
            for gate in VALID_GATES
        },
        "history": [],
    }


def apply_decision_overlay(root: Path, state: dict[str, Any]) -> dict[str, Any]:
    """Overlay legacy JSON state with the authoritative decision block.

    `research/workflow_state.json` is retained as a diagnostic helper only.
    `research/decision.md` is the gate authority, so this script must not report
    a stale JSON gate over the current Research Lead decision.
    """
    decision = read_text(root, "research/decision.md")
    block = extract_current_decision_block(decision)
    gate = block.get("current_gate")
    status = block.get("status")
    approved_by = block.get("approved_by")
    if gate in VALID_GATES and status:
        state["gates"][gate]["status"] = status
        state["gates"][gate]["approved_by"] = approved_by or None
        state["gates"][gate]["notes"] = (
            "overlaid from research/decision.md Current Decision Block"
        )
    return state


def extract_current_decision_block(text: str) -> dict[str, str]:
    marker = "## Current Decision Block"
    start = text.find(marker)
    if start == -1:
        return {}
    fence_start = text.find("```", start)
    if fence_start == -1:
        return {}
    first_newline = text.find("\n", fence_start)
    fence_end = text.find("```", first_newline + 1)
    if first_newline == -1 or fence_end == -1:
        return {}
    block_text = text[first_newline + 1 : fence_end]
    values: dict[str, str] = {}
    for raw_line in block_text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("-") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values


def normalize_state(state: dict[str, Any]) -> dict[str, Any]:
    normalized = default_state()
    normalized.update({k: v for k, v in state.items() if k != "gates"})
    gates = state.get("gates", {})
    if isinstance(gates, dict):
        for gate in VALID_GATES:
            if isinstance(gates.get(gate), dict):
                normalized["gates"][gate].update(gates[gate])
    history = state.get("history", [])
    normalized["history"] = history if isinstance(history, list) else []
    return normalized


def save_state(root: Path, state: dict[str, Any]) -> None:
    path = root / STATE_PATH
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def has_tbd(text: str) -> bool:
    return "TBD" in text


def file_ready(root: Path, key: str) -> bool:
    text = read_text(root, RESEARCH_FILES[key])
    if key == "decision" and extract_current_decision_block(text):
        return True
    return bool(text.strip()) and not has_tbd(text)


def gate_status(state: dict[str, Any], gate: str) -> str:
    status = state["gates"][gate].get("status", "pending")
    if isinstance(status, str) and status.startswith("approved"):
        return "approved"
    if status not in VALID_GATE_STATUSES:
        return "pending"
    return status


def agent_prompt(agent: str, task: str) -> str:
    return (
        f"请作为 .codex/agents/{agent}.md 运行。\n"
        f"{task}\n"
        "遵守 AGENTS.md 和 reproduction/ 下的复现边界；不要跳过 gate。"
    )


def next_step(root: Path, state: dict[str, Any]) -> Step:
    if not file_ready(root, "idea"):
        return Step(
            stage="idea",
            agent="human_or_research_lead",
            reason="research/idea.md still contains TBD or is missing.",
            prompt=(
                "先填写 research/idea.md：研究动机、创新点、目标 SGG setting、"
                "候选 baseline、预期机制、non-goals 和风险。不要写代码方案。"
            ),
            blocked=True,
        )

    if not file_ready(root, "hypothesis"):
        return Step(
            stage="hypothesis",
            agent="hypothesis_agent",
            reason="idea is ready but hypothesis is incomplete.",
            prompt=agent_prompt(
                "hypothesis_agent",
                "读取 research/idea.md，生成或更新 research/hypothesis.md。"
                "必须包含 SGG problem、failure mode、task setting、predicate band、"
                "metrics、minimum effect size、reject if、expected result、"
                "known confounders 和 failure reasons。不要写实现方案。",
            ),
        )

    hypothesis_gate = gate_status(state, "hypothesis")
    if hypothesis_gate != "approved":
        return gate_step("hypothesis", hypothesis_gate)

    if not file_ready(root, "experiment"):
        return Step(
            stage="experiment_spec",
            agent="experiment_planner",
            reason="hypothesis gate is approved but experiment spec is incomplete.",
            prompt=agent_prompt(
                "experiment_planner",
                "读取 research/hypothesis.md 和 reproduction/ 相关文件，生成或更新 "
                "research/experiment_spec.md。必须包含 baseline、dataset、metrics、"
                "ablation、long-tail analysis、predicate frequency analysis、"
                "expected evidence 和 reviewer precheck requirements。不要写代码。",
            ),
        )

    if not reviewer_precheck_ready(root):
        return Step(
            stage="reviewer_precheck",
            agent="reviewer_agent",
            reason="experiment spec is ready but reviewer precheck is missing or blocked.",
            prompt=agent_prompt(
                "reviewer_agent",
                "对 research/experiment_spec.md 做 precheck before implementation，"
                "更新 research/review.md。明确 Blocking Issues；如果有阻塞问题，"
                "不要允许进入 implementation_spec。",
            ),
        )

    experiment_gate = gate_status(state, "experiment")
    if experiment_gate != "approved":
        return gate_step("experiment", experiment_gate)

    if not file_ready(root, "implementation"):
        return Step(
            stage="implementation_spec",
            agent="research_lead_or_experiment_planner",
            reason="experiment gate is approved but implementation spec is incomplete.",
            prompt=agent_prompt(
                "research_lead",
                "根据 research/experiment_spec.md 和 research/review.md 生成或更新 "
                "research/implementation_spec.md。每个代码改动必须映射到实验需求、"
                "允许文件、禁止副作用和验证方式。不要写代码。",
            ),
        )

    implementation_gate = gate_status(state, "implementation")
    if implementation_gate != "approved":
        return gate_step("implementation", implementation_gate)

    if not file_ready(root, "results"):
        return Step(
            stage="code_or_run",
            agent="coding_agent_then_experiment_runner",
            reason="implementation gate is approved but results are incomplete.",
            prompt=(
                agent_prompt(
                    "coding_agent",
                    "确认 research/decision.md 中 implementation gate 的当前授权范围。"
                    "只根据 research/implementation_spec.md 写代码；"
                    "不能改变 hypothesis、experiment_spec、dataset label、metric 或 evaluator。",
                )
                + "\n\n然后：\n"
                + agent_prompt(
                    "experiment_runner",
                    "根据 research/experiment_spec.md 和 implementation_spec.md 运行实验，"
                    "记录命令、环境、checkpoint、config、split、evaluator、logs、artifacts "
                    "和 metrics 到 research/results.md。",
                )
            ),
        )

    if not file_ready(root, "analysis"):
        return Step(
            stage="analysis",
            agent="result_analyst",
            reason="results are ready but analysis is incomplete.",
            prompt=agent_prompt(
                "result_analyst",
                "读取 research/hypothesis.md、experiment_spec.md 和 results.md，"
                "更新 research/analysis.md。必须根据 minimum effect size 和 reject if "
                "判断 supports / weakly supports / fails / does not test。",
            ),
        )

    if not final_review_ready(root):
        return Step(
            stage="final_review",
            agent="reviewer_agent",
            reason="analysis is ready but final review is missing.",
            prompt=agent_prompt(
                "reviewer_agent",
                "做 final review after analysis，更新 research/review.md。审查创新性、"
                "实验设计、复现性和结论边界。",
            ),
        )

    return Step(
        stage="final_decision",
        agent="research_lead",
        reason="analysis and review are ready; final decision is needed.",
        prompt=agent_prompt(
            "research_lead",
            "根据 research/results.md、analysis.md 和 review.md 更新 "
            "research/decision.md，并决定 continue、revise、defer 或 stop。",
        ),
    )


def gate_step(gate: str, status: str) -> Step:
    blocked = status == "blocked"
    action = "重新修复阻塞问题" if blocked else "检查并批准或阻塞该 gate"
    return Step(
        stage=f"{gate}_gate",
        agent="research_lead",
        reason=f"{gate} gate status is {status}.",
        prompt=agent_prompt(
            "research_lead",
            f"{action}。先更新 research/decision.md；它是唯一权威 gate 记录。"
            "如需同步 legacy diagnostic state，可在 decision.md 更新后运行：\n"
            f"python tools/research/sgg_workflow.py record-gate {gate} "
            "<approved|blocked|pending> --by research_lead --notes \"<evidence or blocker>\"\n"
            "不要让 workflow_state.json 覆盖 research/decision.md。",
        ),
        blocked=blocked,
    )


def reviewer_precheck_ready(root: Path) -> bool:
    text = read_text(root, RESEARCH_FILES["review"]).lower()
    return (
        "precheck before implementation" in text
        and "blocking issues" in text
        and "tbd" not in text
        and "blocking issues / tbd" not in text
    )


def final_review_ready(root: Path) -> bool:
    text = read_text(root, RESEARCH_FILES["review"]).lower()
    return "final review after analysis" in text and "tbd" not in text


def record_gate(root: Path, args: argparse.Namespace) -> None:
    state = load_state(root)
    now = datetime.now(timezone.utc).isoformat()
    state["gates"][args.gate] = {
        "status": args.status,
        "approved_by": args.by if args.status == "approved" else None,
        "updated_at": now,
        "notes": args.notes,
    }
    state["history"].append(
        {
            "event": "gate_status",
            "gate": args.gate,
            "status": args.status,
            "by": args.by,
            "notes": args.notes,
            "timestamp": now,
        }
    )
    state["current_stage"] = next_step(root, state).stage
    save_state(root, state)


def status_payload(root: Path, state: dict[str, Any]) -> dict[str, Any]:
    step = next_step(root, state)
    decision_block = extract_current_decision_block(
        read_text(root, "research/decision.md")
    )
    if decision_block.get("current_gate") and decision_block.get("status"):
        owner = decision_block.get("owner", "research_lead") or "research_lead"
        next_action = decision_block.get("next_action", "follow_current_decision")
        step = Step(
            stage=next_action,
            agent=owner,
            reason=(
                "legacy diagnostic status overlaid from research/decision.md "
                "Current Decision Block"
            ),
            prompt=agent_prompt(
                owner,
                "读取 research/decision.md 的 Current Decision Block，"
                "只执行其中允许的范围；不要使用 workflow_state.json 覆盖该决策。",
            ),
            blocked=False,
        )
    files = {
        key: {
            "path": rel_path,
            "exists": (root / rel_path).is_file(),
            "ready": file_ready(root, key),
        }
        for key, rel_path in RESEARCH_FILES.items()
    }
    return {
        "current_stage": step.stage,
        "next_agent": step.agent,
        "blocked": step.blocked,
        "reason": step.reason,
        "gates": state["gates"],
        "files": files,
        "prompt": step.prompt,
    }


def print_text_status(payload: dict[str, Any]) -> None:
    print(f"Stage: {payload['current_stage']}")
    print(f"Next agent: {payload['next_agent']}")
    print(f"Blocked: {payload['blocked']}")
    print(f"Reason: {payload['reason']}")
    print("\nGates:")
    for gate, info in payload["gates"].items():
        print(f"- {gate}: {info.get('status')} ({info.get('notes') or 'no notes'})")
    print("\nFiles:")
    for key, info in payload["files"].items():
        marker = "ready" if info["ready"] else "incomplete"
        print(f"- {key}: {marker} [{info['path']}]")
    print("\nNext prompt:")
    print(payload["prompt"])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("."),
        help="Repository root, or any path inside the repository",
    )
    subparsers = parser.add_subparsers(dest="command")

    status_parser = subparsers.add_parser("status")
    status_parser.add_argument("--json", action="store_true", help="Print JSON")

    next_parser = subparsers.add_parser("next")
    next_parser.add_argument("--json", action="store_true", help="Print JSON")

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--json", action="store_true", help="Print JSON")

    record_parser = subparsers.add_parser("record-gate")
    record_parser.add_argument("gate", choices=VALID_GATES)
    record_parser.add_argument("status", choices=VALID_GATE_STATUSES)
    record_parser.add_argument("--by", required=True)
    record_parser.add_argument("--notes", default="")

    args = parser.parse_args()
    command = args.command or "status"

    try:
        root = git_root(args.root.resolve())
        if command == "record-gate":
            record_gate(root, args)
            state = load_state(root)
            payload = status_payload(root, state)
            print_text_status(payload)
            return 0

        state = load_state(root)
        payload = status_payload(root, state)
        if getattr(args, "json", False):
            print(json.dumps(payload, indent=2))
        else:
            print_text_status(payload)
        if command == "check":
            return 2 if payload["blocked"] else 0
        return 0
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
