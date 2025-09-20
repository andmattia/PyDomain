# PyDomain Framework - Dependency Compatibility Guide

## Overview

This guide explains how PyDomain prevents asyncpg and other dependency compatibility issues that commonly occur with new Python versions.

## The Problem

The asyncpg library (and similar packages) use C extensions that depend on Python's C API. When new Python versions change the C API, these packages need updates to remain compatible. Common issues include:

- **asyncpg 0.29.0** fails to build on **Python 3.13** due to `_PyLong_AsByteArray` signature changes
- **pydantic** may have performance issues or incompatibilities with newer Python versions
- Other C-extension packages face similar problems

## PyDomain's Solution

### 1. Compatibility Matrix (`compatibility_matrix.yml`)

Defines version constraints for each Python version:

```yaml
dependencies:
  asyncpg:
    "3.13": ">=0.30.0"  # Python 3.13+ requires asyncpg 0.30.0+
    reason: "C API changes in Python 3.13 require asyncpg 0.30.0+"
```

### 2. Smart Dependency Management

**Poetry (`pyproject.toml`)**:
```toml
asyncpg = {version = "^0.29.0", markers = "python_version < '3.13'"}
asyncpg313 = {version = "^0.30.0", markers = "python_version >= '3.13'"}
```

**pip (`requirements.txt`)**:
```txt
asyncpg>=0.29.0,<0.30.0; python_version < "3.13"
asyncpg>=0.30.0; python_version >= "3.13"
```

### 3. Automated Compatibility Checks

- `scripts/check_compatibility.py` - Validates current setup
- `scripts/install_deps.py` - Smart installer that selects correct versions
- GitHub Actions workflow for continuous compatibility testing

### 4. Project Templates

All new PyDomain projects include:
- Pre-configured dependency constraints
- Compatibility check scripts
- CI/CD pipelines with multi-version testing

## Usage

### For New Projects

```bash
# Use PyDomain CLI (when available)
pydomain new my-project

# Or copy from template
cp -r templates/project_template/ my-project/
cd my-project/
python scripts/setup.py
```

### For Existing Projects

1. **Add compatibility matrix**:
   ```bash
   curl -O https://raw.githubusercontent.com/your-org/PyDomain/main/compatibility_matrix.yml
   ```

2. **Update dependency constraints**:
   ```bash
   # For requirements.txt projects
   curl -O https://raw.githubusercontent.com/your-org/PyDomain/main/templates/project_template/requirements.txt.template

   # For Poetry projects
   curl -O https://raw.githubusercontent.com/your-org/PyDomain/main/templates/project_template/pyproject.toml.template
   ```

3. **Add compatibility tools**:
   ```bash
   mkdir -p scripts/
   curl -o scripts/check_compatibility.py https://raw.githubusercontent.com/your-org/PyDomain/main/scripts/check_compatibility.py
   curl -o scripts/install_deps.py https://raw.githubusercontent.com/your-org/PyDomain/main/scripts/install_deps.py
   chmod +x scripts/*.py
   ```

### Manual Compatibility Check

```bash
# Check current environment
python scripts/check_compatibility.py

# Smart installation
python scripts/install_deps.py
```

## Supported Python Versions

| Python | Status | asyncpg | pydantic | Notes |
|--------|---------|---------|----------|-------|
| 3.9    | ✅ Full | >=0.29.0 | >=2.5.0 | Minimum supported |
| 3.10   | ✅ Full | >=0.29.0 | >=2.5.0 | Recommended |
| 3.11   | ✅ Full | >=0.29.0 | >=2.5.0 | Recommended |
| 3.12   | ✅ Full | >=0.29.0 | >=2.5.0 | Latest stable |
| 3.13   | ✅ Full | >=0.30.0 | >=2.8.0 | C API changes |

## Adding New Packages

When adding packages with potential compatibility issues:

1. **Update compatibility matrix**:
   ```yaml
   dependencies:
     new_package:
       "3.13": ">=2.0.0"
       reason: "Description of compatibility requirement"
   ```

2. **Add version constraints**:
   ```toml
   new_package = {version = "^1.0.0", markers = "python_version < '3.13'"}
   new_package313 = {version = "^2.0.0", markers = "python_version >= '3.13'"}
   ```

3. **Test across Python versions**:
   ```bash
   # Use tox or GitHub Actions to test multiple Python versions
   ```

## Continuous Integration

The framework includes GitHub Actions workflows that:

- Test all supported Python versions
- Verify dependency compatibility
- Detect new incompatibilities with pre-release packages
- Run security audits

## Troubleshooting

### Common Issues

1. **Build failures on new Python versions**
   - Check `compatibility_matrix.yml` for known issues
   - Run `python scripts/check_compatibility.py`
   - Update to compatible package versions

2. **Import errors after Python upgrade**
   - Recreate virtual environment
   - Run `python scripts/install_deps.py`

3. **CI/CD failures on specific Python versions**
   - Review compatibility matrix
   - Update version constraints
   - Test locally with problematic Python version

### Getting Help

- Check [compatibility_matrix.yml](compatibility_matrix.yml) for known issues
- Run compatibility checker for diagnostic info
- Open issue with full error output and Python version

## Contributing

When contributing to PyDomain:

1. Test changes against all supported Python versions
2. Update compatibility matrix for new dependencies
3. Add compatibility constraints to templates
4. Update documentation

This system ensures PyDomain projects remain compatible across Python versions and prevents the asyncpg/Python 3.13 issue from recurring.