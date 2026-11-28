import json
from pathlib import Path
import sys


def run_doctor(root: Path) -> int:
    failures: list[str] = []
    cfg_path = root / "config" / "catalog_defaults.json"
    schema_path = root / "schema" / "service_access.schema.json"
    catalog_dir = root / "catalog"

    if not cfg_path.exists():
        failures.append("x missing config/catalog_defaults.json")
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if cfg.get("max_port") != 65535:
                failures.append("x max_port must equal 65535 in config/catalog_defaults.json")
        except Exception as exc:
            failures.append(f"x invalid json in config/catalog_defaults.json: {exc}")

    if not schema_path.exists():
        failures.append("x missing schema/service_access.schema.json")
    else:
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"x invalid json in schema/service_access.schema.json: {exc}")

    entries = sorted(catalog_dir.glob("*.yaml")) if catalog_dir.exists() else []
    if not entries:
        failures.append("x no YAML files found in catalog/")

    if failures:
        for f in failures:
            print(f)
        return 1

    print(f"ok catalog config, schema, and {len(entries)} service entries verified")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    sys.exit(run_doctor(repo_root))
