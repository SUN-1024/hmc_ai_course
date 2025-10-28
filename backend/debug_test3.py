#!/usr/bin/env python3
"""
Debug script to test bootstrap admin with clean database
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

# Create a completely fresh in-memory database
engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables
Base.metadata.create_all(bind=engine)

# Create test client with clean database
def override_get_db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# Test bootstrap admin endpoint
payload = {
    "username": "admin",
    "password": "admin123",
    "full_name": "Admin User",
    "email": "admin@test.com",
    "role": "admin",
}

print("Testing bootstrap-admin endpoint with clean database...")
response = client.post("/api/v1/auth/bootstrap-admin", json=payload)
print(f"Status code: {response.status_code}")

try:
    data = response.json()
    print(f"Response JSON: {data}")
    print(f"Response type: {type(data)}")

    # Check if response has updated_at field
    if "updated_at" in data:
        print(f"⚠️ Response has 'updated_at' field: {data['updated_at']}")
    else:
        print("✅ Response does not have 'updated_at' field")

    # Check all fields in response
    print(f"Response fields: {list(data.keys())}")

except Exception as e:
    print(f"Failed to parse JSON: {e}")
    print(f"Raw response: {response.text}")

# Clean up
app.dependency_overrides.clear()