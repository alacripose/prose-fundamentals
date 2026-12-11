"""Run the gate of record over every desktop root and the three Debian registers.

The roster is `inventory.json` (55 projects). This office is the 56th desktop root. The gate
repository itself is reported beside the roster, not inside the 56. A Debian register that
cannot be read is a failure row, never a skip.

    python tools/sweep.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OFFICE = pathlib.Path("F:/Documents/systems_orchestration_manager")
GATE = ROOT / "tools" / "family_prose_gate.py"
OUTPUT = ROOT / "sweep.json"

spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def resolve(root: str) -> str:
    return (str(root or "").replace("<drive-F>", "F:")
            .replace("<home>", "C:/Users/ala")
            .replace("<legacy-home>", "D:/Users/alacrity")
            .replace("\\", "/"))


def carrier_state() -> dict:
    """Try the family carrier. An absent carrier is a named failure, not a skip."""
    call = shutil.which("popit-call")
    view = importlib.util.find_spec("debian_view")
    if call is None and view is None:
        return {"state": "refused", "code": "debian-register-unread",
                "detail": "popit-call absent and debian_view absent on this host"}
    return {"state": "refused", "code": "debian-register-unread",
            "detail": f"carrier seen (popit-call={bool(call)}, debian_view={bool(view)}) "
                      "but no ticketed read was made"}


def main() -> int:
    inventory = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
    rows = []
    for project in inventory.get("projects") or []:
        row = module.scan_project(resolve(project.get("root") or ""), 1)
        row["name"] = project.get("name")
        rows.append(row)
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5}", flush=True)
    office = module.scan_project(OFFICE, 1)
    office["name"] = "systems_orchestration_manager"
    rows.append(office)
    gate_row = module.scan_project(ROOT, 1)
    gate_row["name"] = "prose-fundamentals"
    carrier = carrier_state()
    debian = []
    for item in inventory.get("debian") or []:
        debian.append({"name": item.get("name"), "root": item.get("root"),
                       "state": "refused", "code": carrier["code"],
                       "detail": carrier["detail"], "findings": None, "prose_strings": 0})
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    body = {
        "schema": "prose-fundamentals.sweep/1",
        "gate": {"path": str(GATE),
                 "sha256": hashlib.sha256(GATE.read_bytes()).hexdigest()},
        "desktop_total": len(rows),
        "desktop": rows,
        "gate_repository": gate_row,
        "debian_total": len(debian),
        "debian": debian,
        "counts": counts,
        "findings": sum(int(row.get("findings") or 0) for row in rows),
        "refused": [row["name"] for row in rows if row["state"] != "pass"],
        "debian_refused": [row["name"] for row in debian],
    }
    OUTPUT.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5}")
    for row in debian:
        print(f"{row['name']:<28} refused   {row['code']} {row['detail']}")
    print(f"desktop={len(rows)} findings={body['findings']} counts={counts}")
    print(f"debian={len(debian)} refused={len(debian)}")
    print(f"receipt={OUTPUT}")
    return 0 if not body["refused"] and not debian else 1


if __name__ == "__main__":
    raise SystemExit(main())
