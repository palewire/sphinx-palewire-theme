.DEFAULT_GOAL := help

UV ?= uv
# Set UV_PYTHON to run a target on one Python version, for example UV_PYTHON=3.12.
UV_PYTHON ?=
RUN = $(UV) run --locked $(if $(UV_PYTHON),--python $(UV_PYTHON))

.PHONY: help install check verify diff-check lint format-check format fix type-check workflow-check test docs docs-check linkcheck serve-docs build package-check hooks clean

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*## "}; /^[a-zA-Z0-9_-]+:.*## / {printf "%-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install the locked development dependencies
	$(UV) sync --all-groups --locked $(if $(UV_PYTHON),--python $(UV_PYTHON))

check: diff-check lint format-check type-check workflow-check ## Run the fast checks that change nothing

verify: check test docs-check build package-check ## Run every check that CI runs

diff-check: ## Check the diff for whitespace errors
	git diff --check

lint: ## Check code with Ruff
	$(RUN) ruff check .

format-check: ## Check formatting with Ruff
	$(RUN) ruff format --check .

format: ## Format code with Ruff
	$(RUN) ruff format .

fix: ## Apply Ruff fixes and formatting
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

type-check: ## Check static types with ty
	$(RUN) ty check

workflow-check: ## Audit GitHub Actions workflows with zizmor
	$(RUN) zizmor .github/workflows

test: ## Run the tests (the browser tests need Google Chrome)
	$(RUN) python -m unittest discover -s tests

docs: ## Build the HTML documentation
	$(RUN) sphinx-build -b html docs docs/_build/html

docs-check: ## Build the documentation and fail on warnings
	$(RUN) sphinx-build -W -b html docs docs/_build/html

linkcheck: ## Check external links in the documentation
	$(RUN) sphinx-build -W -b linkcheck docs docs/_build/linkcheck

serve-docs: ## Serve the documentation with live reload
	$(RUN) sphinx-autobuild -b html docs docs/_build/html

build: ## Build the source and wheel files and check them with twine
	rm -rf dist
	$(UV) build --sdist --wheel
	$(UV) run --locked --with twine twine check dist/*

package-check: ## Install the built wheel in a clean environment and build a site with it
	@test -n "$$(ls dist/*.whl 2>/dev/null)" || { echo "Run make build first."; exit 2; }
	@temp_dir=$$(mktemp -d); trap 'rm -rf "$$temp_dir"' EXIT; \
	$(UV) venv --python 3.11 "$$temp_dir/venv" && \
	$(UV) pip install --python "$$temp_dir/venv/bin/python" dist/*.whl && \
	mkdir "$$temp_dir/site" && \
	printf 'html_theme = "palewire"\n' > "$$temp_dir/site/conf.py" && \
	printf 'Package test\n============\n' > "$$temp_dir/site/index.rst" && \
	"$$temp_dir/venv/bin/sphinx-build" -W -b html "$$temp_dir/site" "$$temp_dir/site/_build" && \
	test -f "$$temp_dir/site/_build/_static/palewire.css"

hooks: ## Run all pre-commit hooks (may change files)
	$(RUN) pre-commit run --all-files

clean: ## Remove generated files and caches
	rm -rf build dist docs/_build .ruff_cache .ty
	find . -maxdepth 1 -type d -name "*.egg-info" -prune -exec rm -rf {} +
	find . -path ./.venv -prune -o -type d -name __pycache__ -prune -exec rm -rf {} +
