
MYPY_FLAGS = --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

MYPY_STRICT = --strict

MAIN = a_maze_ing.py

PKG_MANAGER ?= uv
PYTHON ?= python3.10

PY_VENV ?= venv
UV_VENV ?= .venv

CONFIG_FILE ?= config.txt

VENV_NAME = $(if $(filter uv,$(PKG_MANAGER)),$(UV_VENV),$(PY_VENV))

EXCLUDES = $(VENV_NAME)
MYPY_EXCLUDES = '(^|/)($(VENV_NAME)/)'

RUN = $(if $(filter uv,$(PKG_MANAGER)),uv run,)

ifeq ($(filter $(PKG_MANAGER),uv pip),)
    $(error Invalid package manager. Use uv or pip)
endif

install:
	@if [ "$(PKG_MANAGER)" = "uv" ]; then \
		uv sync; \
	else \
		$(VENV_NAME)/bin/pip install -r requirements.txt; \
	fi

run:
	@if [ "$(PKG_MANAGER)" = "uv" ]; then \
		uv run $(MAIN) $(CONFIG_FILE); \
	else \
		$(VENV_NAME)/bin/python $(MAIN) $(CONFIG_FILE); \
	fi

debug:
	@if [ "$(PKG_MANAGER)" = "uv" ]; then \
		uv run $(PYTHON) -m pdb $(MAIN) $(CONFIG_FILE); \
	else \
		$(VENV_NAME)/bin/python -m pdb $(MAIN) $(CONFIG_FILE); \
	fi

venv:
	@if [ "$(PKG_MANAGER)" = "pip" ]; then \
		$(PYTHON) -m venv $(PY_VENV); \
	else \
		echo "venv is only needed with pip"; \
		exit 1; \
	fi

clean:
	find . -type d \( -name "__pycache__" -o -name ".mypy_cache" -o -name ".pytest_cache" \) -prune -exec rm -rf {} +

lint:
	@$(RUN) flake8 --extend-exclude=$(EXCLUDES) . ; \
	$(RUN) mypy . $(MYPY_FLAGS) --exclude $(MYPY_EXCLUDES)

lint-strict:
	@$(RUN) flake8 --extend-exclude=$(EXCLUDES) . ; \
	$(RUN) mypy . $(MYPY_STRICT) --exclude $(MYPY_EXCLUDES)

.PHONY: install run debug venv clean lint lint-strict

