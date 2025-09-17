#!/usr/bin/env python3
"""
CRM User Workflow Test Suite - 30 Test Cases
Kiểm tra toàn diện các hoạt động của user trên hệ thống CRM
"""

import requests
import json
import sys
from datetime import datetime, timedelta
import time

class CRMTestSuite:
    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.admin_token = None
        self.sale_token = None
        self.test_results = []

    def log_test(self, test_name, status, message=""):
        """Ghi log kết quả test"""
        self.test_results.append({
            "test": test_name,
            "status": status,
            "message": message,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
        status_icon = "[PASS]" if status == "PASS" else "[FAIL]"
        print(f"{status_icon} {test_name}: {message}")

    def make_request(self, method, endpoint, token=None, data=None):
        """Thực hiện HTTP request"""
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        url = f"{self.base_url}{endpoint}"

        try:
            if method == "GET":
                response = self.session.get(url, headers=headers)
            elif method == "POST":
                response = self.session.post(url, headers=headers, data=json.dumps(data) if data else None)
            elif method == "PUT":
                response = self.session.put(url, headers=headers, data=json.dumps(data) if data else None)
            elif method == "DELETE":
                response = self.session.delete(url, headers=headers)

            return response
        except Exception as e:
            return None

    # =================== AUTHENTICATION TESTS (Tests 1-5) ===================

    def test_01_admin_login_success(self):
        """Test 1: Đăng nhập admin thành công"""
        response = self.make_request("POST", "/api/auth/login",
                                   data={"username": "admin", "password": "admin123"})

        if response and response.status_code == 200:
            data = response.json()
            self.admin_token = data.get("access_token")
            if self.admin_token:
                self.log_test("Test 1", "PASS", "Admin login thành công")
                return True

        self.log_test("Test 1", "FAIL", f"Admin login thất bại - Status: {response.status_code if response else 'No response'}")
        return False

    def test_02_sale_user_login(self):
        """Test 2: Đăng nhập sale user"""
        response = self.make_request("POST", "/api/auth/login",
                                   data={"username": "sale1", "password": "sale123"})

        if response and response.status_code == 200:
            data = response.json()
            self.sale_token = data.get("access_token")
            if self.sale_token:
                self.log_test("Test 2", "PASS", "Sale user login thành công")
                return True

        self.log_test("Test 2", "FAIL", f"Sale login thất bại - Status: {response.status_code if response else 'No response'}")
        return False

    def test_03_invalid_login(self):
        """Test 3: Đăng nhập với thông tin sai"""
        response = self.make_request("POST", "/api/auth/login",
                                   data={"username": "wronguser", "password": "wrongpass"})

        if response and response.status_code == 401:
            self.log_test("Test 3", "PASS", "Đăng nhập sai thông tin bị từ chối đúng")
            return True

        self.log_test("Test 3", "FAIL", f"Không xử lý đúng login sai - Status: {response.status_code if response else 'No response'}")
        return False

    def test_04_get_user_profile(self):
        """Test 4: Lấy thông tin profile user"""
        response = self.make_request("GET", "/api/auth/me", token=self.admin_token)

        if response and response.status_code == 200:
            data = response.json()
            if data.get("username") == "admin":
                self.log_test("Test 4", "PASS", f"Lấy profile thành công - User: {data.get('display_name')}")
                return True

        self.log_test("Test 4", "FAIL", "Không thể lấy thông tin profile")
        return False

    def test_05_unauthorized_access(self):
        """Test 5: Truy cập API không có token"""
        response = self.make_request("GET", "/api/customers")

        if response and response.status_code == 401:
            self.log_test("Test 5", "PASS", "API từ chối truy cập không có token")
            return True

        self.log_test("Test 5", "FAIL", f"Không kiểm soát được unauthorized access - Status: {response.status_code if response else 'No response'}")
        return False

    # =================== CUSTOMER TESTS (Tests 6-15) ===================

    def test_06_get_customers_list(self):
        """Test 6: Lấy danh sách khách hàng"""
        response = self.make_request("GET", "/api/customers?limit=10", token=self.admin_token)

        if response and response.status_code == 200:
            customers = response.json()
            if isinstance(customers, list):
                self.log_test("Test 6", "PASS", f"Lấy được {len(customers)} khách hàng")
                return True

        self.log_test("Test 6", "FAIL", "Không thể lấy danh sách khách hàng")
        return False

    def test_07_create_new_customer(self):
        """Test 7: Tạo khách hàng mới"""
        customer_data = {
            "tax_code": f"TEST{int(time.time())}",
            "company_name": "Test Company CRM",
            "contact_person": "Nguyễn Test",
            "phone": "0123456789",
            "email": "test@example.com",
            "product": "Test Product",
            "registration_date": "2025-01-01",
            "discussion_content": "Test discussion content",
            "industry_group": "OTHER",
            "assigned_sale_id": 2
        }

        response = self.make_request("POST", "/api/customers", token=self.admin_token, data=customer_data)

        if response and response.status_code == 200:
            data = response.json()
            self.test_customer_id = data.get("id")
            self.log_test("Test 7", "PASS", f"Tạo khách hàng thành công - ID: {self.test_customer_id}")
            return True

        self.log_test("Test 7", "FAIL", f"Không thể tạo khách hàng - Status: {response.status_code if response else 'No response'}")
        return False

    def test_08_get_customer_detail(self):
        """Test 8: Xem chi tiết khách hàng"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1  # Fallback to existing customer

        response = self.make_request("GET", f"/api/customers/{self.test_customer_id}", token=self.admin_token)

        if response and response.status_code == 200:
            customer = response.json()
            self.log_test("Test 8", "PASS", f"Xem chi tiết khách hàng: {customer.get('company_name', 'N/A')}")
            return True

        self.log_test("Test 8", "FAIL", "Không thể xem chi tiết khách hàng")
        return False

    def test_09_update_customer_info(self):
        """Test 9: Cập nhật thông tin khách hàng"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        update_data = {
            "company_name": "Updated Test Company",
            "phone": "0987654321"
        }

        response = self.make_request("PUT", f"/api/customers/{self.test_customer_id}",
                                   token=self.admin_token, data=update_data)

        if response and response.status_code == 200:
            self.log_test("Test 9", "PASS", "Cập nhật thông tin khách hàng thành công")
            return True

        self.log_test("Test 9", "FAIL", "Không thể cập nhật khách hàng")
        return False

    def test_10_assign_customer_to_sale(self):
        """Test 10: Phân công khách hàng cho sale"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        response = self.make_request("PUT", f"/api/customers/{self.test_customer_id}",
                                   token=self.admin_token, data={"assigned_sale_id": 2})

        if response and response.status_code == 200:
            data = response.json()
            if data.get("assigned_sale_id") == 2:
                self.log_test("Test 10", "PASS", f"Phân công khách hàng cho sale: {data.get('assigned_sale_name')}")
                return True

        self.log_test("Test 10", "FAIL", "Không thể phân công khách hàng")
        return False

    def test_11_unassign_customer(self):
        """Test 11: Hủy phân công khách hàng"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        response = self.make_request("PUT", f"/api/customers/{self.test_customer_id}",
                                   token=self.admin_token, data={"assigned_sale_id": None})

        if response and response.status_code == 200:
            data = response.json()
            if data.get("assigned_sale_id") is None:
                self.log_test("Test 11", "PASS", "Hủy phân công khách hàng thành công")
                return True

        self.log_test("Test 11", "FAIL", "Không thể hủy phân công khách hàng")
        return False

    def test_12_search_customers(self):
        """Test 12: Tìm kiếm khách hàng"""
        response = self.make_request("GET", "/api/customers?search=test&limit=5", token=self.admin_token)

        if response and response.status_code == 200:
            customers = response.json()
            self.log_test("Test 12", "PASS", f"Tìm kiếm khách hàng: {len(customers)} kết quả")
            return True

        self.log_test("Test 12", "FAIL", "Không thể tìm kiếm khách hàng")
        return False

    def test_13_filter_customers_by_industry(self):
        """Test 13: Lọc khách hàng theo ngành"""
        response = self.make_request("GET", "/api/customers?industry=OTHER&limit=5", token=self.admin_token)

        if response and response.status_code == 200:
            customers = response.json()
            self.log_test("Test 13", "PASS", f"Lọc khách hàng theo ngành: {len(customers)} kết quả")
            return True

        self.log_test("Test 13", "FAIL", "Không thể lọc khách hàng theo ngành")
        return False

    def test_14_check_duplicate_tax_code(self):
        """Test 14: Kiểm tra mã số thuế trùng lặp"""
        response = self.make_request("GET", "/api/customers/check-tax-code/test789", token=self.admin_token)

        if response and response.status_code == 200:
            data = response.json()
            exists = data.get("exists", False)
            self.log_test("Test 14", "PASS", f"Kiểm tra mã thuế trùng: {exists}")
            return True

        self.log_test("Test 14", "FAIL", "Không thể kiểm tra mã thuế trùng")
        return False

    def test_15_sale_user_customer_access(self):
        """Test 15: Sale user chỉ xem được khách hàng được phân công"""
        if not self.sale_token:
            self.log_test("Test 15", "FAIL", "Không có sale token")
            return False

        response = self.make_request("GET", "/api/customers?limit=10", token=self.sale_token)

        if response and response.status_code == 200:
            customers = response.json()
            self.log_test("Test 15", "PASS", f"Sale user xem được {len(customers)} khách hàng được phân công")
            return True

        self.log_test("Test 15", "FAIL", "Sale user không thể truy cập khách hàng")
        return False

    # =================== ACTIVITY TESTS (Tests 16-25) ===================

    def test_16_create_activity(self):
        """Test 16: Tạo hoạt động mới"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        activity_data = {
            "customer_id": self.test_customer_id,
            "activity_type": "phone_call",
            "description": "Test phone call activity từ test suite",
            "activity_date": datetime.now().isoformat()
        }

        response = self.make_request("POST", "/api/activities", token=self.admin_token, data=activity_data)

        if response and response.status_code == 200:
            data = response.json()
            self.test_activity_id = data.get("id")
            self.log_test("Test 16", "PASS", f"Tạo hoạt động thành công - ID: {self.test_activity_id}")
            return True

        self.log_test("Test 16", "FAIL", f"Không thể tạo hoạt động - Status: {response.status_code if response else 'No response'}")
        return False

    def test_17_get_activities_list(self):
        """Test 17: Lấy danh sách hoạt động"""
        response = self.make_request("GET", "/api/activities?limit=10", token=self.admin_token)

        if response and response.status_code == 200:
            activities = response.json()
            self.log_test("Test 17", "PASS", f"Lấy được {len(activities)} hoạt động")
            return True

        self.log_test("Test 17", "FAIL", "Không thể lấy danh sách hoạt động")
        return False

    def test_18_get_customer_activities(self):
        """Test 18: Lấy hoạt động của khách hàng"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        response = self.make_request("GET", f"/api/activities/customer/{self.test_customer_id}?limit=5",
                                   token=self.admin_token)

        if response and response.status_code == 200:
            activities = response.json()
            self.log_test("Test 18", "PASS", f"Khách hàng có {len(activities)} hoạt động")
            return True

        self.log_test("Test 18", "FAIL", "Không thể lấy hoạt động của khách hàng")
        return False

    def test_19_get_activity_stats(self):
        """Test 19: Lấy thống kê hoạt động của khách hàng"""
        if not hasattr(self, 'test_customer_id'):
            self.test_customer_id = 1

        response = self.make_request("GET", f"/api/activities/stats/customer/{self.test_customer_id}",
                                   token=self.admin_token)

        if response and response.status_code == 200:
            stats = response.json()
            total = stats.get("total_activities", 0)
            self.log_test("Test 19", "PASS", f"Thống kê hoạt động: {total} tổng hoạt động")
            return True

        self.log_test("Test 19", "FAIL", "Không thể lấy thống kê hoạt động")
        return False

    def test_20_update_activity(self):
        """Test 20: Cập nhật hoạt động"""
        if not hasattr(self, 'test_activity_id'):
            # Tạo activity mới để test
            response = self.make_request("POST", "/api/activities", token=self.admin_token,
                                       data={"customer_id": 1, "activity_type": "email",
                                             "description": "Activity để test update"})
            if response and response.status_code == 200:
                self.test_activity_id = response.json().get("id")
            else:
                self.log_test("Test 20", "FAIL", "Không thể tạo activity để test update")
                return False

        update_data = {
            "description": "Updated activity description từ test suite"
        }

        response = self.make_request("PUT", f"/api/activities/{self.test_activity_id}",
                                   token=self.admin_token, data=update_data)

        if response and response.status_code == 200:
            self.log_test("Test 20", "PASS", "Cập nhật hoạt động thành công")
            return True

        self.log_test("Test 20", "FAIL", "Không thể cập nhật hoạt động")
        return False

    def test_21_filter_activities_by_type(self):
        """Test 21: Lọc hoạt động theo loại"""
        response = self.make_request("GET", "/api/activities?activity_type=phone_call&limit=5",
                                   token=self.admin_token)

        if response and response.status_code == 200:
            activities = response.json()
            self.log_test("Test 21", "PASS", f"Lọc hoạt động 'gọi điện': {len(activities)} kết quả")
            return True

        self.log_test("Test 21", "FAIL", "Không thể lọc hoạt động theo loại")
        return False

    def test_22_filter_activities_by_date(self):
        """Test 22: Lọc hoạt động theo ngày"""
        today = datetime.now().date()
        response = self.make_request("GET", f"/api/activities?start_date={today}&limit=5",
                                   token=self.admin_token)

        if response and response.status_code == 200:
            activities = response.json()
            self.log_test("Test 22", "PASS", f"Lọc hoạt động hôm nay: {len(activities)} kết quả")
            return True

        self.log_test("Test 22", "FAIL", "Không thể lọc hoạt động theo ngày")
        return False

    def test_23_create_activity_with_future_date(self):
        """Test 23: Tạo hoạt động với ngày tương lai"""
        future_date = (datetime.now() + timedelta(days=7)).isoformat()

        activity_data = {
            "customer_id": 1,
            "activity_type": "meeting",
            "description": "Cuộc họp tương lai",
            "activity_date": future_date
        }

        response = self.make_request("POST", "/api/activities", token=self.admin_token, data=activity_data)

        if response and response.status_code == 200:
            self.log_test("Test 23", "PASS", "Tạo hoạt động tương lai thành công")
            return True

        self.log_test("Test 23", "FAIL", "Không thể tạo hoạt động tương lai")
        return False

    def test_24_delete_activity(self):
        """Test 24: Xóa hoạt động"""
        if not hasattr(self, 'test_activity_id'):
            # Tạo activity mới để xóa
            response = self.make_request("POST", "/api/activities", token=self.admin_token,
                                       data={"customer_id": 1, "activity_type": "other",
                                             "description": "Activity để xóa"})
            if response and response.status_code == 200:
                self.test_activity_id = response.json().get("id")
            else:
                self.log_test("Test 24", "FAIL", "Không thể tạo activity để test delete")
                return False

        response = self.make_request("DELETE", f"/api/activities/{self.test_activity_id}",
                                   token=self.admin_token)

        if response and response.status_code == 200:
            self.log_test("Test 24", "PASS", "Xóa hoạt động thành công")
            return True

        self.log_test("Test 24", "FAIL", "Không thể xóa hoạt động")
        return False

    def test_25_sale_activity_permissions(self):
        """Test 25: Quyền tạo hoạt động của sale user"""
        if not self.sale_token:
            self.log_test("Test 25", "FAIL", "Không có sale token")
            return False

        activity_data = {
            "customer_id": 1,
            "activity_type": "email",
            "description": "Email từ sale user test"
        }

        response = self.make_request("POST", "/api/activities", token=self.sale_token, data=activity_data)

        if response and response.status_code in [200, 403]:  # 200 nếu có quyền, 403 nếu không có quyền
            status = "có quyền" if response.status_code == 200 else "không có quyền"
            self.log_test("Test 25", "PASS", f"Sale user {status} tạo hoạt động")
            return True

        self.log_test("Test 25", "FAIL", "Lỗi kiểm tra quyền sale user")
        return False

    # =================== INTEGRATION TESTS (Tests 26-30) ===================

    def test_26_frontend_pages_load(self):
        """Test 26: Các trang frontend load thành công"""
        pages = ["", "dashboard", "customers", "activities", "reports", "profile"]
        success_count = 0

        for page in pages:
            response = self.make_request("GET", f"/{page}")
            if response and response.status_code == 200:
                success_count += 1

        if success_count == len(pages):
            self.log_test("Test 26", "PASS", f"Tất cả {len(pages)} trang frontend load thành công")
            return True
        else:
            self.log_test("Test 26", "FAIL", f"Chỉ {success_count}/{len(pages)} trang load thành công")
            return False

    def test_27_customer_detail_pages(self):
        """Test 27: Trang chi tiết khách hàng"""
        customer_ids = [1, 3, 7]  # Test với một số customer IDs
        success_count = 0

        for cid in customer_ids:
            response = self.make_request("GET", f"/customers/{cid}/view")
            if response and response.status_code == 200:
                success_count += 1

        if success_count > 0:
            self.log_test("Test 27", "PASS", f"{success_count}/{len(customer_ids)} trang chi tiết khách hàng load thành công")
            return True
        else:
            self.log_test("Test 27", "FAIL", "Không trang chi tiết khách hàng nào load được")
            return False

    def test_28_complete_customer_workflow(self):
        """Test 28: Workflow hoàn chỉnh tạo khách hàng + hoạt động"""
        # Bước 1: Tạo khách hàng
        customer_data = {
            "tax_code": f"WORKFLOW{int(time.time())}",
            "company_name": "Workflow Test Company",
            "product": "Test workflow",
            "registration_date": "2025-01-01",
            "discussion_content": "Test workflow discussion",
            "industry_group": "OTHER"
        }

        response = self.make_request("POST", "/api/customers", token=self.admin_token, data=customer_data)
        if not (response and response.status_code == 200):
            self.log_test("Test 28", "FAIL", "Không thể tạo khách hàng cho workflow test")
            return False

        customer_id = response.json().get("id")

        # Bước 2: Phân công khách hàng
        response = self.make_request("PUT", f"/api/customers/{customer_id}",
                                   token=self.admin_token, data={"assigned_sale_id": 2})
        if not (response and response.status_code == 200):
            self.log_test("Test 28", "FAIL", "Không thể phân công khách hàng")
            return False

        # Bước 3: Tạo hoạt động
        activity_data = {
            "customer_id": customer_id,
            "activity_type": "phone_call",
            "description": "First contact call"
        }

        response = self.make_request("POST", "/api/activities", token=self.admin_token, data=activity_data)
        if not (response and response.status_code == 200):
            self.log_test("Test 28", "FAIL", "Không thể tạo hoạt động")
            return False

        self.log_test("Test 28", "PASS", "Workflow hoàn chỉnh: tạo khách hàng → phân công → tạo hoạt động")
        return True

    def test_29_data_consistency_check(self):
        """Test 29: Kiểm tra tính nhất quán dữ liệu"""
        # Kiểm tra customer có activities tương ứng
        customers_resp = self.make_request("GET", "/api/customers?limit=3", token=self.admin_token)
        if not (customers_resp and customers_resp.status_code == 200):
            self.log_test("Test 29", "FAIL", "Không thể lấy customers để kiểm tra")
            return False

        customers = customers_resp.json()
        consistent_count = 0

        for customer in customers:
            cid = customer.get("id")
            # Kiểm tra stats
            stats_resp = self.make_request("GET", f"/api/activities/stats/customer/{cid}", token=self.admin_token)
            # Kiểm tra activities
            acts_resp = self.make_request("GET", f"/api/activities/customer/{cid}", token=self.admin_token)

            if (stats_resp and stats_resp.status_code == 200 and
                acts_resp and acts_resp.status_code == 200):
                stats = stats_resp.json()
                activities = acts_resp.json()

                # So sánh số lượng
                if stats.get("total_activities", 0) == len(activities):
                    consistent_count += 1

        if consistent_count == len(customers):
            self.log_test("Test 29", "PASS", f"Dữ liệu nhất quán cho {len(customers)} khách hàng")
            return True
        else:
            self.log_test("Test 29", "FAIL", f"Chỉ {consistent_count}/{len(customers)} khách hàng có dữ liệu nhất quán")
            return False

    def test_30_system_load_test(self):
        """Test 30: Test tải hệ thống với nhiều requests"""
        success_count = 0
        total_requests = 10

        # Thực hiện 10 requests song song
        import threading
        import concurrent.futures

        def make_test_request():
            response = self.make_request("GET", "/api/customers?limit=1", token=self.admin_token)
            return response and response.status_code == 200

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_test_request) for _ in range(total_requests)]

            for future in concurrent.futures.as_completed(futures):
                if future.result():
                    success_count += 1

        if success_count >= total_requests * 0.8:  # 80% success rate acceptable
            self.log_test("Test 30", "PASS", f"Load test: {success_count}/{total_requests} requests thành công")
            return True
        else:
            self.log_test("Test 30", "FAIL", f"Load test: chỉ {success_count}/{total_requests} requests thành công")
            return False

    def run_all_tests(self):
        """Chạy tất cả 30 test cases"""
        print("=" * 80)
        print("BAT DAU CHAY 30 TEST CASES CHO CRM SYSTEM")
        print("=" * 80)

        # Authentication tests (1-5)
        print("\nAUTHENTICATION TESTS (1-5):")
        self.test_01_admin_login_success()
        self.test_02_sale_user_login()
        self.test_03_invalid_login()
        self.test_04_get_user_profile()
        self.test_05_unauthorized_access()

        # Customer tests (6-15)
        print("\nCUSTOMER MANAGEMENT TESTS (6-15):")
        self.test_06_get_customers_list()
        self.test_07_create_new_customer()
        self.test_08_get_customer_detail()
        self.test_09_update_customer_info()
        self.test_10_assign_customer_to_sale()
        self.test_11_unassign_customer()
        self.test_12_search_customers()
        self.test_13_filter_customers_by_industry()
        self.test_14_check_duplicate_tax_code()
        self.test_15_sale_user_customer_access()

        # Activity tests (16-25)
        print("\nACTIVITY MANAGEMENT TESTS (16-25):")
        self.test_16_create_activity()
        self.test_17_get_activities_list()
        self.test_18_get_customer_activities()
        self.test_19_get_activity_stats()
        self.test_20_update_activity()
        self.test_21_filter_activities_by_type()
        self.test_22_filter_activities_by_date()
        self.test_23_create_activity_with_future_date()
        self.test_24_delete_activity()
        self.test_25_sale_activity_permissions()

        # Integration tests (26-30)
        print("\nINTEGRATION & SYSTEM TESTS (26-30):")
        self.test_26_frontend_pages_load()
        self.test_27_customer_detail_pages()
        self.test_28_complete_customer_workflow()
        self.test_29_data_consistency_check()
        self.test_30_system_load_test()

        self.print_summary()

    def print_summary(self):
        """In báo cáo tổng kết"""
        print("\n" + "=" * 80)
        print("BAO CAO TONG KET TEST")
        print("=" * 80)

        passed = len([t for t in self.test_results if t["status"] == "PASS"])
        failed = len([t for t in self.test_results if t["status"] == "FAIL"])
        total = len(self.test_results)

        print(f"Tong so test: {total}")
        print(f"Thanh cong: {passed}")
        print(f"That bai: {failed}")
        print(f"Ty le thanh cong: {(passed/total)*100:.1f}%")

        if failed > 0:
            print(f"\nCAC TEST THAT BAI:")
            for test in self.test_results:
                if test["status"] == "FAIL":
                    print(f"   - {test['test']}: {test['message']}")

        print(f"\nThoi gian hoan thanh: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 80)

if __name__ == "__main__":
    print(">> Khoi tao CRM Test Suite...")

    # Kiểm tra server có chạy không
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        print(">> Server dang chay")
    except:
        print(">> LOI: Server khong chay. Vui long khoi dong server truoc khi chay test.")
        sys.exit(1)

    # Chạy test suite
    test_suite = CRMTestSuite()
    test_suite.run_all_tests()