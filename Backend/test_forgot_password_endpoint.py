"""
Test the forgot password endpoint directly
"""
import requests
import json

def test_forgot_password():
    url = "http://localhost:8000/api/forgot-password/"
    
    # Test data - use your actual email
    data = {
        "email": "luffyraj29@gmail.com",
        "new_password": "TestPassword123!",
        "confirm_password": "TestPassword123!"
    }
    
    print(f"Testing forgot password endpoint...")
    print(f"URL: {url}")
    print(f"Data: {json.dumps(data, indent=2)}")
    print("-" * 50)
    
    try:
        response = requests.post(url, json=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ Password reset successful!")
            print("Check your email inbox (and spam folder) for confirmation.")
        else:
            print(f"\n❌ Failed: {response.json().get('error', 'Unknown error')}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to server. Is Django running on port 8000?")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    test_forgot_password()
