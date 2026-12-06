# AGENTS.md

- **Stack**: Python >=3.9, stdlib only (0 external deps).
- **Layout**: `src/redflag/` (`scanner.py`, `prompt_builder.py`, `cli.py`, `__main__.py`), `tests/test_redflag.py`, `examples/contrato-freelance-trampa.md`.
- **CLI**: `redflag scan <file> [--json] [--fail-above <score>]` | `redflag prompt <file>`.
- **Tests**: `PYTHONPATH=src python -m unittest discover -s tests -v`
- **Rules**: Keep 0 external dependencies; always include a clear legal disclaimer (tool does not replace legal counsel).
