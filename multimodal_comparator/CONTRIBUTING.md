# Contributing to Brain AI Models

Thank you for your interest in contributing to Brain AI Models! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contributing Guidelines](#contributing-guidelines)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Pull Request Process](#pull-request-process)
- [Release Process](#release-process)
- [Contact](#contact)

## Code of Conduct

This project is committed to providing a welcoming and inclusive environment for all contributors. By participating, you agree to abide by our Code of Conduct.

### Our Standards

- Be respectful and inclusive
- Use welcoming and inclusive language
- Be collaborative and open to feedback
- Focus on what is best for the community
- Show empathy towards other community members

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Basic knowledge of neuroscience and machine learning
- Familiarity with Python development

### Fork and Clone

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/your-username/brain-ai-models.git
   cd brain-ai-models
   ```

3. Add the upstream repository:
   ```bash
   git remote add upstream https://github.com/original-repo/brain-ai-models.git
   ```

## Development Setup

### 1. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Development Dependencies

```bash
pip install -e ".[dev,docs,full]"
```

### 3. Install Pre-commit Hooks

```bash
pre-commit install
```

### 4. Verify Installation

```bash
python -c "import brain_ai_models; print('Installation successful!')"
```

## Contributing Guidelines

### Types of Contributions

We welcome various types of contributions:

#### 🐛 Bug Reports
- Clear and descriptive bug reports
- Steps to reproduce the issue
- Expected vs actual behavior
- Environment information

#### 💡 Feature Requests
- Clear description of the feature
- Use case and motivation
- Proposed implementation approach
- Impact on existing functionality

#### 📝 Documentation
- API documentation improvements
- Tutorial and example updates
- README enhancements
- Code comments and docstrings

#### 🔧 Code Contributions
- Bug fixes
- New features
- Performance improvements
- Code refactoring

#### 🧪 Testing
- Unit test additions
- Integration test improvements
- Test coverage enhancements
- Performance benchmarks

### Issue Labels

- `bug`: Something isn't working
- `enhancement`: New feature or request
- `documentation`: Improvements to documentation
- `good first issue`: Good for newcomers
- `help wanted`: Extra attention is needed
- `question`: Further information is requested
- `wontfix`: This will not be worked on

## Code Style

### Python Style Guide

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with some modifications:

- Line length: 88 characters (Black formatter default)
- Use type hints for all function parameters and return values
- Use f-strings for string formatting
- Use descriptive variable and function names

### Code Formatting

We use [Black](https://black.readthedocs.io/) for code formatting:

```bash
black brain_ai_models/ tests/ examples/
```

### Import Organization

Use [isort](https://pycqa.github.io/isort/) for import organization:

```bash
isort brain_ai_models/ tests/ examples/
```

### Linting

We use [flake8](https://flake8.pycqa.org/) for linting:

```bash
flake8 brain_ai_models/ tests/ examples/
```

### Type Checking

We use [mypy](http://mypy-lang.org/) for type checking:

```bash
mypy brain_ai_models/
```

## Testing

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=brain_ai_models --cov-report=html

# Run specific test file
pytest tests/test_basic.py -v

# Run tests with specific markers
pytest tests/ -m "slow" -v
```

### Writing Tests

- Write tests for all new functionality
- Use descriptive test names
- Follow the Arrange-Act-Assert pattern
- Use fixtures for common setup
- Mock external dependencies

### Test Structure

```python
def test_function_name():
    """Test description."""
    # Arrange
    input_data = create_test_data()
    
    # Act
    result = function_under_test(input_data)
    
    # Assert
    assert result == expected_output
```

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def function_name(param1: str, param2: int) -> bool:
    """Short description of the function.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When something goes wrong
        
    Example:
        >>> function_name("test", 42)
        True
    """
    pass
```

### API Documentation

- Document all public functions and classes
- Include type hints
- Provide usage examples
- Explain parameters and return values
- Document exceptions

### README Updates

- Update README.md for new features
- Add installation instructions for new dependencies
- Update usage examples
- Document breaking changes

## Pull Request Process

### 1. Create a Feature Branch

```bash
git checkout -b feature/amazing-feature
```

### 2. Make Your Changes

- Write your code following the style guidelines
- Add tests for new functionality
- Update documentation
- Ensure all tests pass

### 3. Commit Your Changes

```bash
git add .
git commit -m "Add amazing feature

- Implement new functionality
- Add comprehensive tests
- Update documentation
- Fix related issues"
```

### 4. Push to Your Fork

```bash
git push origin feature/amazing-feature
```

### 5. Create a Pull Request

- Go to your fork on GitHub
- Click "New Pull Request"
- Select the base branch (usually `main`)
- Fill in the PR template
- Request reviews from maintainers

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] No breaking changes (or documented)

## Related Issues
Closes #123
```

## Review Process

### Code Review Guidelines

- Be constructive and respectful
- Focus on the code, not the person
- Suggest improvements clearly
- Ask questions when something is unclear
- Provide context for suggestions

### Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests are comprehensive
- [ ] Documentation is updated
- [ ] No security vulnerabilities
- [ ] Performance considerations addressed
- [ ] Error handling is appropriate

## Release Process

### Versioning

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Steps

1. Update version in `setup.py`
2. Update `CHANGELOG.md`
3. Create a release branch
4. Run full test suite
5. Update documentation
6. Create git tag
7. Merge to main
8. Publish to PyPI

## Contact

### Getting Help

- **Issues**: Use GitHub issues for bug reports and feature requests
- **Discussions**: Use GitHub Discussions for questions and ideas
- **Email**: brain-ai@research.com (for sensitive matters)

### Maintainers

- **Lead Maintainer**: [Name] (@username)
- **Core Contributors**: [List of core contributors]

### Communication Channels

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Slack/Discord**: [Link to community chat] (if available)

## Recognition

### Contributors

All contributors will be recognized in:

- `CONTRIBUTORS.md` file
- Release notes
- Project documentation
- GitHub contributors page

### Contribution Levels

- **Contributor**: Any contribution
- **Maintainer**: Regular contributions and code reviews
- **Core Maintainer**: Project leadership and major decisions

## Legal

### License

By contributing, you agree that your contributions will be licensed under the MIT License.

### Copyright

You retain copyright to your contributions, but you grant the project a license to use them.

---

Thank you for contributing to Brain AI Models! Your contributions help advance neuroscience research and make brain analysis more accessible to researchers worldwide. 