.PHONY: install run debug clean lint build-pkg

# Variabelen voor de virtuele omgeving 
VENV = venv
PYTHON = $(VENV)/bin/python3
PIP = $(VENV)/bin/pip

# Zorgt ervoor dat de venv automatisch wordt aangemaakt als die er nog niet is
$(VENV):
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip setuptools wheel build flake8 mypy pytest
	@if [ -f mlx-2.2/ubuntu/*.whl ]; then $(PIP) install mlx-2.2/ubuntu/*.whl; fi

install: $(VENV)
	$(PIP) install --upgrade pip setuptools wheel build flake8 mypy pytest
	@if [ -f mlx-2.2/ubuntu/*.whl ]; then $(PIP) install mlx-2.2/ubuntu/*.whl; fi

run: $(VENV)
	$(PYTHON) a_maze_ing.py config.txt

debug: $(VENV)
	$(PYTHON) -m pdb a_maze_ing.py config.txt

clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache build dist src/mazegen.egg-info $(VENV)

lint: $(VENV)
	$(VENV)/bin/flake8 src/ a_maze_ing.py
	$(VENV)/bin/mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs src/ a_maze_ing.py

build-pkg: $(VENV)
	$(PYTHON) -m build
