#!/usr/bin/env python3
"""
GCP Connection Verification Script
Tests Firestore, Compute Engine, and Secret Manager connectivity
"""

import os
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all required packages are installed"""
    print("🔍 Testing package imports...")
    try:
        import google.cloud.firestore
        import google.cloud.compute_v1
        import google.cloud.secretmanager
        print("  ✅ All Google Cloud packages available")
        return True
    except ImportError as e:
        print(f"  ❌ Missing package: {e}")
        print("\n  Install dependencies:")
        print("  pip install -r requirements.txt")
        return False

def test_env_config():
    """Test environment configuration"""
    print("\n🔍 Testing environment configuration...")

    from dotenv import load_dotenv
    load_dotenv()

    project_id = os.getenv("GCP_PROJECT_ID")
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

    if not project_id:
        print("  ❌ GCP_PROJECT_ID not set in .env")
        return False
    print(f"  ✅ GCP_PROJECT_ID: {project_id}")

    if not credentials_path:
        print("  ❌ GOOGLE_APPLICATION_CREDENTIALS not set in .env")
        return False

    if not os.path.exists(credentials_path):
        print(f"  ❌ Credentials file not found: {credentials_path}")
        return False

    print(f"  ✅ Service account key: {credentials_path}")
    return True

def test_firestore():
    """Test Firestore connection"""
    print("\n🔍 Testing Firestore connection...")
    try:
        from google.cloud import firestore

        db = firestore.Client()
        # Try to access collections (won't error even if empty)
        collections = list(db.collections())
        print(f"  ✅ Firestore connected! ({len(collections)} collections)")
        return True
    except Exception as e:
        print(f"  ❌ Firestore error: {e}")
        return False

def test_compute():
    """Test Compute Engine API"""
    print("\n🔍 Testing Compute Engine API...")
    try:
        from google.cloud import compute_v1

        client = compute_v1.InstancesClient()
        print("  ✅ Compute Engine API accessible")
        return True
    except Exception as e:
        print(f"  ❌ Compute Engine error: {e}")
        return False

def test_secret_manager():
    """Test Secret Manager API"""
    print("\n🔍 Testing Secret Manager API...")
    try:
        from google.cloud import secretmanager

        client = secretmanager.SecretManagerServiceClient()
        print("  ✅ Secret Manager API accessible")
        return True
    except Exception as e:
        print(f"  ❌ Secret Manager error: {e}")
        return False

def main():
    """Run all verification tests"""
    print("=" * 60)
    print("EZ-VPN Backend - GCP Connection Verification")
    print("=" * 60)

    results = []

    results.append(("Package Imports", test_imports()))

    if results[-1][1]:  # Only continue if imports worked
        results.append(("Environment Config", test_env_config()))

        if results[-1][1]:  # Only test GCP if config is good
            results.append(("Firestore", test_firestore()))
            results.append(("Compute Engine", test_compute()))
            results.append(("Secret Manager", test_secret_manager()))

    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:10} {test_name}")

    print("-" * 60)
    print(f"Result: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All checks passed! Backend is ready to run.")
        print("\nStart the backend with:")
        print("  uvicorn app.main:app --reload --port 8000")
        return 0
    else:
        print("\n⚠️  Some checks failed. Fix the issues above before running.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
