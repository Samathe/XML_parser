venv:
	python -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

lint:
	ruff check src tests
	black --check src tests

fmt:
	black src tests
	ruff check --fix src tests

test:
	pytest -q

app:
	streamlit run src/ecbfx/app.py



