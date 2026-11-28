# Unit Tests

Covers `validate_catalog_entry`, `parse_catalog_yaml`, `compile_catalog`, `CatalogAuditLedger`, and `run_doctor` in `tests/test_psactl.py`.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
