VENV    = venv
PYTHON  = $(VENV)/bin/python3
PIP     = $(VENV)/bin/pip
STAMP   = $(VENV)/.installed

.PHONY: install run debug lint build clean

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
	$(VENV)/bin/flake8 . --exclude $(VENV),build,dist,.mypy_cache,.pytest_cache
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

lint-strict: $(STAMP)
	$(VENV)/bin/flake8 . --exclude $(VENV),build,dist,.mypy_cache,.pytest_cache
	$(VENV)/bin/mypy . --strict --exclude $(VENV)

build: $(STAMP)
	rm -rf dist build src/*.egg-info
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .

clean:
	rm -rf $(VENV) $(STAMP)
	rm -rf dist build src/*.egg-info *.whl
	rm -rf .mypy_cache .pytest_cache .flake8
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete