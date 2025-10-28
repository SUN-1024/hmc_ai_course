#!/usr/bin/env python3
"""
Debug script to test UserOut schema validation
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime
from app.models.user import User, UserRole
from app.schemas.user import UserOut

# Create a test user instance
user = User(
    id=1,
    username="testuser",
    password_hash="hashed_password",
    full_name="Test User",
    email="test@test.com",
    role=UserRole.STUDENT,
    is_active=True,
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow(),
    last_seen_at=None
)

print("Testing UserOut schema validation...")
try:
    user_out = UserOut.from_orm(user)
    print("✅ UserOut validation successful!")
    print(f"UserOut data: {user_out.dict()}")
except Exception as e:
    print(f"❌ UserOut validation failed: {e}")

# Test with dict
print("\nTesting UserOut with dict...")
try:
    user_dict = {
        "id": 1,
        "username": "testuser",
        "full_name": "Test User",
        "email": "test@test.com",
        "role": "student",
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "last_seen_at": None
    }
    user_out = UserOut.parse_obj(user_dict)
    print("✅ UserOut dict validation successful!")
    print(f"UserOut data: {user_out.dict()}")
except Exception as e:
    print(f"❌ UserOut dict validation failed: {e}")