.PHONY: install run debug clean lint build-pkg

VENV = venv
PYTHON = $(VENV)/bin/python3
PIP = $(VENV)/bin/pip

$(VENV):
	python3 -m venv $(VENV)

install: $(VENV)
	$(PIP) install --upgrade pip setuptools wheel build flake8 mypy pytest

run: $(VENV)
	$(PYTHON) a_maze_ing.py config.txt

debug: $(VENV)
	$(PYTHON) -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache build dist src/mazegen.egg-info $(VENV)

lint: $(VENV)
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs src/ a_maze_ing.py

build-pkg: $(VENV)
	$(PYTHON) -m build
