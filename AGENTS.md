# Working in this repository

This is a Python Sphinx theme. Use `uv` for all Python commands. Do not add
Pipenv files or use unpinned dependency installs.

## Setup and checks

Run `make bootstrap` once in each new checkout or worktree. It installs the
locked dependencies and links `.claude/skills` to `.github/skills`. It is safe
to run again. `make help` lists every command. `make check` runs the fast checks
and `make verify` runs everything CI runs. The individual commands are:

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

## Docstrings

Write Google-style docstrings for every function, including private ones. List
every argument, say what is returned or raised, and add an `Examples` section.
Use short type hints (`list`, `X | None`).

## Lint and type suppressions

`make check` includes `make suppression-check`. It lists every `# noqa`,
`# ty: ignore[...]` and `# type: ignore` comment in the Python files and
compares the list with `scripts/suppression_baseline.json`. It fails when a
suppression is new, or when the baseline lists one that is gone. It never
writes the baseline.

Never add a suppression just to make a check pass. Fix the code first. If one
is truly needed, name the rule and write the reason after it, for example
`# noqa: S603 - fixed argument list`. To remove entries after cleaning up, run
`uv run python scripts/check_suppression_inventory.py --write-baseline`. To
approve a new one, get a reviewer to agree, then add `--allow-growth` and commit
the baseline in the same pull request.

## Agent skills

Skills are short instruction files an assistant loads for a particular job.
They live in `.github/skills/<name>/SKILL.md` and start with front matter that
holds `name` (the same as the folder name) and `description`. This repository
ships `code-review` and `work-safely`. The Validate agent skills workflow runs
`gh skill publish .github/skills --dry-run`, which publishes nothing.

## Worktrees and parallel agents

Start new work from the remote copy of `main`. Fetch first, branch from
`origin/main` (never from a stale local `main`), then bootstrap the worktree:

```sh
git fetch origin main
git worktree add -b my-branch ../sphinx-palewire-theme-my-branch origin/main
cd ../sphinx-palewire-theme-my-branch
make bootstrap
```

- Edit only the current checkout. Never modify the primary checkout or sibling
  worktrees.
- Do not run `git stash`, `git reset`, `git clean`, or `git checkout -- .` in a
  checkout another session may use. The stash list is shared by every worktree.
  To set work aside, make a temporary WIP commit on your own branch.
- Give each agent its own worktree and a list of files it may change.
- Never hand-edit lock files that a tool generates; use `uv lock`.
- After a pull request merges, remove its worktree and local branch.
  `make prune-worktrees` lists what is safe to remove; add `ARGS=--apply` to
  remove those. Never delete a worktree with uncommitted or unpushed work.

If your shell sets `UV_ENV_FILE=.env` but a fresh worktree has no `.env`, plain
`uv run` stops with "No environment file found". The `make` targets handle
this. Never create or copy a `.env` just to silence the error.
