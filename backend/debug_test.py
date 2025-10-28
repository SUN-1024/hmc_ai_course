#!/usr/bin/env python3
"""
Debug script to check what's actually being returned from API endpoints
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test bootstrap admin endpoint
payload = {
    "username": "admin",
    "password": "admin123",
    "full_name": "Admin User",
    "email": "admin@test.com",
    "role": "admin",
}

print("Testing bootstrap-admin endpoint...")
response = client.post("/api/v1/auth/bootstrap-admin", json=payload)
print(f"Status code: {response.status_code}")
print(f"Response headers: {response.headers}")
try:
    data = response.json()
    print(f"Response JSON: {data}")
    print(f"Response type: {type(data)}")
except Exception as e:
    print(f"Failed to parse JSON: {e}")
    print(f"Raw response: {response.text}")