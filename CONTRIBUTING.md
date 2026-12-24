# Contributing

Clone the repository and move into the directory. Install the locked
development dependencies (in a new worktree, `make bootstrap` also links the
agent skills):

```sh
make bootstrap
```

Install pre-commit to run quick automatic fixes against your work:

```sh
uv run pre-commit install
```

Run the fast checks that change nothing:

```sh
make check
```

Run everything CI runs before you open a pull request:

```sh
make verify
```

Run `make help` to see every command.

The layout tests in `tests/test_browser.py` open the theme in Google Chrome. They
are skipped if Chrome is not installed.

## Releasing

Follow the [release checklist](RELEASING.md). Add a line to the `Unreleased`
section of `CHANGELOG.md` for any change a user of the theme would notice.
