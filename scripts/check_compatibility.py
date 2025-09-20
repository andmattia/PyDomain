#!/usr/bin/env python3
"""
PyDomain Framework - Dependency Compatibility Checker
Prevents asyncpg and other dependency issues by validating compatibility.
"""

import sys
import platform
from typing import Dict, List, Tuple
import yaml
import pkg_resources
from packaging import version


def load_compatibility_matrix(matrix_path: str = "compatibility_matrix.yml") -> dict:
    """Load the compatibility matrix configuration."""
    try:
        with open(matrix_path, 'r') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Warning: {matrix_path} not found. Using minimal compatibility checks.")
        return {
            'python_versions': {'supported': ['3.9', '3.10', '3.11', '3.12', '3.13']},
            'dependencies': {
                'asyncpg': {
                    '3.13': '>=0.30.0',
                    'reason': 'C API changes in Python 3.13 require asyncpg 0.30.0+'
                }
            },
            'incompatibilities': []
        }


def get_python_version() -> str:
    """Get the current Python version."""
    return f"{sys.version_info.major}.{sys.version_info.minor}"


def check_python_version(matrix: dict) -> Tuple[bool, List[str]]:
    """Check if current Python version is supported."""
    current_version = get_python_version()
    supported_versions = matrix.get('python_versions', {}).get('supported', [])

    issues = []
    if current_version not in supported_versions:
        issues.append(f"Python {current_version} is not in supported versions: {supported_versions}")
        return False, issues

    return True, issues


def check_dependency_compatibility(matrix: dict) -> Tuple[bool, List[str]]:
    """Check installed packages against compatibility matrix."""
    current_python = get_python_version()
    dependencies = matrix.get('dependencies', {})
    issues = []
    all_compatible = True

    for package_name, constraints in dependencies.items():
        try:
            # Handle special case for asyncpg313 marker
            if package_name.endswith('313'):
                if current_python < '3.13':
                    continue
                package_name = package_name.replace('313', '')

            installed_version = pkg_resources.get_distribution(package_name).version

            # Get version constraint for current Python version
            constraint = None
            if current_python in constraints:
                constraint = constraints[current_python]
            elif 'all' in constraints:
                constraint = constraints['all']

            if constraint:
                # Parse and check constraint
                constraint_clean = constraint.split(';')[0].strip()  # Remove markers
                if not check_version_constraint(installed_version, constraint_clean):
                    reason = constraints.get('reason', 'Version incompatibility')
                    issues.append(f"{package_name} {installed_version} incompatible with Python {current_python}. Required: {constraint_clean}. Reason: {reason}")
                    all_compatible = False

        except pkg_resources.DistributionNotFound:
            # Package not installed - this is handled by pip install
            continue

    return all_compatible, issues


def check_version_constraint(installed: str, constraint: str) -> bool:
    """Check if installed version satisfies constraint."""
    try:
        installed_ver = version.parse(installed)

        # Handle different constraint formats
        if constraint.startswith('>='):
            min_ver = version.parse(constraint[2:].split(',')[0])
            if ',' in constraint:
                # Handle range like ">=0.30.0,<1.0.0"
                parts = constraint.split(',')
                max_constraint = parts[1].strip()
                if max_constraint.startswith('<'):
                    max_ver = version.parse(max_constraint[1:])
                    return min_ver <= installed_ver < max_ver
            return installed_ver >= min_ver
        elif constraint.startswith('^'):
            # Poetry caret constraint
            base_ver = version.parse(constraint[1:])
            next_major = version.parse(f"{base_ver.major + 1}.0.0")
            return base_ver <= installed_ver < next_major

        return True
    except Exception:
        return False


def check_known_incompatibilities(matrix: dict) -> Tuple[bool, List[str]]:
    """Check for known incompatibilities."""
    current_python = get_python_version()
    incompatibilities = matrix.get('incompatibilities', [])
    issues = []
    all_compatible = True

    for incomp in incompatibilities:
        package_name = incomp['package']
        incomp_version = incomp['version']
        incomp_python = incomp['python']

        if current_python == incomp_python:
            try:
                installed_version = pkg_resources.get_distribution(package_name).version
                if installed_version == incomp_version:
                    issue_desc = incomp.get('issue', 'Unknown incompatibility')
                    solution = incomp.get('solution', 'Update package')
                    issues.append(f"INCOMPATIBLE: {package_name} {installed_version} with Python {current_python}. Issue: {issue_desc}. Solution: {solution}")
                    all_compatible = False
            except pkg_resources.DistributionNotFound:
                continue

    return all_compatible, issues


def main():
    """Main compatibility check function."""
    print("🔍 PyDomain Framework - Checking dependency compatibility...")

    matrix = load_compatibility_matrix()
    all_checks_passed = True
    all_issues = []

    # Check Python version
    python_ok, python_issues = check_python_version(matrix)
    if not python_ok:
        all_checks_passed = False
        all_issues.extend(python_issues)
    else:
        print(f"✅ Python {get_python_version()} is supported")

    # Check dependency compatibility
    deps_ok, deps_issues = check_dependency_compatibility(matrix)
    if not deps_ok:
        all_checks_passed = False
        all_issues.extend(deps_issues)
    else:
        print("✅ All dependencies are compatible")

    # Check known incompatibilities
    incomp_ok, incomp_issues = check_known_incompatibilities(matrix)
    if not incomp_ok:
        all_checks_passed = False
        all_issues.extend(incomp_issues)

    # Report results
    if all_checks_passed:
        print("\n🎉 All compatibility checks passed!")
        return 0
    else:
        print("\n❌ Compatibility issues found:")
        for issue in all_issues:
            print(f"  - {issue}")
        print("\n💡 Run this script before installing dependencies to avoid issues.")
        return 1


if __name__ == "__main__":
    sys.exit(main())