import requests
import sys

def test_backend():
    """Test backend server"""
    try:
        response = requests.get("http://localhost:8000/v1/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Backend is running: {data}")
            return True
        else:
            print(f"✗ Backend returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Backend error: {e}")
        return False

def test_frontend():
    """Test frontend server"""
    try:
        response = requests.get("http://localhost:3000", timeout=5)
        if response.status_code == 200:
            print(f"✓ Frontend is running (status 200)")
            return True
        else:
            print(f"✗ Frontend returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Frontend error: {e}")
        return False

if __name__ == "__main__":
    print("Testing DevSprint AI servers...\n")
    
    backend_ok = test_backend()
    frontend_ok = test_frontend()
    
    print("\n" + "="*50)
    if backend_ok and frontend_ok:
        print("✓ All servers are running successfully!")
        print("\nAccess the application:")
        print("  Frontend: http://localhost:3000")
        print("  Backend API: http://localhost:8000")
        print("  API Docs: http://localhost:8000/docs")
        sys.exit(0)
    else:
        print("✗ Some servers are not responding")
        sys.exit(1)
