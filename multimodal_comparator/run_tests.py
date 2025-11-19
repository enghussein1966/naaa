#!/usr/bin/env python3
"""
Comprehensive Test Runner for Multimodal Comparator
Provides various testing modes and reporting options
"""

import sys
import argparse
import subprocess
import time
from pathlib import Path
from typing import List, Optional
import json

def run_command(cmd: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
    """Run a shell command and return the result"""
    print(f"Running: {' '.join(cmd)}")
    
    if capture_output:
        result = subprocess.run(cmd, capture_output=True, text=True)
    else:
        result = subprocess.run(cmd)
    
    if result.returncode != 0 and capture_output:
        print(f"Command failed with return code {result.returncode}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")
    
    return result

def run_unit_tests(verbose: bool = False, coverage: bool = True) -> bool:
    """Run unit tests"""
    print("\n🧪 Running Unit Tests...")
    
    cmd = ["python", "-m", "pytest", "tests/", "-m", "not slow and not integration"]
    
    if verbose:
        cmd.append("-v")
    
    if coverage:
        cmd.extend(["--cov=core", "--cov=database", "--cov=processors", "--cov=backend"])
        cmd.append("--cov-report=term-missing")
    
    result = run_command(cmd, capture_output=False)
    return result.returncode == 0

def run_integration_tests(verbose: bool = False) -> bool:
    """Run integration tests"""
    print("\n🔗 Running Integration Tests...")
    
    cmd = ["python", "-m", "pytest", "tests/", "-m", "integration"]
    
    if verbose:
        cmd.append("-v")
    
    result = run_command(cmd, capture_output=False)
    return result.returncode == 0

def run_performance_tests(verbose: bool = False) -> bool:
    """Run performance tests"""
    print("\n⚡ Running Performance Tests...")
    
    cmd = ["python", "-m", "pytest", "tests/test_performance.py", "-m", "slow"]
    
    if verbose:
        cmd.append("-v")
    
    result = run_command(cmd, capture_output=False)
    return result.returncode == 0

def run_specific_test(test_path: str, verbose: bool = False) -> bool:
    """Run a specific test file or test function"""
    print(f"\n🎯 Running Specific Test: {test_path}")
    
    cmd = ["python", "-m", "pytest", test_path]
    
    if verbose:
        cmd.append("-v")
    
    result = run_command(cmd, capture_output=False)
    return result.returncode == 0

def run_linting() -> bool:
    """Run code linting"""
    print("\n🔍 Running Code Linting...")
    
    success = True
    
    # Run flake8
    print("Running flake8...")
    result = run_command(["python", "-m", "flake8", "core/", "database/", "processors/", "backend/", "--max-line-length=120"])
    if result.returncode != 0:
        print("❌ Flake8 found issues")
        success = False
    else:
        print("✅ Flake8 passed")
    
    # Run mypy (type checking)
    print("Running mypy...")
    result = run_command(["python", "-m", "mypy", "core/", "database/", "processors/", "backend/", "--ignore-missing-imports"])
    if result.returncode != 0:
        print("❌ MyPy found type issues")
        success = False
    else:
        print("✅ MyPy passed")
    
    return success

def generate_coverage_report() -> bool:
    """Generate detailed coverage report"""
    print("\n📊 Generating Coverage Report...")
    
    # Run tests with coverage
    cmd = [
        "python", "-m", "pytest", "tests/",
        "--cov=core", "--cov=database", "--cov=processors", "--cov=backend",
        "--cov-report=html:htmlcov",
        "--cov-report=json:coverage.json",
        "--cov-report=term"
    ]
    
    result = run_command(cmd, capture_output=False)
    
    if result.returncode == 0:
        print("✅ Coverage report generated in htmlcov/")
        
        # Try to read coverage percentage
        try:
            with open("coverage.json", "r") as f:
                coverage_data = json.load(f)
                total_coverage = coverage_data["totals"]["percent_covered"]
                print(f"📈 Total Coverage: {total_coverage:.1f}%")
        except:
            pass
    
    return result.returncode == 0

def check_dependencies() -> bool:
    """Check if all test dependencies are installed"""
    print("\n🔧 Checking Test Dependencies...")
    
    required_packages = [
        "pytest", "pytest-asyncio", "pytest-cov", "pytest-mock",
        "flake8", "mypy", "black", "isort"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        result = run_command(["python", "-c", f"import {package.replace('-', '_')}"])
        if result.returncode != 0:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Install with: pip install " + " ".join(missing_packages))
        return False
    
    print("✅ All test dependencies are installed")
    return True

def run_code_formatting() -> bool:
    """Run code formatting"""
    print("\n🎨 Running Code Formatting...")
    
    success = True
    
    # Run black
    print("Running black...")
    result = run_command(["python", "-m", "black", "core/", "database/", "processors/", "backend/", "--check"])
    if result.returncode != 0:
        print("❌ Black formatting issues found. Run: black core/ database/ processors/ backend/")
        success = False
    else:
        print("✅ Black formatting passed")
    
    # Run isort
    print("Running isort...")
    result = run_command(["python", "-m", "isort", "core/", "database/", "processors/", "backend/", "--check-only"])
    if result.returncode != 0:
        print("❌ Import sorting issues found. Run: isort core/ database/ processors/ backend/")
        success = False
    else:
        print("✅ Import sorting passed")
    
    return success

def main():
    """Main test runner"""
    parser = argparse.ArgumentParser(description="Multimodal Comparator Test Runner")
    parser.add_argument("--unit", action="store_true", help="Run unit tests")
    parser.add_argument("--integration", action="store_true", help="Run integration tests")
    parser.add_argument("--performance", action="store_true", help="Run performance tests")
    parser.add_argument("--all", action="store_true", help="Run all test suites")
    parser.add_argument("--lint", action="store_true", help="Run linting")
    parser.add_argument("--format", action="store_true", help="Check code formatting")
    parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    parser.add_argument("--check-deps", action="store_true", help="Check test dependencies")
    parser.add_argument("--test", type=str, help="Run specific test file or function")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--fast", action="store_true", help="Skip slow tests")
    
    args = parser.parse_args()
    
    # If no specific option is given, run basic tests
    if not any([args.unit, args.integration, args.performance, args.all, 
                args.lint, args.format, args.coverage, args.check_deps, args.test]):
        args.unit = True
    
    start_time = time.time()
    success = True
    
    print("🚀 Multimodal Comparator Test Suite")
    print("=" * 50)
    
    # Check dependencies first
    if args.check_deps or args.all:
        if not check_dependencies():
            return 1
    
    # Run specific test
    if args.test:
        success &= run_specific_test(args.test, args.verbose)
    
    # Run code quality checks
    if args.format or args.all:
        success &= run_code_formatting()
    
    if args.lint or args.all:
        success &= run_linting()
    
    # Run test suites
    if args.unit or args.all:
        success &= run_unit_tests(args.verbose, coverage=True)
    
    if args.integration and not args.fast:
        success &= run_integration_tests(args.verbose)
    
    if args.performance and not args.fast:
        success &= run_performance_tests(args.verbose)
    
    # Generate coverage report
    if args.coverage:
        generate_coverage_report()
    
    # Summary
    elapsed_time = time.time() - start_time
    print("\n" + "=" * 50)
    
    if success:
        print(f"✅ All tests passed! ({elapsed_time:.1f}s)")
        return 0
    else:
        print(f"❌ Some tests failed! ({elapsed_time:.1f}s)")
        return 1

if __name__ == "__main__":
    sys.exit(main())