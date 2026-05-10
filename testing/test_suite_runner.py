"""
Test Suite Runner - Run all tests with detailed reporting
"""
import subprocess
import sys
from datetime import datetime

def run_tests():
    print("="*60)
    print("PathWise - Selenium Test Suite")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    print()
    
    # Test files to run
    test_files = [
        ("Navigation Tests", "test_navigation.py"),
        ("Email Login Tests", "test_email_login.py"),
        ("Google OAuth Tests", "test_google_login.py"),
    ]
    
    results = []
    
    for test_name, test_file in test_files:
        print(f"\n{'='*60}")
        print(f"Running: {test_name}")
        print(f"File: {test_file}")
        print('='*60)
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pytest", test_file, "-v"],
                capture_output=False,
                text=True
            )
            
            if result.returncode == 0:
                results.append((test_name, "PASSED"))
                print(f"\n✓ {test_name} - PASSED")
            else:
                results.append((test_name, "FAILED"))
                print(f"\n✗ {test_name} - FAILED")
                
        except Exception as e:
            results.append((test_name, f"ERROR: {e}"))
            print(f"\n✗ {test_name} - ERROR: {e}")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, status in results:
        print(f"{test_name}: {status}")
    
    passed = sum(1 for _, status in results if status == "PASSED")
    total = len(results)
    
    print("="*60)
    print(f"Total: {passed}/{total} test suites passed")
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

if __name__ == "__main__":
    run_tests()

