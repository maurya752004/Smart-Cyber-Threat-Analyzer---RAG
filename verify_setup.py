#!/usr/bin/env python3
"""
Quick verification that system is ready to use
"""

import sys

print("\n" + "=" * 80)
print("🔍 VERIFYING SYSTEM SETUP")
print("=" * 80 + "\n")

checks = []

# Test 1: sentence_transformers
try:
    import sentence_transformers
    checks.append(("sentence_transformers", True))
    print("✅ sentence_transformers")
except:
    checks.append(("sentence_transformers", False))
    print("❌ sentence_transformers")

# Test 2: torch
try:
    import torch
    checks.append(("torch", True))
    print("✅ torch")
except:
    checks.append(("torch", False))
    print("❌ torch")

# Test 3: transformers
try:
    import transformers
    checks.append(("transformers", True))
    print("✅ transformers")
except:
    checks.append(("transformers", False))
    print("❌ transformers")

# Test 4: faiss
try:
    import faiss
    checks.append(("faiss", True))
    print("✅ faiss")
except:
    checks.append(("faiss", False))
    print("❌ faiss")

# Test 5: pandas
try:
    import pandas
    checks.append(("pandas", True))
    print("✅ pandas")
except:
    checks.append(("pandas", False))
    print("❌ pandas")

# Test 6: numpy
try:
    import numpy
    checks.append(("numpy", True))
    print("✅ numpy")
except:
    checks.append(("numpy", False))
    print("❌ numpy")

# Test 7: data files
try:
    import os
    from pathlib import Path
    assert Path("processed_threats.json").exists()
    assert Path("threat_index.faiss").exists()
    assert Path("threat_metadata.pkl").exists()
    checks.append(("data files", True))
    print("✅ data files (processed_threats.json, threat_index.faiss, threat_metadata.pkl)")
except:
    checks.append(("data files", False))
    print("❌ data files")

print("\n" + "=" * 80)
passed = sum(1 for _, status in checks if status)
total = len(checks)

if passed == total:
    print(f"✅ ALL CHECKS PASSED ({passed}/{total})")
    print("=" * 80)
    print("\n🚀 You can now run:\n    python3 m07-9.py\n")
    sys.exit(0)
else:
    print(f"⚠️  SOME CHECKS FAILED ({passed}/{total})")
    print("=" * 80)
    print("\nFailed components:")
    for name, status in checks:
        if not status:
            print(f"  ❌ {name}")
    sys.exit(1)
