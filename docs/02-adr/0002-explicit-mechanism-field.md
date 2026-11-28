# ADR 0002: Explicit Mechanism Identifier

Uses `aws-privatelink`, `azure-private-endpoint`, and `gcp-private-service-connect` explicitly instead of generic tags.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
