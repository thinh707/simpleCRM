#!/usr/bin/env python3
"""
Basic test script for SimpleCRM
Tests core functionality without requiring Supabase connection
"""

import sys
import os
import importlib.util

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")

    try:
        # Test backend imports
        from backend.models.user import User, UserRole, UserCreate
        from backend.models.customer import Customer, IndustryGroup
        from backend.models.activity import Activity, ActivityType
        from backend.models.notification import Notification

        print("+ All models imported successfully")

        # Test if main app can be imported
        from backend.app.main import app
        print("+ FastAPI app imported successfully")

        return True
    except ImportError as e:
        print(f"- Import error: {e}")
        return False

def test_model_validation():
    """Test Pydantic model validation"""
    print("\nTesting model validation...")

    try:
        from backend.models.user import UserCreate, UserRole
        from backend.models.customer import CustomerCreate, IndustryGroup
        from datetime import date

        # Test user creation
        user = UserCreate(
            username="test",
            password="test123",
            display_name="Test User",
            role=UserRole.SALE
        )
        print("+ User model validation works")

        # Test customer creation
        customer = CustomerCreate(
            tax_code="123456789",
            product="Test Product",
            registration_date=date.today(),
            discussion_content="Test discussion",
            industry_group=IndustryGroup.CONSTRUCTION
        )
        print("+ Customer model validation works")

        return True
    except Exception as e:
        print(f"- Model validation error: {e}")
        return False

def test_industry_groups():
    """Test industry group enum"""
    print("\nTesting industry groups...")

    try:
        from backend.models.customer import IndustryGroup

        expected_groups = [
            'CONSTRUCTION', 'ELECTRICAL', 'ENGINEERING_PLASTICS', 'FILM',
            'FOAMING', 'FURNITURE', 'HOUSEWARES', 'PACKAGING',
            'PIPE_MANUFACTURE', 'PLASTIC_INDUSTRIAL', 'SHOES', 'STATIONERY',
            'TEXTILES', 'TOYS', 'TRANSPORT', 'OEM', 'OTHER'
        ]

        actual_groups = [group.name for group in IndustryGroup]

        if set(expected_groups) == set(actual_groups):
            print(f"+ All {len(expected_groups)} industry groups defined correctly")
            return True
        else:
            missing = set(expected_groups) - set(actual_groups)
            extra = set(actual_groups) - set(expected_groups)
            if missing:
                print(f"- Missing industry groups: {missing}")
            if extra:
                print(f"- Extra industry groups: {extra}")
            return False

    except Exception as e:
        print(f"- Industry group test error: {e}")
        return False

def test_file_structure():
    """Test if all required files exist"""
    print("\nTesting file structure...")

    required_files = [
        'requirements.txt',
        'main.py',
        'README.md',
        '.env.example',
        'backend/app/main.py',
        'backend/database/connection.py',
        'backend/database/schema.sql',
        'backend/models/user.py',
        'backend/models/customer.py',
        'backend/models/activity.py',
        'backend/models/notification.py',
        'backend/routes/auth.py',
        'backend/routes/customers.py',
        'backend/routes/activities.py',
        'backend/routes/dashboard.py',
        'backend/routes/notifications.py',
        'backend/routes/frontend.py',
        'backend/utils/auth.py',
        'frontend/templates/base.html',
        'frontend/templates/login.html',
        'frontend/templates/dashboard.html',
        'frontend/static/css/style.css',
        'frontend/static/js/app.js'
    ]

    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)

    if not missing_files:
        print(f"+ All {len(required_files)} required files exist")
        return True
    else:
        print(f"- Missing files: {missing_files}")
        return False

def test_requirements():
    """Test if requirements.txt has all needed packages"""
    print("\nTesting requirements...")

    try:
        with open('requirements.txt', 'r') as f:
            requirements = f.read()

        required_packages = [
            'fastapi', 'uvicorn', 'supabase', 'python-multipart',
            'jinja2', 'python-jose', 'passlib', 'python-dotenv',
            'pydantic', 'httpx', 'pandas', 'openpyxl', 'reportlab'
        ]

        missing_packages = []
        for package in required_packages:
            if package not in requirements.lower():
                missing_packages.append(package)

        if not missing_packages:
            print(f"+ All {len(required_packages)} required packages in requirements.txt")
            return True
        else:
            print(f"- Missing packages: {missing_packages}")
            return False

    except Exception as e:
        print(f"- Requirements test error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("SimpleCRM Basic Test Suite")
    print("=" * 50)

    tests = [
        test_file_structure,
        test_requirements,
        test_imports,
        test_model_validation,
        test_industry_groups
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1

    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("All tests passed! SimpleCRM is ready to run.")
        print("\nNext steps:")
        print("1. Set up Supabase database")
        print("2. Copy .env.example to .env and configure")
        print("3. Run the schema.sql script in Supabase")
        print("4. Install dependencies: pip install -r requirements.txt")
        print("5. Run the app: python main.py")
        return True
    else:
        print("Some tests failed. Please fix the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)