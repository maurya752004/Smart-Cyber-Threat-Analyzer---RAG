#!/usr/bin/env python3
"""
Installation Helper - Install only essential packages
"""

import subprocess
import sys

# Essential packages that must be installed
ESSENTIAL_PACKAGES = [
    'sentence-transformers',
    'torch',
    'transformers', 
    'faiss-cpu',
    'pandas',
    'numpy',
    'scikit-learn',
    'tqdm'
]

print("=" * 80)
print("🔧 INSTALLING ESSENTIAL PACKAGES")
print("=" * 80)
print("\nThis may take 5-15 minutes on first run...")
print("Please be patient...\n")

failed = []
installed = []

for package in ESSENTIAL_PACKAGES:
    print(f"\n📦 Installing {package}...", end=" ", flush=True)
    try:
        subprocess.check_call(
            [sys.executable, '-m', 'pip', 'install', '-q', package],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print("✅ OK")
        installed.append(package)
    except Exception as e:
        print(f"❌ FAILED")
        failed.append((package, str(e)))

print("\n" + "=" * 80)
print(f"✅ INSTALLED: {len(installed)}/{len(ESSENTIAL_PACKAGES)}")
print("=" * 80)

if failed:
    print("\n⚠️  FAILED PACKAGES:")
    for pkg, err in failed:
        print(f"  ❌ {pkg}")
else:
    print("\n🎉 All packages installed successfully!")
    print("\nYou can now run:")
    print("  python3 m07-9.py")

sys.exit(0 if len(failed) == 0 else 1)
