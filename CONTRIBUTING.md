# Contributing

1. Add or update YAML entries under `catalog/*.yaml`.
2. Run `PYTHONPATH=src python3 -m psactl.cli validate` and `PYTHONPATH=src python3 -m psactl.cli compile`.
3. Run `python3 -m unittest discover -s tests -p "test_*.py" -v` before opening a pull request.
