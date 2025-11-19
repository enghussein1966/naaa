# Makefile for Brain AI Models
# ===========================

.PHONY: help install install-dev test clean docs build publish

# Default target
help:
	@echo "Brain AI Models - Available Commands:"
	@echo ""
	@echo "  install      - Install the package in development mode"
	@echo "  install-dev  - Install with development dependencies"
	@echo "  test         - Run all tests"
	@echo "  test-cov     - Run tests with coverage"
	@echo "  lint         - Run linting checks"
	@echo "  format       - Format code with black"
	@echo "  docs         - Build documentation"
	@echo "  clean        - Clean build artifacts"
	@echo "  build        - Build distribution packages"
	@echo "  publish      - Publish to PyPI (requires authentication)"

# Installation
install:
	pip install -e .

install-dev:
	pip install -e ".[dev,docs,full]"

# Testing
test:
	python -m pytest tests/ -v

test-cov:
	python -m pytest tests/ --cov=brain_ai_models --cov-report=html --cov-report=term

# Code quality
lint:
	flake8 brain_ai_models/ tests/ examples/
	mypy brain_ai_models/

format:
	black brain_ai_models/ tests/ examples/

# Documentation
docs:
	cd docs && make html

# Cleaning
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Building
build: clean
	python setup.py sdist bdist_wheel

# Publishing (use with caution)
publish: build
	twine upload dist/*

# Development workflow
dev-setup: install-dev
	@echo "Development environment setup complete!"

# Quick test
quick-test:
	python tests/test_basic.py

# Run examples
run-examples:
	python examples/basic_usage.py

# Check dependencies
check-deps:
	pip check

# Update dependencies
update-deps:
	pip install --upgrade -r requirements.txt

# Security check
security-check:
	bandit -r brain_ai_models/

# Performance test
perf-test:
	python -m pytest tests/ -m "perf" -v

# Integration test
integration-test:
	python -m pytest tests/ -m "integration" -v

# All checks
all-checks: lint test-cov security-check
	@echo "All checks completed!"

# Docker commands
docker-build:
	docker build -t brain-ai-models .

docker-run:
	docker run -it brain-ai-models

# Jupyter notebook
notebook:
	jupyter notebook notebooks/

# Environment setup
setup-env:
	python -m venv venv
	@echo "Virtual environment created. Activate it with:"
	@echo "  source venv/bin/activate  # Linux/Mac"
	@echo "  venv\\Scripts\\activate     # Windows"

# Data download (placeholder)
download-data:
	@echo "Downloading sample data..."
	# Add data download commands here
	@echo "Data download complete!"

# Model training example
train-example:
	python examples/train_model.py

# Prediction example
predict-example:
	python examples/predict.py

# Analysis example
analyze-example:
	python examples/analyze_data.py

# Help for specific tasks
help-eeg:
	@echo "EEG Analysis Commands:"
	@echo "  python examples/eeg_analysis.py"
	@echo "  python examples/seizure_detection.py"

help-fmri:
	@echo "fMRI Analysis Commands:"
	@echo "  python examples/fmri_analysis.py"
	@echo "  python examples/brain_segmentation.py"

help-disease:
	@echo "Disease Prediction Commands:"
	@echo "  python examples/alzheimer_prediction.py"
	@echo "  python examples/parkinson_classification.py"

# Development shortcuts
dev: install-dev
	@echo "Development environment ready!"

test-all: test-cov lint security-check
	@echo "All tests and checks completed!"

# CI/CD commands
ci-install:
	pip install -r requirements.txt
	pip install -e ".[dev]"

ci-test:
	python -m pytest tests/ --cov=brain_ai_models --cov-report=xml

ci-lint:
	flake8 brain_ai_models/ tests/ examples/
	mypy brain_ai_models/

# Release commands
release-patch:
	bumpversion patch
	git push --tags
	git push

release-minor:
	bumpversion minor
	git push --tags
	git push

release-major:
	bumpversion major
	git push --tags
	git push 