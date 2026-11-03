VENV    = venv
PYTHON  = $(VENV)/bin/python3
PIP     = $(VENV)/bin/pip
STAMP   = $(VENV)/.installed
EXCL    = $(VENV),build,dist,.mypy_cache,.pytest_cache,*.egg-info
MYPY_EX = ^(venv|build|dist)/

.PHONY: install run debug lint lint-strict clean

$(VENV):
	python3 -m venv $(VENV)

$(STAMP): $(VENV) pyproject.toml
	$(PIP) install --upgrade pip setuptools wheel build flake8 mypy pytest
	$(PIP) install -e .
	touch $(STAMP)

install: $(STAMP)

run: $(STAMP)
	$(PYTHON) a_maze_ing.py config.txt

debug: $(STAMP)
	$(PYTHON) -m pdb a_maze_ing.py config.txt

lint: $(STAMP)
	$(VENV)/bin/flake8 . --exclude $(EXCL)
	$(VENV)/bin/mypy . --exclude '$(MYPY_EX)' --warn-return-any \
		--warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs

lint-strict: $(STAMP)
	$(VENV)/bin/flake8 . --exclude $(EXCL)
	$(VENV)/bin/mypy . --strict --exclude '$(MYPY_EX)'

clean:
	rm -rf $(VENV)
	rm -rf dist build src/*.egg-info *.egg-info
	rm -rf .mypy_cache .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete