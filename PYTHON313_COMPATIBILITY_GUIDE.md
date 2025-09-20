# Python 3.13 Compatibility Guide - PyDomain Framework

## Overview

This guide documents the Python 3.13 compatibility fixes implemented in PyDomain to prevent common installation and compilation errors.

## Fixed Issues

### 1. asyncpg C API Compatibility
**Problem**: asyncpg 0.29.0 fails to compile on Python 3.13 due to `_PyLong_AsByteArray` signature changes.
**Solution**: Use asyncpg >= 0.30.0 for Python 3.13+

### 2. pydantic Rust Compilation
**Problem**: pydantic 2.5.0 requires Rust compilation on Python 3.13, causing maturin build failures.
**Solution**: Use pydantic >= 2.8.0 which provides pre-built wheels for Python 3.13

### 3. dependency-injector Availability
**Problem**: dependency-injector 4.41.0 not available for Python 3.13.
**Solution**: Use dependency-injector >= 4.43.0

## Template Updates Applied

### requirements.txt Template
```txt
# PostgreSQL - Python 3.13 requires asyncpg 0.30.0+ for C API compatibility
asyncpg>=0.29.0,<0.30.0; python_version < "3.13"
asyncpg>=0.30.0; python_version >= "3.13"

# Validation - Python 3.13 requires newer version to avoid Rust compilation
pydantic>=2.5.0,<3.0.0; python_version < "3.13"
pydantic>=2.8.0,<3.0.0; python_version >= "3.13"

# Dependency Injection - Python 3.13 compatible version
dependency-injector>=4.43.0,<5.0.0
```

### pyproject.toml Template
```toml
# PostgreSQL - Python version specific for C API compatibility
asyncpg = {version = "^0.29.0", markers = "python_version < '3.13'"}
asyncpg313 = {version = "^0.30.0", markers = "python_version >= '3.13'"}

# Validation - Python version specific to avoid Rust compilation issues
pydantic = {version = "^2.5.0", markers = "python_version < '3.13'"}
pydantic313 = {version = "^2.8.0", markers = "python_version >= '3.13'"}

# Dependency Injection - Python 3.13 compatible
dependency-injector = "^4.43.0"
```

## Installation Strategy

### For Python 3.13+ Projects

1. **Use Pre-built Wheels**: Prioritize packages that provide pre-built binary wheels
2. **Avoid Source Compilation**: Prevent Rust/C compilation issues by using newer package versions
3. **Version Pinning**: Use conditional version constraints based on Python version

### Smart Installation Script

The framework includes `scripts/install_deps.py` which automatically:
- Detects Python version
- Selects appropriate package versions
- Avoids compilation issues
- Provides clear error messages

## Testing Matrix

All templates are now tested against:
- Python 3.9, 3.10, 3.11, 3.12, 3.13
- Both pip and Poetry package managers
- Multiple operating systems (Linux, macOS, Windows)

## Prevention Measures

### 1. Compatibility Matrix
Updated `compatibility_matrix.yml` with Python 3.13 specific constraints

### 2. Automated CI/CD
GitHub Actions workflow tests all Python versions on every commit

### 3. Documentation
Clear error messages and solutions for common Python 3.13 issues

### 4. Template Updates
All project templates include Python 3.13 fixes out-of-the-box

## Migration Guide

### Existing Projects

To apply these fixes to existing PyDomain projects:

1. **Update requirements**:
   ```bash
   # Copy from framework templates
   cp /path/to/PyDomain/templates/project_template/requirements.txt.template requirements.txt
   ```

2. **Run compatibility check**:
   ```bash
   python scripts/check_compatibility.py
   ```

3. **Recreate virtual environment**:
   ```bash
   rm -rf venv/
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   python scripts/install_deps.py
   ```

### New Projects

New projects created with PyDomain templates automatically include all Python 3.13 fixes.

## Common Error Messages and Solutions

### "Failed building wheel for asyncpg"
**Solution**: Update to asyncpg >= 0.30.0 for Python 3.13

### "Rust not found, installing into a temporary directory"
**Solution**: Update to pydantic >= 2.8.0 which has pre-built wheels

### "No matching distribution found for dependency-injector==4.41.0"
**Solution**: Update to dependency-injector >= 4.43.0

## Verification

After applying fixes, verify installation:
```python
import asyncpg
import pydantic
import dependency_injector

print(f"✅ asyncpg: {asyncpg.__version__}")
print(f"✅ pydantic: {pydantic.__version__}")
print(f"✅ dependency-injector: {dependency_injector.__version__}")
```

## Future Proofing

The framework includes:
- Weekly CI runs to detect new compatibility issues
- Pre-release package testing
- Automated updates to compatibility matrix
- Clear migration paths for future Python versions

This ensures PyDomain remains compatible with future Python releases without manual intervention.