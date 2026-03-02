#!/usr/bin/env python3
"""Comprehensive system test for AI Employee."""

import sys
import subprocess
import os
from pathlib import Path

def run_test(name, cmd):
    """Run a test and report result."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"{'='*60}")
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"✓ PASSED")
            if result.stdout:
                print(result.stdout[-1000:] if len(result.stdout) > 1000 else result.stdout)
            return True
        else:
            print(f"✗ FAILED")
            if result.stderr:
                print("STDERR:", result.stderr[-500:])
            if result.stdout:
                print("STDOUT:", result.stdout[-500:])
            return False
    except subprocess.TimeoutExpired:
        print(f"✗ TIMEOUT")
        return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False

def main():
    """Run all tests."""
    os.chdir("/home/hussain/ai-employee")
    
    tests = [
        ("Import main module", "python3 -c 'import ai_employee; print(\"OK\")'"),
        ("Import gmail watcher", "python3 -c 'from ai_employee.watchers import gmail; print(\"OK\")'"),
        ("Import orchestrator", "python3 -c 'from ai_employee import orchestrator; print(\"OK\")'"),
        ("Check configuration", "python3 -c 'from ai_employee.utils import config; print(f\"DRY_RUN={config.DRY_RUN}, VAULT_PATH={config.VAULT_PATH}\")'"),
        ("Run pytest (all tests)", "source venv/bin/activate && python -m pytest ai_employee/tests/ -q"),
        ("Test mode - single cycle", "source venv/bin/activate && timeout 10 python -m ai_employee --test 2>&1 | tail -30"),
    ]
    
    results = []
    for name, cmd in tests:
        results.append((name, run_test(name, cmd)))
    
    print(f"\n\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    for name, passed in results:
        status = "✓" if passed else "✗"
        print(f"{status} {name}")
    
    total = len(results)
    passed = sum(1 for _, p in results if p)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
