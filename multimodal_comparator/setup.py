#!/usr/bin/env python3
"""
Setup script for Brain AI Models package.
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

# Get version
def get_version():
    version_file = os.path.join("brain_ai_models", "__init__.py")
    with open(version_file, "r", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("__version__"):
                return line.split("=")[1].strip().strip('"').strip("'")
    return "1.0.0"

setup(
    name="brain-ai-models",
    version=get_version(),
    author="Brain AI Research Team",
    author_email="brain-ai@research.com",
    description="A comprehensive package for brain analysis using artificial intelligence",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/brain-ai-models",
    project_urls={
        "Bug Reports": "https://github.com/your-username/brain-ai-models/issues",
        "Source": "https://github.com/your-username/brain-ai-models",
        "Documentation": "https://brain-ai-models.readthedocs.io/",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Healthcare Industry",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: Medical Science Apps.",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
        "Operating System :: POSIX :: Linux",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: MacOS",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.2.0",
            "pytest-cov>=2.12.0",
            "flake8>=3.9.0",
            "black>=21.7.0",
            "isort>=5.9.0",
            "mypy>=0.910",
            "pre-commit>=2.15.0",
        ],
        "docs": [
            "sphinx>=4.0.0",
            "sphinx-rtd-theme>=0.5.0",
            "sphinx-autodoc-typehints>=1.12.0",
            "myst-parser>=0.15.0",
        ],
        "full": [
            "transformers>=4.11.0",
            "timm>=0.4.0",
            "albumentations>=1.0.0",
            "wandb>=0.12.0",
            "tensorboard>=2.7.0",
            "cupy-cuda11x>=9.0.0",
        ],
        "gpu": [
            "cupy-cuda11x>=9.0.0",
            "cupy-cuda12x>=9.0.0",
        ],
    },
    include_package_data=True,
    package_data={
        "brain_ai_models": [
            "*.py",
            "common/*.py",
            "feature_extraction/*.py",
            "eeg_classifier/*.py",
            "fmri_segmenter/*.py",
            "disease_predictor/*.py",
        ],
    },
    entry_points={
        "console_scripts": [
            "brain-ai-train=brain_ai_models.cli:train",
            "brain-ai-predict=brain_ai_models.cli:predict",
            "brain-ai-analyze=brain_ai_models.cli:analyze",
        ],
    },
    keywords=[
        "brain",
        "neuroscience",
        "eeg",
        "fmri",
        "mri",
        "deep-learning",
        "machine-learning",
        "artificial-intelligence",
        "medical-imaging",
        "signal-processing",
        "alzheimer",
        "parkinson",
        "epilepsy",
        "neurology",
        "neuroimaging",
        "brain-computer-interface",
        "bci",
    ],
    zip_safe=False,
    platforms=["any"],
    license="MIT",
    maintainer="Brain AI Research Team",
    maintainer_email="brain-ai@research.com",
    provides=["brain_ai_models"],
    requires_python=">=3.8",
) 