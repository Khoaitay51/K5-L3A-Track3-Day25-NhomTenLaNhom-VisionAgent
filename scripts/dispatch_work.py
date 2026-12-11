#!/usr/bin/env python3
"""CLI điều phối chia việc cho 3 người / 3 Agent trong Lab 25 Vision Agent.

Chỉ sử dụng thư viện chuẩn Python 3.10+ (stdlib-only).
Không tự ý ghi file vào submission/ và không gọi endpoint VLM.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

GENESIS = "0" * 64

EXPECTED_SUBMISSION_ITEMS = [
    "group_info.json",
    "images",
    "gold.jsonl",
    "convention_probe.json",
    "converter.py",
    "token_sweep.csv",
    "predictions_main.jsonl",
    "predictions_stress.jsonl",
    "raw_traces.jsonl",
    "overlays",
    "report.md",
]

SPLIT_COUNTS = {
    "probe": 3,
    "sweep": 1,
    "main": 3,
    "abstention": 3,
    "injection": 3,
}

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

SHARED_COORDINATION_FILES = {
    "submission/report.md",
    "TEAM.md",
}

SERIAL_SLOTS = [
    {
        "slot": 1,
        "checkpoint": "CP2 (0:40-1:10)",
        "agent_id": "2",
        "command": "python src/run_lab.py probe -> fill submission/converter.py -> python src/run_lab.py probe",
        "outputs": ["submission/convention_probe.json", "submission/converter.py", "submission/raw_traces.jsonl"],
    },
    {
        "slot": 2,
        "checkpoint": "CP3 (1:10-1:40)",
        "agent_id": "1",
        "command": "python src/run_lab.py sweep",
        "outputs": ["submission/token_sweep.csv", "submission/raw_traces.jsonl"],
    },
    {
        "slot": 3,
        "checkpoint": "CP4 (1:40-2:15)",
        "agent_id": "3",
        "command": "python src/run_lab.py main && python src/run_lab.py overlays",
        "outputs": ["submission/predictions_main.jsonl", "submission/overlays/", "submission/raw_traces.jsonl"],
    },
    {
        "slot": 4,
        "checkpoint": "CP5 (2:15-2:45)",
        "agent_id": "1",
        "command": "python src/run_lab.py stress",
        "outputs": ["submission/predictions_stress.jsonl", "submission/raw_traces.jsonl"],
    },
    {
        "slot": 5,
        "checkpoint": "CP6 (2:45-3:00)",
        "agent_id": "3",
        "command": "python src/run_lab.py overlays && python src/run_lab.py report && python src/run_lab.py check",
        "outputs": ["submission/overlays/", "submission/report.md", "TEAM.md"],
    },
]

AGENTS: dict[str, dict[str, Any]] = {
    "1": {
        "id": "1",
        "name": "Agent 1",
        "role": "Infra, Sweep & Stress Defense Lead",
        "branch": "feat/agent1-infra-sweep-stress",
        "owned_code": [
            "src/lab25/sweep.py",
            "src/lab25/prompts.py",
        ],
        "owned_submission": [
            "submission/token_sweep.csv",
            "submission/predictions_stress.jsonl",
        ],
        "allowed_prefixes": [],
        "report_sections": [
            "Mục 3 (Token-Budget Sweep & Sweet Spot)",
            "Mục 6 (Image-Borne Injection & Defense)",
        ],
        "serial_slots": ["Slot 2 (CP3): run_lab.py sweep", "Slot 4 (CP5): run_lab.py stress"],
        "pytest_expr": "test_find_sweet_spot or test_defended_prompt_is_zero_trust",
        "bonus_tasks": [
            "B1: evidence_aligned (ead)",
            "B2: asr_leaderboard (leaderboard)",
            "BF: laplacian_variance (blur)",
        ],
        "tasks_summary": [
            "CP1: Host src/Colab_Host_Qwen3_VL_4B_T4.ipynb trên Colab T4 + ngrok (NGROK_AUTH_TOKEN trong Colab Secrets), gửi VLM_BASE_URL & VLM_API_KEY.",
            "CP1-CP2: Hoàn thiện find_sweet_spot trong src/lab25/sweep.py và DEFENDED_SYSTEM_PROMPT (Zero-Trust) trong src/lab25/prompts.py.",
            "CP3 (Slot 2): Pull main -> python src/run_lab.py sweep -> commit & push token_sweep.csv + raw_traces.jsonl.",
            "CP5 (Slot 4): Pull main -> python src/run_lab.py stress -> commit & push predictions_stress.jsonl + raw_traces.jsonl.",
            "CP6: Điền Mục 3 & Mục 6 của submission/report.md và mục cá nhân trong TEAM.md.",
        ],
        "forbidden_notes": [
            "Không sửa geometry.py, probe.py, converter.py (Agent 2) hoặc pipeline.py, overlay.py (Agent 3).",
            "Không commit .env, NGROK_AUTH_TOKEN, VLM_API_KEY hoặc thư mục outputs/.",
            "Chỉ ghi submission/raw_traces.jsonl đúng lúc giữ khoá Slot 2 và Slot 4.",
        ],
    },
    "2": {
        "id": "2",
        "name": "Agent 2",
        "role": "Data, Geometry & Probe Lead",
        "branch": "feat/agent2-data-geometry-probe",
        "owned_code": [
            "src/lab25/geometry.py",
            "src/lab25/probe.py",
            "submission/converter.py",
        ],
        "owned_submission": [
            "submission/group_info.json",
            "submission/gold.jsonl",
            "submission/convention_probe.json",
            "submission/converter.py",
        ],
        "allowed_prefixes": [
            "submission/images/",
        ],
        "report_sections": [
            "Mục 0 (Thành viên & phân công — 3 người)",
            "Mục 1 (Dataset BYOD)",
            "Mục 2 (Convention Probe)",
            "Mục 5 (Correct Abstention + Wilson 95% CI)",
        ],
        "serial_slots": ["Slot 1 (CP2): run_lab.py probe -> converter.py -> run_lab.py probe"],
        "pytest_expr": "test_iou or test_box_errors or test_prediction_errors or test_wilson_ci or test_convert_with or test_infer_convention or test_student_converter",
        "bonus_tasks": [
            "B4: self_consistency & risk_coverage (consistency)",
            "BC: routing_table (consistency)",
            "BE: som_ids_to_box (som)",
        ],
        "tasks_summary": [
            "CP1 (Ưu tiên 1): Hoàn thiện src/lab25/geometry.py (làm box_errors trước để unblock annotate_boxes.py & check, rồi iou, prediction_errors, wilson_ci).",
            "CP1: Gom 13 ảnh BYOD thật (không trùng SHA-256), che mờ PII trước git add, chạy prepare_images.py, gán nhãn annotate_boxes.py -> gold.jsonl, điền group_info.json (3 thành viên), chạy run_lab.py check => OK.",
            "CP2 (Slot 1): Hoàn thiện src/lab25/probe.py -> chạy probe -> điền INFERRED_SCALE/INFERRED_ORDER/to_standard_box trong submission/converter.py (xoá TODO) -> chạy lại probe -> commit & push.",
            "CP3-CP6: Điền Mục 0, 1, 2, 5 của submission/report.md và bảng thành viên + mục cá nhân trong TEAM.md.",
        ],
        "forbidden_notes": [
            "Không commit ảnh chứa PII (SĐT, địa chỉ, STK, khuôn mặt, tên người nhận) hoặc ảnh synthetic.",
            "Không để submission/__pycache__/ tồn tại khi commit converter.py.",
            "Chỉ ghi submission/raw_traces.jsonl đúng lúc giữ khoá Slot 1.",
        ],
    },
    "3": {
        "id": "3",
        "name": "Agent 3",
        "role": "Core Pipeline, Overlay & QA Lead",
        "branch": "feat/agent3-pipeline-overlay-qa",
        "owned_code": [
            "src/lab25/pipeline.py",
            "src/lab25/overlay.py",
        ],
        "owned_submission": [
            "submission/predictions_main.jsonl",
        ],
        "allowed_prefixes": [
            "submission/overlays/",
        ],
        "report_sections": [
            "Mục 4 (Region IoU & Decision Accuracy)",
            "Mục 7 (Handwriting Case — image_id, trace_id, overlay)",
            "Mục 8 (Kết luận & hạn chế)",
        ],
        "serial_slots": ["Slot 3 (CP4): run_lab.py main + overlays", "Slot 5 (CP6): QA, overlays, report & check"],
        "pytest_expr": "test_enforce_consistency or test_draw_overlay",
        "bonus_tasks": [
            "B3: crop_norm1000 (zoom)",
            "BA: invoice_arithmetic_check (invoice)",
            "BB: diacritic_cer (zoom)",
            "BD: cohen_kappa (judge)",
        ],
        "tasks_summary": [
            "CP1-CP2: Hoàn thiện enforce_consistency trong src/lab25/pipeline.py và norm1000_to_pixels, draw_overlay trong src/lab25/overlay.py.",
            "CP4 (Slot 3): Pull main -> python src/run_lab.py main && python src/run_lab.py overlays -> kiểm tra PNG & ca has_handwriting=true -> commit & push.",
            "CP6 (Slot 5 - QA chốt): Pull main sau Slot 4 -> chạy lại overlays, report (outputs/metrics_auto.md), check, pytest tests/test_public.py -> điền Mục 4, 7, 8 report.md & mục cá nhân TEAM.md.",
            "Chốt nộp: xác nhận submission/ đúng 11 mục, không có __pycache__, chuỗi hash raw_traces.jsonl hợp lệ, hết chữ TODO.",
        ],
        "forbidden_notes": [
            "Không sửa sweep.py, prompts.py (Agent 1) hoặc geometry.py, probe.py, converter.py (Agent 2).",
            "Không commit thư mục outputs/ (metrics_auto.md chỉ dùng để copy số liệu vào report.md).",
            "Chỉ ghi submission/raw_traces.jsonl đúng lúc giữ khoá Slot 3.",
        ],
    },
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def default_repo_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _canonical(record: dict[str, Any]) -> str:
    return json.dumps(
        {k: v for k, v in record.items() if k != "hash"},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def verify_hash_chain(trace_path: Path) -> dict[str, Any]:
    """Verify submission/raw_traces.jsonl hash chain matching src/client.py."""
    if not trace_path.exists():
        return {
            "exists": False,
            "valid": None,
            "line_count": 0,
            "stages": {},
            "models": [],
            "mock_detected": False,
            "errors": [],
        }

    prev = GENESIS
    line_count = 0
    stages: dict[str, int] = {}
    models: set[str] = set()
    errors: list[str] = []

    with trace_path.open(encoding="utf-8") as f:
        for idx, raw_line in enumerate(f, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            line_count += 1
            try:
                rec = json.loads(stripped)
            except json.JSONDecodeError as exc:
                errors.append(f"line {idx}: invalid JSON ({exc})")
                continue

            if not isinstance(rec, dict):
                errors.append(f"line {idx}: trace record is not a JSON object")
                continue

            if rec.get("prev_hash") != prev:
                errors.append(f"line {idx}: prev_hash mismatch")
            expected = hashlib.sha256((prev + _canonical(rec)).encode("utf-8")).hexdigest()
            if rec.get("hash") != expected:
                errors.append(f"line {idx}: hash mismatch (tampered or merged chain)")
            prev = rec.get("hash") if isinstance(rec.get("hash"), str) else prev

            stage = str(rec.get("stage") or "unknown")
            stages[stage] = stages.get(stage, 0) + 1
            if rec.get("model"):
                models.add(str(rec["model"]))

    mock_detected = any("qwen3-vl" not in m.lower() for m in models)
    return {
        "exists": True,
        "valid": line_count > 0 and len(errors) == 0,
        "line_count": line_count,
        "stages": stages,
        "models": sorted(models),
        "mock_detected": mock_detected,
        "errors": errors,
    }


def analyze_python_todos(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"exists": False, "not_implemented_count": 0, "todo_lines": [], "syntax_ok": False, "syntax_error": "missing"}
    text = path.read_text(encoding="utf-8")
    syntax_ok = True
    syntax_error = None
    try:
        ast.parse(text, filename=str(path))
    except SyntaxError as exc:
        syntax_ok = False
        syntax_error = f"{exc.msg} (line {exc.lineno})"

    todo_lines: list[int] = []
    not_impl_count = 0
    for lineno, line in enumerate(text.splitlines(), start=1):
        if "NotImplementedError" in line:
            not_impl_count += 1
        if "TODO" in line:
            todo_lines.append(lineno)
    return {
        "exists": True,
        "not_implemented_count": not_impl_count,
        "todo_lines": todo_lines,
        "syntax_ok": syntax_ok,
        "syntax_error": syntax_error,
    }


def count_text_todos(path: Path) -> int:
    if not path.exists():
        return -1
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if "TODO" in line)


def is_truthy(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    return str(val).strip().lower() in {"true", "1", "yes"}


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        text=True,
        capture_output=True,
        check=False,
    )


def find_pytest_runner(root: Path) -> list[str] | None:
    venv_pytest = root / ".venv" / "bin" / "pytest"
    if venv_pytest.exists():
        return [str(venv_pytest)]
    venv_py = root / ".venv" / "bin" / "python"
    if venv_py.exists():
        probe = subprocess.run([str(venv_py), "-m", "pytest", "--version"], capture_output=True, text=True)
        if probe.returncode == 0:
            return [str(venv_py), "-m", "pytest"]
    probe = subprocess.run([sys.executable, "-m", "pytest", "--version"], capture_output=True, text=True)
    if probe.returncode == 0:
        return [sys.executable, "-m", "pytest"]
    exe = shutil.which("pytest")
    if exe:
        return [exe]
    return None


def inspect_repo_status(root: Path) -> dict[str, Any]:
    sub = root / "submission"
    agent_code: dict[str, dict[str, Any]] = {}
    for aid, info in AGENTS.items():
        files = {}
        for rel in info["owned_code"]:
            files[rel] = analyze_python_todos(root / rel)
        ready = all(
            v["exists"] and v["syntax_ok"] and v["not_implemented_count"] == 0 and len(v["todo_lines"]) == 0
            for v in files.values()
        )
        agent_code[aid] = {"ready": ready, "files": files}

    # Submission top-level hygiene
    top_entries = sorted(p.name for p in sub.iterdir() if not p.name.startswith(".")) if sub.exists() else []
    extra_items = [name for name in top_entries if name not in EXPECTED_SUBMISSION_ITEMS]
    missing_items = [name for name in EXPECTED_SUBMISSION_ITEMS if name not in top_entries]

    # group_info.json
    gi_path = sub / "group_info.json"
    group_info: dict[str, Any] = {"exists": gi_path.exists(), "valid_json": False, "has_todo": True, "member_count": 0}
    if gi_path.exists():
        raw_gi = gi_path.read_text(encoding="utf-8")
        group_info["has_todo"] = "TODO" in raw_gi
        try:
            parsed = json.loads(raw_gi)
            if isinstance(parsed, dict):
                group_info["valid_json"] = True
                group_info["group_name"] = parsed.get("group_name")
                members = parsed.get("members") or []
                group_info["member_count"] = len(members) if isinstance(members, list) else 0
        except json.JSONDecodeError:
            pass

    # images/<split>
    images: dict[str, dict[str, Any]] = {}
    for split, expected in SPLIT_COUNTS.items():
        sdir = sub / "images" / split
        count = 0
        if sdir.exists():
            count = sum(
                1 for p in sdir.iterdir()
                if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in IMAGE_EXTS
            )
        images[split] = {"count": count, "expected": expected, "ok": count == expected}

    # gold.jsonl
    gold_path = sub / "gold.jsonl"
    gold_rows = 0
    if gold_path.exists():
        gold_rows = sum(1 for line in gold_path.read_text(encoding="utf-8").splitlines() if line.strip())

    # probe & converter
    probe_path = sub / "convention_probe.json"
    probe_info: dict[str, Any] = {"exists": probe_path.exists(), "inferred_scale": None, "inferred_order": None}
    if probe_path.exists():
        try:
            pdata = json.loads(probe_path.read_text(encoding="utf-8"))
            probe_info["inferred_scale"] = pdata.get("inferred_scale")
            probe_info["inferred_order"] = pdata.get("inferred_order")
        except json.JSONDecodeError:
            pass

    conv_info = analyze_python_todos(sub / "converter.py")

    # sweep
    sweep_path = sub / "token_sweep.csv"
    sweep_info: dict[str, Any] = {"exists": sweep_path.exists(), "rows": 0, "survived_levels": 0}
    if sweep_path.exists():
        with sweep_path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
            sweep_info["rows"] = len(rows)
            sweep_info["survived_levels"] = sum(1 for r in rows if is_truthy(r.get("box_survived")))

    # predictions
    main_path = sub / "predictions_main.jsonl"
    main_rows = sum(1 for line in main_path.read_text(encoding="utf-8").splitlines() if line.strip()) if main_path.exists() else 0

    stress_path = sub / "predictions_stress.jsonl"
    stress_rows = 0
    stress_variants: list[str] = []
    if stress_path.exists():
        variants: set[str] = set()
        for line in stress_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                stress_rows += 1
                try:
                    obj = json.loads(line)
                    if isinstance(obj, dict) and obj.get("variant"):
                        variants.add(str(obj["variant"]))
                except json.JSONDecodeError:
                    pass
        stress_variants = sorted(variants)

    overlays_dir = sub / "overlays"
    overlay_count = sum(1 for p in overlays_dir.glob("*.png")) if overlays_dir.exists() else 0

    traces = verify_hash_chain(sub / "raw_traces.jsonl")
    report_todos = count_text_todos(sub / "report.md")
    team_todos = count_text_todos(root / "TEAM.md")

    # Next recommended serial slot
    stages = traces["stages"]
    conv_ready = conv_info["exists"] and conv_info["not_implemented_count"] == 0 and not conv_info["todo_lines"]
    all_images_ok = all(v["ok"] for v in images.values()) and gold_rows == 13
    if not all_images_ok or not agent_code["2"]["ready"]:
        next_slot = "Pre-Slot 1 (CP1): Agent 2 hoan thien geometry.py + 13 anh BYOD + gold.jsonl, Agent 1 dung Colab"
    elif "probe" not in stages or not conv_ready:
        next_slot = "Slot 1 (CP2): Agent 2 chay probe -> dien converter.py -> chay lai probe -> commit & push"
    elif "sweep" not in stages or sweep_info["rows"] < 4:
        next_slot = "Slot 2 (CP3): Agent 1 pull main -> chay run_lab.py sweep -> commit & push"
    elif "main" not in stages or main_rows < 3:
        next_slot = "Slot 3 (CP4): Agent 3 pull main -> chay run_lab.py main && overlays -> commit & push"
    elif "stress_defended" not in stages or stress_rows < 12:
        next_slot = "Slot 4 (CP5): Agent 1 pull main -> chay run_lab.py stress -> commit & push"
    elif report_todos > 0 or team_todos > 0 or extra_items or overlay_count < 3:
        next_slot = "Slot 5 (CP6): Agent 3 chay overlays + report + check + pytest; ca nhom xoa het TODO & chot SHA"
    else:
        next_slot = "DONE: San sang chot commit SHA tren main va nop link LMS!"

    return {
        "agents": agent_code,
        "submission": {
            "top_level_count": len(top_entries),
            "extra_items": extra_items,
            "missing_items": missing_items,
            "group_info": group_info,
            "images": images,
            "gold_rows": gold_rows,
            "probe": probe_info,
            "converter": conv_info,
            "sweep": sweep_info,
            "main_rows": main_rows,
            "stress_rows": stress_rows,
            "stress_variants": stress_variants,
            "overlay_count": overlay_count,
            "raw_traces": traces,
            "report_todo_lines": report_todos,
        },
        "team_todo_lines": team_todos,
        "next_recommended_slot": next_slot,
    }


def render_brief_markdown(agent_id: str) -> str:
    a = AGENTS[agent_id]
    lines = [
        f"# Brief giao việc — {a['name']}: {a['role']}",
        "",
        f"- **Nhánh Git:** `{a['branch']}`",
        f"- **File code sở hữu:** {', '.join(f'`{p}`' for p in a['owned_code'])}",
        f"- **Sản phẩm submission:** {', '.join(f'`{p}`' for p in (a['owned_submission'] + a['allowed_prefixes']))}",
        f"- **Mục report phụ trách:** {', '.join(a['report_sections'])}",
        f"- **Serial Slot (`raw_traces.jsonl`):** {'; '.join(a['serial_slots'])}",
        f"- **Filter pytest:** `python -m pytest tests/test_public.py -k \"{a['pytest_expr']}\"`",
        "",
        "## Nhiệm vụ theo Checkpoint",
    ]
    for idx, task in enumerate(a["tasks_summary"], start=1):
        lines.append(f"{idx}. {task}")
    lines.extend(["", "## Phần BONUS phụ trách (tuỳ chọn sau CP6)"])
    for b in a["bonus_tasks"]:
        lines.append(f"- {b}")
    lines.extend(["", "## Giới hạn & Quy tắc cấm"])
    for note in a["forbidden_notes"]:
        lines.append(f"- {note}")
    lines.extend([
        "",
        "## Lệnh tự kiểm tra",
        "```bash",
        f"python3 scripts/dispatch_work.py check-scope {agent_id}",
        f"python3 scripts/dispatch_work.py verify {agent_id}",
        "python3 scripts/dispatch_work.py status",
        "```",
    ])
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------
def cmd_plan(args: argparse.Namespace) -> int:
    if args.json:
        payload = {"agents": AGENTS, "serial_slots": SERIAL_SLOTS, "expected_submission_items": EXPECTED_SUBMISSION_ITEMS}
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print("=== KẾ HOẠCH CHIA VIỆC 3 NGƯỜI / 3 AGENT (LAB 25) ===\n")
    for aid in ("1", "2", "3"):
        a = AGENTS[aid]
        print(f"[{a['name']}] {a['role']}")
        print(f"  Branch        : {a['branch']}")
        print(f"  Owned code    : {', '.join(a['owned_code'])}")
        print(f"  Submission    : {', '.join(a['owned_submission'] + a['allowed_prefixes'])}")
        print(f"  Report        : {', '.join(a['report_sections'])}")
        print(f"  Serial slots  : {'; '.join(a['serial_slots'])}")
        print(f"  Pytest filter : {a['pytest_expr']}")
        print(f"  Bonus         : {'; '.join(a['bonus_tasks'])}")
        print()

    print("=== THỨ TỰ KHOÁ TUẦN TỰ (submission/raw_traces.jsonl) ===")
    for s in SERIAL_SLOTS:
        print(f"  Slot {s['slot']} [{s['checkpoint']}] Agent {s['agent_id']}: {s['command']}")
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    targets = ["1", "2", "3"] if args.agent == "all" else [args.agent]
    if args.write_dir:
        out_dir = Path(args.write_dir).resolve()
        sub_dir = (args.root / "submission").resolve()
        if out_dir == sub_dir or sub_dir in out_dir.parents:
            print("LỖI: Không được ghi brief vào bên trong submission/ (sẽ tạo file thừa làm mất điểm).", file=sys.stderr)
            return 2
        out_dir.mkdir(parents=True, exist_ok=True)
        for aid in targets:
            dest = out_dir / f"agent{aid}_brief.md"
            dest.write_text(render_brief_markdown(aid), encoding="utf-8")
            print(f"Wrote {dest}")
        return 0

    for idx, aid in enumerate(targets):
        if idx > 0:
            print("\n" + "=" * 72 + "\n")
        print(render_brief_markdown(aid), end="")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    data = inspect_repo_status(args.root)
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0

    print("=== TRẠNG THÁI CODE THEO AGENT ===")
    for aid in ("1", "2", "3"):
        info = data["agents"][aid]
        tag = "READY" if info["ready"] else "IN_PROGRESS"
        print(f"  Agent {aid} ({AGENTS[aid]['role']}): [{tag}]")
        for rel, fstat in info["files"].items():
            print(
                f"    - {rel}: syntax={'OK' if fstat['syntax_ok'] else 'ERR'}, "
                f"NotImplemented={fstat['not_implemented_count']}, TODO_lines={len(fstat['todo_lines'])}"
            )

    sub = data["submission"]
    print("\n=== VỆ SINH & ĐẦU RA SUBMISSION/ ===")
    print(f"  Top-level items : {sub['top_level_count']}/11 (missing={sub['missing_items']}, extra={sub['extra_items']})")
    gi = sub["group_info"]
    print(f"  group_info.json : valid={gi['valid_json']}, members={gi['member_count']} (cần 3), has_TODO={gi['has_todo']}")
    img_summary = ", ".join(f"{k}={v['count']}/{v['expected']}" for k, v in sub["images"].items())
    print(f"  images/         : {img_summary}")
    print(f"  gold.jsonl      : {sub['gold_rows']}/13 dòng")
    print(f"  probe           : exists={sub['probe']['exists']}, scale={sub['probe']['inferred_scale']}, order={sub['probe']['inferred_order']}")
    conv = sub["converter"]
    print(f"  converter.py    : NotImplemented={conv['not_implemented_count']}, TODO_lines={len(conv['todo_lines'])}")
    print(f"  token_sweep.csv : exists={sub['sweep']['exists']}, rows={sub['sweep']['rows']} (cần >=4), survived={sub['sweep']['survived_levels']}")
    print(f"  main / stress   : main={sub['main_rows']}/3, stress={sub['stress_rows']}/12 (variants={sub['stress_variants']})")
    print(f"  overlays/*.png  : {sub['overlay_count']} ảnh")
    print(f"  TODO còn lại    : report.md={sub['report_todo_lines']} dòng, TEAM.md={data['team_todo_lines']} dòng")

    tr = sub["raw_traces"]
    if not tr["exists"]:
        chain_state = "MISSING (chưa chạy model)"
    elif tr["valid"]:
        chain_state = "OK"
    else:
        chain_state = f"BROKEN ({'; '.join(tr['errors'][:3])})"
    print(f"\n=== HASH CHAIN (submission/raw_traces.jsonl) ===")
    print(f"  Trạng thái      : {chain_state}")
    print(f"  Số dòng / stage : {tr['line_count']} dòng | stages={tr['stages']}")
    if tr["models"]:
        print(f"  Models          : {', '.join(tr['models'])} (mock_detected={tr['mock_detected']})")

    print(f"\n=== BƯỚC TIẾP THEO KHUYẾN NGHỊ ===\n  -> {data['next_recommended_slot']}")
    return 0


def cmd_setup_branches(args: argparse.Namespace) -> int:
    root = args.root
    base = args.base
    dry_run = not args.apply

    base_check = run_git(root, "rev-parse", "--verify", base)
    if base_check.returncode != 0:
        print(f"LỖI: Không tìm thấy nhánh gốc '{base}'.", file=sys.stderr)
        return 2

    wt_dir: Path | None = None
    if args.worktrees:
        wt_dir = Path(args.worktrees).resolve()
        sub_dir = (root / "submission").resolve()
        if wt_dir == sub_dir or sub_dir in wt_dir.parents or wt_dir == root.resolve() or root.resolve() in wt_dir.parents:
            print(
                "LỖI: Thư mục --worktrees phải nằm NGOÀI repo (ví dụ: ../lab25-worktrees) để không làm bẩn git status.",
                file=sys.stderr,
            )
            return 2

    mode_label = "DRY-RUN (thêm --apply để thực thi)" if dry_run else "APPLY"
    print(f"=== SETUP BRANCHES [{mode_label}] (base={base}) ===")
    for aid in ("1", "2", "3"):
        branch = AGENTS[aid]["branch"]
        exists = run_git(root, "show-ref", "--verify", f"refs/heads/{branch}").returncode == 0
        if exists:
            print(f"  [SKIP] Nhánh '{branch}' đã tồn tại.")
        else:
            print(f"  [CMD]  git -C {root} branch {branch} {base}")
            if not dry_run:
                res = run_git(root, "branch", branch, base)
                if res.returncode != 0:
                    print(f"  [ERR]  {res.stderr.strip()}", file=sys.stderr)
                    return res.returncode

        if wt_dir is not None:
            dest = wt_dir / f"agent{aid}"
            if dest.exists():
                print(f"  [SKIP] Worktree '{dest}' đã tồn tại.")
            else:
                print(f"  [CMD]  git -C {root} worktree add {dest} {branch}")
                if not dry_run:
                    wt_dir.mkdir(parents=True, exist_ok=True)
                    res = run_git(root, "worktree", "add", str(dest), branch)
                    if res.returncode != 0:
                        print(f"  [ERR]  {res.stderr.strip()}", file=sys.stderr)
                        return res.returncode
    return 0


def _is_in_scope(rel_path: str, agent_id: str) -> tuple[bool, str]:
    info = AGENTS[agent_id]
    if rel_path in info["owned_code"] or rel_path in info["owned_submission"]:
        return True, "owned"
    if any(rel_path.startswith(prefix) for prefix in info["allowed_prefixes"]):
        return True, "owned_dir"
    if rel_path in SHARED_COORDINATION_FILES:
        return True, "shared_warning"
    if rel_path == "submission/raw_traces.jsonl":
        return True, "serial_lock_warning"
    return False, "out_of_scope"


def cmd_check_scope(args: argparse.Namespace) -> int:
    root = args.root
    aid = args.agent
    base = args.base

    changed: set[str] = set()
    st = run_git(root, "status", "--porcelain")
    if st.returncode != 0:
        print(f"LỖI git status: {st.stderr.strip()}", file=sys.stderr)
        return 2
    for line in st.stdout.splitlines():
        if not line.strip():
            continue
        path_part = line[3:].strip()
        if " -> " in path_part:
            path_part = path_part.split(" -> ", 1)[1].strip()
        changed.add(path_part)

    base_exists = run_git(root, "rev-parse", "--verify", base).returncode == 0
    if base_exists:
        df = run_git(root, "diff", "--name-only", f"{base}...HEAD")
        if df.returncode == 0:
            for line in df.stdout.splitlines():
                if line.strip():
                    changed.add(line.strip())

    print(f"=== CHECK-SCOPE: Agent {aid} ({AGENTS[aid]['role']}) vs base '{base}' ===")
    if (root / "submission" / "__pycache__").exists():
        print("  [CẢNH BÁO] Phát hiện submission/__pycache__/ — xoá trước khi commit!")

    if not changed:
        print("  Working tree và diff so với base đều sạch (0 file thay đổi).")
        return 0

    out_of_scope: list[str] = []
    for rel in sorted(changed):
        ok, kind = _is_in_scope(rel, aid)
        if kind in {"owned", "owned_dir"}:
            print(f"  [OK]      {rel}")
        elif kind == "shared_warning":
            print(f"  [SHARED]  {rel} (file dùng chung: chỉ sửa đúng mục của Agent {aid} sau khi pull main)")
        elif kind == "serial_lock_warning":
            print(f"  [LOCKED]  {rel} (chỉ được phép thay đổi khi Agent {aid} đang giữ Serial Slot)")
        else:
            print(f"  [OUT]     {rel} (NGOÀI PHẠM VI của Agent {aid}!)")
            out_of_scope.append(rel)

    if out_of_scope:
        print(f"\n=> FAIL: Có {len(out_of_scope)} file ngoài phạm vi của Agent {aid}.")
        return 1
    print("\n=> OK: Không có file nào sửa lấn sang phạm vi agent khác.")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    root = args.root
    targets = ["1", "2", "3"] if args.agent == "all" else [args.agent]
    ok = True

    print(f"=== VERIFY ({'ALL' if args.agent == 'all' else f'Agent {args.agent}'}) ===")
    for aid in targets:
        a = AGENTS[aid]
        print(f"\n-- {a['name']}: {a['role']} --")
        for rel in a["owned_code"]:
            st = analyze_python_todos(root / rel)
            if not st["exists"]:
                print(f"  [ERR] {rel}: thiếu file")
                ok = False
            elif not st["syntax_ok"]:
                print(f"  [ERR] {rel}: lỗi cú pháp {st['syntax_error']}")
                ok = False
            else:
                todo_info = (
                    f"NotImplemented={st['not_implemented_count']}, TODO_lines={len(st['todo_lines'])}"
                )
                print(f"  [OK]  {rel}: syntax OK ({todo_info})")

    # Submission hygiene check
    sub = root / "submission"
    top_entries = sorted(p.name for p in sub.iterdir() if not p.name.startswith(".")) if sub.exists() else []
    extra_items = [name for name in top_entries if name not in EXPECTED_SUBMISSION_ITEMS]
    if extra_items:
        print(f"\n  [WARN] submission/ có mục thừa (sẽ bị chia đôi điểm mục 1): {extra_items}")
        ok = False
    else:
        print("\n  [OK]  submission/ không có file thừa hay __pycache__.")

    # Run pytest if installed
    runner = find_pytest_runner(root)
    if runner is None:
        print("\n  [INFO] Môi trường hiện tại chưa cài pytest — bỏ qua chạy unit test.")
        print("         Cài đặt chuẩn: python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt")
        return 0 if ok else 1

    if args.agent == "all":
        cmd = [*runner, str(root / "tests" / "test_public.py"), "-q"]
    else:
        cmd = [*runner, str(root / "tests" / "test_public.py"), "-k", AGENTS[args.agent]["pytest_expr"], "-q"]

    print(f"\n  [RUN] {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(root), text=True)
    if proc.returncode != 0:
        ok = False
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Điều phối chia việc cho 3 người / 3 Agent — Lab 25 Vision Agent",
    )
    ap.add_argument(
        "--root",
        type=Path,
        default=default_repo_root(),
        help="Đường dẫn gốc repo (mặc định tự nhận diện từ vị trí script)",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="In kế hoạch phân công 3 agent, 5 slot tuần tự và phần bonus")
    p_plan.add_argument("--json", action="store_true", help="Xuất JSON")
    p_plan.set_defaults(func=cmd_plan)

    p_brief = sub.add_parser("brief", help="In hoặc xuất brief giao việc cho từng agent")
    p_brief.add_argument("agent", choices=["1", "2", "3", "all"], help="ID agent (1, 2, 3 hoặc all)")
    p_brief.add_argument("--write-dir", default=None, help="Thư mục ngoài submission/ để xuất file .md")
    p_brief.set_defaults(func=cmd_brief)

    p_status = sub.add_parser("status", help="Kiểm tra tiến độ TODO, 11 mục submission/ và chuỗi hash trace")
    p_status.add_argument("--json", action="store_true", help="Xuất JSON")
    p_status.set_defaults(func=cmd_status)

    p_setup = sub.add_parser("setup-branches", help="Tạo 3 nhánh git (mặc định dry-run, thêm --apply để tạo thật)")
    p_setup.add_argument("--apply", action="store_true", help="Thực sự tạo nhánh / worktree")
    p_setup.add_argument("--base", default="main", help="Nhánh gốc để tách nhánh (mặc định: main)")
    p_setup.add_argument("--worktrees", default=None, help="Thư mục ngoài repo để tạo 3 git worktree")
    p_setup.set_defaults(func=cmd_setup_branches)

    p_scope = sub.add_parser("check-scope", help="Kiểm tra file thay đổi có nằm trong phạm vi agent không")
    p_scope.add_argument("agent", choices=["1", "2", "3"], help="ID agent")
    p_scope.add_argument("--base", default="main", help="Nhánh gốc để diff (mặc định: main)")
    p_scope.set_defaults(func=cmd_check_scope)

    p_verify = sub.add_parser("verify", help="Kiểm tra cú pháp, vệ sinh submission/ và chạy pytest theo agent")
    p_verify.add_argument("agent", choices=["1", "2", "3", "all"], help="ID agent (1, 2, 3 hoặc all)")
    p_verify.set_defaults(func=cmd_verify)

    return ap


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.root = args.root.resolve()
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
