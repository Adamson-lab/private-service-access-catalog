import argparse
import json
from pathlib import Path
import sys
from typing import Any

from ledger.catalog_chain import CatalogAuditLedger

ALLOWED_MECHANISMS = {
    "aws-privatelink",
    "azure-private-endpoint",
    "gcp-private-service-connect",
}
ALLOWED_ENVIRONMENTS = {"dev", "staging", "prod"}
REQUIRED_KEYS = {
    "service_id",
    "service_name",
    "mechanism",
    "endpoint_port",
    "environment",
    "owner_team",
    "consumer_vpc_ref",
}


def parse_catalog_yaml(text: str) -> dict[str, Any]:
    parsed: dict[str, Any] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        key = k.strip()
        val = v.strip().strip('"').strip("'")
        if val.lower() == "true":
            parsed[key] = True
        elif val.lower() == "false":
            parsed[key] = False
        else:
            try:
                parsed[key] = int(val)
            except ValueError:
                parsed[key] = val
    return parsed


def validate_catalog_entry(entry: dict[str, Any]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    missing = sorted(REQUIRED_KEYS - set(entry.keys()))
    if missing:
        errors.append(f"missing required keys: {', '.join(missing)}")
        return False, errors

    extra = sorted(set(entry.keys()) - REQUIRED_KEYS)
    if extra:
        errors.append(f"unexpected keys: {', '.join(extra)}")

    if len(str(entry["service_id"])) < 3:
        errors.append("service_id must be at least 3 characters")

    if len(str(entry["service_name"])) < 3:
        errors.append("service_name must be at least 3 characters")

    mech = str(entry["mechanism"])
    if mech not in ALLOWED_MECHANISMS:
        errors.append(f"unsupported mechanism: {mech}")

    env_name = str(entry["environment"])
    if env_name not in ALLOWED_ENVIRONMENTS:
        errors.append(f"unsupported environment: {env_name}")

    # Bound TCP ports to valid 1..65535 integers so invalid port numbers never compile.
    port = entry["endpoint_port"]
    if type(port) is not int or port < 1 or port > 65535:
        errors.append("endpoint_port must be an integer between 1 and 65535")

    if len(str(entry["consumer_vpc_ref"])) < 3:
        errors.append("consumer_vpc_ref must be at least 3 characters")

    return (len(errors) == 0), errors


def load_catalog_entries(catalog_dir: Path) -> list[tuple[str, dict[str, Any]]]:
    items: list[tuple[str, dict[str, Any]]] = []
    for p in sorted(catalog_dir.glob("*.yaml")):
        items.append((p.stem, parse_catalog_yaml(p.read_text(encoding="utf-8"))))
    return items


def compile_catalog(root: Path) -> dict[str, Any]:
    catalog_dir = root / "catalog"
    gen_dir = root / "generated"
    ledger = CatalogAuditLedger()
    compiled: list[dict[str, Any]] = []

    for name, entry in load_catalog_entries(catalog_dir):
        ok, errs = validate_catalog_entry(entry)
        if not ok:
            raise ValueError(f"catalog entry {name} invalid: {'; '.join(errs)}")
        mech = entry["mechanism"]
        subdir = {
            "aws-privatelink": "aws-privatelink",
            "azure-private-endpoint": "azure-private-endpoint",
            "gcp-private-service-connect": "gcp-private-service-connect",
        }[mech]
        target_dir = gen_dir / subdir
        target_dir.mkdir(parents=True, exist_ok=True)
        out_path = target_dir / f"{name}.tfvars.json"
        payload = {
            "service_id": entry["service_id"],
            "service_name": entry["service_name"],
            "mechanism": entry["mechanism"],
            "endpoint_port": entry["endpoint_port"],
            "environment": entry["environment"],
            "owner_team": entry["owner_team"],
            "consumer_vpc_ref": entry["consumer_vpc_ref"],
        }
        out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        ev = ledger.append("compiled_service_access", payload)
        compiled.append({
            "name": name,
            "output": str(out_path.relative_to(root)),
            "hash": ev.event_hash,
        })

    chain_ok, _ = ledger.verify()
    return {
        "compiled_count": len(compiled),
        "chain_valid": chain_ok,
        "entries": compiled,
    }


def run_validate(root: Path) -> int:
    items = load_catalog_entries(root / "catalog")
    if not items:
        print("x no YAML entries found in catalog/")
        return 1
    failed = 0
    for name, entry in items:
        ok, errs = validate_catalog_entry(entry)
        if ok:
            print(f"ok {name}: {entry['service_id']} -> {entry['mechanism']} (port={entry['endpoint_port']})")
        else:
            failed += 1
            print(f"x {name}: {'; '.join(errs)}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="psactl")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("compile")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[2]
    if args.cmd == "validate":
        return run_validate(root)
    if args.cmd == "compile":
        try:
            summary = compile_catalog(root)
        except ValueError as exc:
            print(f"x {exc}")
            return 1
        print(json.dumps(summary, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
