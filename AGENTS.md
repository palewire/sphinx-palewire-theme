# Working in this repository

This is a Python Sphinx theme. Use `uv` for all Python commands. Do not add
Pipenv files or use unpinned dependency installs.

## Setup and checks

`make help` lists every command. `make check` runs the fast checks and
`make verify` runs everything CI runs. The individual commands are:

```bash
uv sync --all-groups
uv run pre-commit run --all-files
uv run python -m unittest discover -s tests
uv run sphinx-build -W -b html docs docs/_build/html
uv run sphinx-build -W -b linkcheck docs docs/_build/linkcheck
uv build
```

Update `CHANGELOG.md` for any change a user would notice, and follow
`RELEASING.md` for releases. Never tag or publish without approval.

Run the narrowest relevant check while working, then run all four checks before
opening a pull request. Keep template and CSS changes covered by a rendering
test when practical.

## Change guidelines

- Support Python 3.11 through 3.14.
- Keep the published package free of development files and generated output.
- Keep the `palewire` extension and `sphinx-palewire-theme init` command
  compatible with the documented starter configuration.
- Do not change release or branch-protection settings without documenting why
  in the pull request.
- Do not commit `.venv`, Sphinx output, coverage data, or agent scratch files.
