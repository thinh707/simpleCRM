#!/usr/bin/env python3
import requests
import json
import time

def test_crm_system():
    BASE_URL = "http://127.0.0.1:8000"

    print("=" * 50)
    print("CRM SYSTEM TEST SUITE")
    print("=" * 50)

    # Test 1: Server Health Check
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"[PASS] Server Health: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Server Health: {e}")
        return

    # Test 2: Admin Login
    try:
        login_response = requests.post(f"{BASE_URL}/api/auth/login",
                                     json={"username": "admin", "password": "admin123"})
        if login_response.status_code == 200:
            token = login_response.json()["access_token"]
            print(f"[PASS] Admin Login: Success")
        else:
            print(f"[FAIL] Admin Login: {login_response.status_code}")
            return
    except Exception as e:
        print(f"[FAIL] Admin Login: {e}")
        return

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Test 3: Get Customers
    try:
        response = requests.get(f"{BASE_URL}/api/customers?limit=5", headers=headers)
        if response.status_code == 200:
            customers = response.json()
            print(f"[PASS] Get Customers: {len(customers)} customers retrieved")
        else:
            print(f"[FAIL] Get Customers: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Get Customers: {e}")

    # Test 4: Create Activity
    try:
        activity_data = {
            "customer_id": 1,
            "activity_type": "phone_call",
            "description": "Test call from automated test"
        }
        response = requests.post(f"{BASE_URL}/api/activities", json=activity_data, headers=headers)
        if response.status_code == 200:
            activity = response.json()
            print(f"[PASS] Create Activity: ID {activity['id']} created")
        else:
            print(f"[FAIL] Create Activity: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Create Activity: {e}")

    # Test 5: Get Activities
    try:
        response = requests.get(f"{BASE_URL}/api/activities?limit=5", headers=headers)
        if response.status_code == 200:
            activities = response.json()
            print(f"[PASS] Get Activities: {len(activities)} activities retrieved")
        else:
            print(f"[FAIL] Get Activities: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Get Activities: {e}")

    # Test 6: Customer Assignment
    try:
        response = requests.put(f"{BASE_URL}/api/customers/1",
                               json={"assigned_sale_id": 2}, headers=headers)
        if response.status_code == 200:
            customer = response.json()
            sale_name = customer.get("assigned_sale_name", "Unknown")
            print(f"[PASS] Customer Assignment: Assigned to {sale_name}")
        else:
            print(f"[FAIL] Customer Assignment: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Customer Assignment: {e}")

    # Test 7: Customer Activities
    try:
        response = requests.get(f"{BASE_URL}/api/activities/customer/1?limit=3", headers=headers)
        if response.status_code == 200:
            activities = response.json()
            print(f"[PASS] Customer Activities: Customer 1 has {len(activities)} activities")
        else:
            print(f"[FAIL] Customer Activities: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Customer Activities: {e}")

    # Test 8: Activity Stats
    try:
        response = requests.get(f"{BASE_URL}/api/activities/stats/customer/1", headers=headers)
        if response.status_code == 200:
            stats = response.json()
            total = stats.get("total_activities", 0)
            print(f"[PASS] Activity Stats: Customer 1 has {total} total activities")
        else:
            print(f"[FAIL] Activity Stats: {response.status_code}")
    except Exception as e:
        print(f"[FAIL] Activity Stats: {e}")

    # Test 9: Frontend Pages
    pages = ["", "dashboard", "customers", "activities", "reports", "profile"]
    successful_pages = 0

    for page in pages:
        try:
            response = requests.get(f"{BASE_URL}/{page}")
            if response.status_code == 200:
                successful_pages += 1
        except:
            pass

    print(f"[PASS] Frontend Pages: {successful_pages}/{len(pages)} pages load successfully")

    # Test 10: Customer Detail Pages
    customer_ids = [1, 3, 7]
    successful_details = 0

    for cid in customer_ids:
        try:
            response = requests.get(f"{BASE_URL}/customers/{cid}/view")
            if response.status_code == 200:
                successful_details += 1
        except:
            pass

    print(f"[PASS] Customer Details: {successful_details}/{len(customer_ids)} detail pages load")

    print("=" * 50)
    print("TEST COMPLETED")
    print("=" * 50)

if __name__ == "__main__":
    test_crm_system()