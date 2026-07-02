# System Monitoring Tool

A system monitoring tool with a sqLite database, FastAPI REST API, and a modern Javascript frontend dashboard.

## Build
setup.py -> metadata, dependencies, entry point
pyproject.toml -> how the project should be built

python3 -m build
-> Looks at pyproject.toml for build and setup.py for how to package
-> Creates dist/ folder with .whl and .tar.gz files


-> installs metric collector, runs on entry point "metrics-collector"

pip show system-metrics-collector
-> Shows Package MetaData

metrics-collector
-> command that runs the collector

rm -rf build dist *.egg-info
-> Clears out old build artifacts

## Tests
- Run all pytest tests
pytest tests/

- Run Django tests
python manage.py test metrics_api.tests

## Coverage
- Run Django tests with coverage
coverage run --source='collector,metrics_api' manage.py test metrics_api.tests

- Run pytest tests with coverage
coverage run --append --source='collector,metrics_api' -m pytest tests/

- Generate combined report
coverage report