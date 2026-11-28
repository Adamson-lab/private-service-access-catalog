# Doctor Script Checks

Documents `scripts/doctor.py` checks on `config/catalog_defaults.json`, `schema/service_access.schema.json`, and `catalog/*.yaml`.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
