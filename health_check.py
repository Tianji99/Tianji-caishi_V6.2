#!/usr/bin/env python3
import requests
import json
import sys

BASE_URL = "http://localhost:8001"
ENDPOINTS = [
    "/api/v1/auth/login",
    "/api/v1/market-cosmic/global",
    "/api/v1/daily/cosmic",
]

def check_endpoint(endpoint, method="GET", data=None):
    try:
        headers = {}
        if endpoint == "/api/v1/auth/login":
            # Test login endpoint
            resp = requests.post(
                f"{BASE_URL}{endpoint}",
                json={"email": "admin@tianji.com", "password": "tianji2026"},
                timeout=10
            )
        else:
            # Use mock token for other endpoints
            headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI0ODUxZmYxYy0zMmQyLTRmZjUtODMyOS1kN2I4YjE4YTNkNzIiLCJyb2xlIjoiZW50ZXJwcmlzZSIsImV4cCI6MTc3NDQwMTE3OCwiaWF0IjoxNzQ0MzE0Nzc4fQ.HQATtYjL_gqIG9uX7rHljL0nNaJ9XtYGgOIavJeZpf4"}
            if method == "GET":
                resp = requests.get(f"{BASE_URL}{endpoint}", headers=headers, timeout=10)
            else:
                resp = requests.post(f"{BASE_URL}{endpoint}", headers=headers, json=data, timeout=10)
        
        status = resp.status_code
        if 200 <= status < 300:
            return True, f"✅ {endpoint}: {status}"
        else:
            return False, f"❌ {endpoint}: {status} - {resp.text[:100]}"
    except Exception as e:
        return False, f"❌ {endpoint}: Exception - {str(e)}"

def main():
    print("=== TianJi CaiShi Health Check ===")
    print(f"Base URL: {BASE_URL}")
    print()
    
    all_ok = True
    for endpoint in ENDPOINTS:
        ok, message = check_endpoint(endpoint)
        print(message)
        if not ok:
            all_ok = False
    
    print()
    if all_ok:
        print("✅ All critical endpoints are responding")
        return 0
    else:
        print("⚠️ Some endpoints have issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())