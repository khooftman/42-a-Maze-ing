VENV    = venv
PYTHON  = $(VENV)/bin/python3
PIP     = $(VENV)/bin/pip
STAMP   = $(VENV)/.installed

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
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs \
		--check-untyped-defs

build: $(STAMP)
	rm -rf dist build src/*.egg-info
	$(PYTHON) -m build
	cp dist/mazegen-*.whl .