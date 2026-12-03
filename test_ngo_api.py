"""
Test script to verify NGO verification API endpoints
"""
import requests
import json

def test_endpoints():
    base_url = "http://localhost:8000"
    
    print("="*60)
    print("TESTING NGO VERIFICATION API ENDPOINTS")
    print("="*60)
    
    # Test 1: Get pending NGOs (without auth)
    print("\n1. Testing GET /api/admin/pending-ngos/ (no auth)")
    print("-" * 60)
    try:
        response = requests.get(f"{base_url}/api/admin/pending-ngos/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: Get verification stats (without auth)
    print("\n2. Testing GET /api/admin/verification-stats/ (no auth)")
    print("-" * 60)
    try:
        response = requests.get(f"{base_url}/api/admin/verification-stats/")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 3: Login as admin
    print("\n3. Testing POST /api/login/ (admin login)")
    print("-" * 60)
    try:
        login_data = {
            "username": "admin",
            "password": "admin123"
        }
        session = requests.Session()
        response = session.post(f"{base_url}/api/login/", json=login_data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            # Test 4: Get pending NGOs (with auth)
            print("\n4. Testing GET /api/admin/pending-ngos/ (with auth)")
            print("-" * 60)
            response = session.get(f"{base_url}/api/admin/pending-ngos/")
            print(f"Status Code: {response.status_code}")
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Count: {data.get('count')}")
            if data.get('pending_ngos'):
                print(f"Pending NGOs: {len(data['pending_ngos'])}")
                for ngo in data['pending_ngos'][:3]:  # Show first 3
                    print(f"  - {ngo['username']} ({ngo['email']})")
            else:
                print("No pending NGOs found")
            
            # Test 5: Get verification stats (with auth)
            print("\n5. Testing GET /api/admin/verification-stats/ (with auth)")
            print("-" * 60)
            response = session.get(f"{base_url}/api/admin/verification-stats/")
            print(f"Status Code: {response.status_code}")
            data = response.json()
            print(f"Response: {json.dumps(data, indent=2)}")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)

if __name__ == '__main__':
    test_endpoints()
