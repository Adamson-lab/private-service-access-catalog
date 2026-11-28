# Running Evidence Checks

Using `python3 scripts/collect_evidence.py` to record validation, compilation, and test exit codes in `evidence/latest-catalog-run.json`.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
