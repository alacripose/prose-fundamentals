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
import os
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


def debian_rows(inventory) -> list[dict]:
    """Read each Debian register over `debian_view._ssh`, then gate the exact bytes."""
    sys.path.insert(0, "F:/Documents/popit-shell")
    try:
        import debian_view
    except Exception as error:  # the carrier is absent; name the failure, never skip it
        return [{"name": item.get("name"), "root": item.get("root"), "state": "refused",
                 "code": "debian-register-unread",
                 "detail": f"debian_view unavailable: {type(error).__name__}: {error}"[:300],
                 "findings": None, "prose_strings": 0}
                for item in inventory.get("debian") or []]
    out, work = [], ROOT / "debian-copy"
    work.mkdir(parents=True, exist_ok=True)
    for item in inventory.get("debian") or []:
        name, root = item.get("name"), item.get("root")
        remote = f"{root}/AGENTS.md"
        head = debian_view._ssh(f"wc -lc {remote}; sha256sum {remote}")
        if head.returncode != 0:
            out.append({"name": name, "root": root, "state": "refused",
                        "code": "debian-register-unread",
                        "detail": (head.stderr or head.stdout or "")[-300:],
                        "findings": None, "prose_strings": 0})
            continue
        host_digest = (head.stdout or "").split()[-2] if head.stdout else ""
        body = debian_view._ssh(f"cat {remote}", binary=True)
        if body.returncode != 0 or not body.stdout:
            out.append({"name": name, "root": root, "state": "refused",
                        "code": "debian-register-unread",
                        "detail": (body.stderr or "empty read")[-300:],
                        "findings": None, "prose_strings": 0})
            continue
        local = work / str(name) / "AGENTS.md"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_bytes(body.stdout)
        digest = hashlib.sha256(body.stdout).hexdigest()
        hits, seen = module.scan([local])
        out.append({"name": name, "root": root, "path": remote,
                    "state": "pass" if not hits else "refused",
                    "code": "" if not hits else "prose-refused",
                    "findings": len(hits), "prose_strings": seen,
                    "sha256": digest, "host_sha256": host_digest,
                    "sha256_matches": digest == host_digest,
                    "lines": body.stdout.decode("utf-8", errors="replace").count("\n"),
                    "bytes": len(body.stdout)})
    shutil.rmtree(work, ignore_errors=True)
    return out


def main() -> int:
    inventory = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
    rows = []
    for project in inventory.get("projects") or []:
        root = resolve(project.get("root") or "")
        if not os.path.isdir(root):
            # The legacy rows name a C: path that no longer exists; their roster_root
            # names the same project on D:. Fall back to it and report the row as read.
            root = resolve(project.get("roster_root") or root)
        row = module.scan_project(root, 1)
        row["name"] = project.get("name")
        rows.append(row)
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5}", flush=True)
    office = module.scan_project(OFFICE, 1)
    office["name"] = "systems_orchestration_manager"
    rows.append(office)
    gate_row = module.scan_project(ROOT, 1)
    gate_row["name"] = "prose-fundamentals"
    debian = debian_rows(inventory)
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
        "debian_refused": [row["name"] for row in debian if row.get("state") != "pass"],
    }
    OUTPUT.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5}")
    for row in debian:
        print(f"{row['name']:<28} {row['state']:<9} strings={row['prose_strings']:>5} "
              f"findings={row['findings']:>5} sha256_match={row.get('sha256_matches')}")
    print(f"desktop={len(rows)} findings={body['findings']} counts={counts}")
    print(f"debian={len(debian)} refused={len(debian)}")
    print(f"receipt={OUTPUT}")
    return 0 if not body["refused"] and not debian else 1


if __name__ == "__main__":
    raise SystemExit(main())
