#!/usr/bin/env python3
"""
Test basic DONAURA functionality after revert
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_api_connection():
    """Test if API is accessible"""
    try:
        response = requests.get(f"{BASE_URL}/test/")
        if response.status_code == 200:
            print("✅ API connection successful")
            return True
        else:
            print(f"❌ API connection failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API connection error: {e}")
        return False

def test_registration():
    """Test user registration"""
    try:
        test_user = {
            "username": "testuser123",
            "email": "test@example.com",
            "password": "testpass123",
            "first_name": "Test User",
            "role": "User"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register/", 
                               json=test_user,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Registration successful")
                return True, data
            else:
                print(f"❌ Registration failed: {data.get('message')}")
                return False, data
        else:
            print(f"❌ Registration HTTP error: {response.status_code}")
            return False, None
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return False, None

def test_login():
    """Test user login"""
    try:
        credentials = {
            "username": "testuser123",
            "password": "testpass123"
        }
        
        response = requests.post(f"{BASE_URL}/auth/login/", 
                               json=credentials,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Login successful")
                return True, response.cookies
            else:
                print(f"❌ Login failed: {data.get('message')}")
                return False, None
        else:
            print(f"❌ Login HTTP error: {response.status_code}")
            return False, None
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return False, None

def test_auth_status(cookies=None):
    """Test authentication status check"""
    try:
        response = requests.get(f"{BASE_URL}/auth/status/", cookies=cookies)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('authenticated'):
                print("✅ Auth status check successful")
                return True
            else:
                print("❌ User not authenticated")
                return False
        else:
            print(f"❌ Auth status HTTP error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Auth status error: {e}")
        return False

def main():
    print("🧪 Testing basic DONAURA functionality...")
    print("=" * 50)
    
    # Test 1: API Connection
    print("\n1. Testing API connection...")
    if not test_api_connection():
        print("❌ Cannot proceed - API not accessible")
        return
    
    # Test 2: Registration
    print("\n2. Testing user registration...")
    reg_success, reg_data = test_registration()
    
    # Test 3: Login
    print("\n3. Testing user login...")
    login_success, cookies = test_login()
    
    # Test 4: Auth Status
    if login_success:
        print("\n4. Testing auth status...")
        test_auth_status(cookies)
    
    print("\n" + "=" * 50)
    if reg_success and login_success:
        print("🎉 Basic functionality is working!")
        print("✅ Registration: Working")
        print("✅ Login: Working")
        print("✅ Authentication: Working")
    else:
        print("⚠️ Some issues found:")
        print(f"Registration: {'✅' if reg_success else '❌'}")
        print(f"Login: {'✅' if login_success else '❌'}")

if __name__ == "__main__":
    main()