#!/usr/bin/env python3
"""
Simple test script to check if the Django server is responding
"""

import requests
import sys

def test_server():
    """Test if the Django server is responding"""
    urls_to_test = [
        'http://127.0.0.1:8080/',
        'http://127.0.0.1:8080/dashboard/',
        'http://127.0.0.1:8080/predict/',
    ]
    
    print("🔍 Testing Django server connectivity...")
    print("=" * 50)
    
    for url in urls_to_test:
        try:
            print(f"Testing: {url}")
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ SUCCESS: {url} - Status: {response.status_code}")
            elif response.status_code in [301, 302]:
                print(f"🔄 REDIRECT: {url} - Status: {response.status_code} -> {response.headers.get('Location', 'Unknown')}")
            else:
                print(f"⚠️  WARNING: {url} - Status: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print(f"❌ CONNECTION ERROR: Cannot connect to {url}")
        except requests.exceptions.Timeout:
            print(f"⏰ TIMEOUT: {url} took too long to respond")
        except Exception as e:
            print(f"❌ ERROR: {url} - {str(e)}")
        
        print("-" * 30)
    
    print("\n📋 If you see connection errors:")
    print("1. Check Windows Firewall settings")
    print("2. Try a different browser or incognito mode")
    print("3. Disable antivirus temporarily")
    print("4. Try http://localhost:8080/ instead of 127.0.0.1")
    print("5. Check if another application is using port 8080")

if __name__ == "__main__":
    test_server()