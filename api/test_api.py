"""
Test script for the Flask REST API
Run this to test all endpoints
"""

import requests
import json
import sys

BASE_URL = "http://localhost:5000"

class APITester:
    def __init__(self):
        self.token = None
        self.base_url = BASE_URL

    def print_response(self, response, title):
        print(f"\n{'='*60}")
        print(f"{title}")
        print(f"{'='*60}")
        print(f"Status Code: {response.status_code}")
        try:
            print("Response:", json.dumps(response.json(), indent=2))
        except:
            print("Response:", response.text)

    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{self.base_url}/api/health")
        self.print_response(response, "Health Check")
        assert response.status_code == 200, "Health check failed"

    def test_login(self):
        """Test login and get JWT token"""
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"username": "testuser", "password": "testpassword123"}
        )
        self.print_response(response, "Login")
        assert response.status_code == 200, "Login failed"
        self.token = response.json()["access_token"]

    def test_register(self):
        """Test user registration"""
        response = requests.post(
            f"{self.base_url}/api/auth/register",
            json={"username": "testuser123", "password": "pass123"}
        )
        self.print_response(response, "Register New User")
        assert response.status_code == 201, "Registration failed"

    def test_invalid_login(self):
        """Test login with invalid credentials"""
        response = requests.post(
            f"{self.base_url}/api/auth/login",
            json={"username": "invalid", "password": "wrong"}
        )
        self.print_response(response, "Login with Invalid Credentials")
        assert response.status_code == 401, "Should reject invalid credentials"

    def test_get_products(self):
        """Test getting all products"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{self.base_url}/api/products", headers=headers)
        self.print_response(response, "Get All Products")
        assert response.status_code == 200, "Get products failed"

    def test_get_product(self):
        """Test getting a specific product"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{self.base_url}/api/products/1", headers=headers)
        self.print_response(response, "Get Product by ID (1)")
        assert response.status_code == 200, "Get product failed"

    def test_get_product_not_found(self):
        """Test getting a non-existent product"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.get(f"{self.base_url}/api/products/999", headers=headers)
        self.print_response(response, "Get Non-existent Product")
        assert response.status_code == 404, "Should return 404 for non-existent product"

    def test_create_product(self):
        """Test creating a new product"""
        headers = {"Authorization": f"Bearer {self.token}"}
        product_data = {
            "name": "Test Product",
            "description": "This is a test product",
            "price": 99.99,
            "quantity": 5
        }
        response = requests.post(
            f"{self.base_url}/api/products",
            headers=headers,
            json=product_data
        )
        self.print_response(response, "Create Product")
        assert response.status_code == 201, "Create product failed"

    def test_create_product_invalid(self):
        """Test creating a product with invalid data"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.post(
            f"{self.base_url}/api/products",
            headers=headers,
            json={"name": "Invalid Product"}  # Missing required fields
        )
        self.print_response(response, "Create Product (Invalid Data)")
        assert response.status_code == 400, "Should reject invalid product"

    def test_update_product_patch(self):
        """Test partial update using PATCH"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.patch(
            f"{self.base_url}/api/products/1",
            headers=headers,
            json={"price": 1299.99, "quantity": 8}
        )
        self.print_response(response, "Update Product (PATCH - Partial Update)")
        assert response.status_code == 200, "Update product failed"

    def test_update_product_put(self):
        """Test full update using PUT"""
        headers = {"Authorization": f"Bearer {self.token}"}
        response = requests.put(
            f"{self.base_url}/api/products/2",
            headers=headers,
            json={
                "name": "Updated Mouse",
                "description": "Updated wireless mouse",
                "price": 39.99,
                "quantity": 45
            }
        )
        self.print_response(response, "Update Product (PUT - Full Update)")
        assert response.status_code == 200, "Update product failed"

    def test_delete_product(self):
        """Test deleting a product"""
        # First create a product to delete
        headers = {"Authorization": f"Bearer {self.token}"}
        create_response = requests.post(
            f"{self.base_url}/api/products",
            headers=headers,
            json={
                "name": "Product to Delete",
                "description": "Will be deleted",
                "price": 9.99,
                "quantity": 1
            }
        )
        product_id = create_response.json()["id"]

        # Now delete it
        response = requests.delete(f"{self.base_url}/api/products/{product_id}", headers=headers)
        self.print_response(response, "Delete Product")
        assert response.status_code == 200, "Delete product failed"

    def test_unauthorized_access(self):
        """Test accessing protected endpoint without token"""
        response = requests.get(f"{self.base_url}/api/products")
        self.print_response(response, "Unauthorized Access (No Token)")
        assert response.status_code == 401, "Should require authentication"

    def test_invalid_token(self):
        """Test accessing with invalid token"""
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = requests.get(f"{self.base_url}/api/products", headers=headers)
        self.print_response(response, "Invalid Token")
        assert response.status_code == 401, "Should reject invalid token"

    def run_all_tests(self):
        """Run all tests"""
        try:
            print("\n" + "="*60)
            print("FLASK API TEST SUITE")
            print("="*60)

            self.test_health_check()
            self.test_login()
            self.test_register()
            self.test_invalid_login()
            self.test_unauthorized_access()
            self.test_invalid_token()
            self.test_get_products()
            self.test_get_product()
            self.test_get_product_not_found()
            self.test_create_product()
            self.test_create_product_invalid()
            self.test_update_product_patch()
            self.test_update_product_put()
            self.test_delete_product()

            print("\n" + "="*60)
            print("✓ ALL TESTS PASSED!")
            print("="*60 + "\n")

        except AssertionError as e:
            print(f"\n❌ TEST FAILED: {e}\n")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ ERROR: {e}\n")
            sys.exit(1)


if __name__ == "__main__":
    print("\nMake sure the Flask API is running on http://localhost:5000")
    print("Run: python app.py")

    tester = APITester()
    tester.run_all_tests()
