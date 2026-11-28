# Cross-Cloud Naming and Identifiers

Documents standard naming across `service_id`, `service_name`, `mechanism`, and `consumer_vpc_ref`.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
