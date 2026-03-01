"""
End-to-end test for DevSprint AI Phase 1
Tests authentication and project creation flow
"""
import requests
import sys
from typing import Dict, Optional

BASE_URL = "http://localhost:8000"

class TestRunner:
    def __init__(self):
        self.token: Optional[str] = None
        self.user_id: Optional[str] = None
        self.project_id: Optional[str] = None
        self.test_email = "test@devsprint.ai"
        self.test_password = "TestPass123!"  # Shorter password for bcrypt
        
    def test_signup(self) -> bool:
        """Test user signup"""
        print("\n1. Testing user signup...")
        try:
            response = requests.post(
                f"{BASE_URL}/v1/auth/signup",
                json={
                    "email": self.test_email,
                    "password": self.test_password
                }
            )
            
            if response.status_code in [200, 201]:
                data = response.json()
                self.token = data.get("token")  # Changed from access_token
                self.user_id = data.get("user_id")
                print(f"   ✓ Signup successful")
                print(f"   ✓ User ID: {self.user_id}")
                print(f"   ✓ Token received: {self.token[:20]}...")
                return True
            elif response.status_code == 400 and "already exists" in response.text:
                print(f"   ⚠ User already exists, will try login")
                return self.test_login()
            else:
                print(f"   ✗ Signup failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ✗ Signup error: {e}")
            return False
    
    def test_login(self) -> bool:
        """Test user login"""
        print("\n2. Testing user login...")
        try:
            response = requests.post(
                f"{BASE_URL}/v1/auth/login",
                json={
                    "email": self.test_email,
                    "password": self.test_password
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.token = data.get("token")  # Changed from access_token
                self.user_id = data.get("user_id")
                print(f"   ✓ Login successful")
                print(f"   ✓ User ID: {self.user_id}")
                print(f"   ✓ Token received: {self.token[:20]}...")
                return True
            else:
                print(f"   ✗ Login failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ✗ Login error: {e}")
            return False
    
    def test_create_project(self) -> bool:
        """Test project creation"""
        print("\n3. Testing project creation...")
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.post(
                f"{BASE_URL}/v1/projects",
                json={
                    "name": "Test Hackathon Project",
                    "description": "A test project for DevSprint AI",
                    "phase": "idea"
                },
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                self.project_id = data.get("id")
                print(f"   ✓ Project created successfully")
                print(f"   ✓ Project ID: {self.project_id}")
                print(f"   ✓ Project name: {data.get('name')}")
                print(f"   ✓ Project phase: {data.get('phase')}")
                return True
            else:
                print(f"   ✗ Project creation failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ✗ Project creation error: {e}")
            return False
    
    def test_list_projects(self) -> bool:
        """Test listing projects"""
        print("\n4. Testing project listing...")
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.get(
                f"{BASE_URL}/v1/projects",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                projects = data.get("projects", [])
                print(f"   ✓ Projects retrieved successfully")
                print(f"   ✓ Total projects: {data.get('total', 0)}")
                print(f"   ✓ Projects in list: {len(projects)}")
                return True
            else:
                print(f"   ✗ Project listing failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ✗ Project listing error: {e}")
            return False
    
    def test_get_project(self) -> bool:
        """Test getting a specific project"""
        print("\n5. Testing get project...")
        try:
            headers = {"Authorization": f"Bearer {self.token}"}
            response = requests.get(
                f"{BASE_URL}/v1/projects/{self.project_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✓ Project retrieved successfully")
                print(f"   ✓ Project name: {data.get('name')}")
                return True
            else:
                print(f"   ✗ Get project failed: {response.status_code} - {response.text}")
                return False
        except Exception as e:
            print(f"   ✗ Get project error: {e}")
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("="*60)
        print("DevSprint AI - Phase 1 End-to-End Tests")
        print("="*60)
        
        tests = [
            ("Signup/Login", self.test_signup),
            ("Create Project", self.test_create_project),
            ("List Projects", self.test_list_projects),
            ("Get Project", self.test_get_project),
        ]
        
        results = []
        for test_name, test_func in tests:
            try:
                result = test_func()
                results.append((test_name, result))
            except Exception as e:
                print(f"\n✗ Test '{test_name}' crashed: {e}")
                results.append((test_name, False))
        
        # Summary
        print("\n" + "="*60)
        print("Test Summary")
        print("="*60)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"{status}: {test_name}")
        
        print(f"\nResults: {passed}/{total} tests passed")
        
        if passed == total:
            print("\n🎉 All tests passed! Phase 1 is working correctly.")
            print("\nYou can now:")
            print("  • Access the frontend at http://localhost:3000")
            print("  • Sign up and create projects")
            print("  • View API docs at http://localhost:8000/docs")
            return 0
        else:
            print(f"\n⚠ {total - passed} test(s) failed. Please review the errors above.")
            return 1

if __name__ == "__main__":
    runner = TestRunner()
    sys.exit(runner.run_all_tests())
