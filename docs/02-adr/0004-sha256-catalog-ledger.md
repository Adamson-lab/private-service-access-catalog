# ADR 0004: SHA-256 Catalog Audit Ledger

Chains each compilation event in `ledger/catalog_chain.py` using SHA-256 digests.

## Reference

- Catalog entries live in `catalog/*.yaml` and follow `schema/service_access.schema.json`.
- Defaults live in `config/catalog_defaults.json`.
- Run `PYTHONPATH=src python3 -m psactl.cli validate` and `python3 -m unittest discover -s tests -p "test_*.py" -v` after edits.
