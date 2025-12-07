.PHONY: install migrate test run clean

install:
	pip install -r requirements.txt

migrate:
	python manage.py makemigrations
	python manage.py migrate

test:
	pytest -v

test-coverage:
	pytest --cov=extraction --cov-report=html --cov-report=term-missing

run:
	python manage.py runserver

run-pipeline:
	python run_pipeline.py

clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
