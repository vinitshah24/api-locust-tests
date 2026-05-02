"""
Advanced examples and customization patterns for Locust performance testing
This file contains examples of advanced features that can be incorporated
into the main locustfile.py
"""

import json
import random
import os
from pathlib import Path
from locust import HttpUser, task, between, TaskSet, events
from datetime import datetime
import csv
import logging
from products_perf_test import APIFastUser, APIUser

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
CONFIG = None
API_BASE_PATH = None


def load_config(config_file: str):
    """Load test configuration from JSON file."""
    path = Path(config_file)
    if not path.is_absolute():
        path = BASE_DIR.joinpath(config_file)
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def get_default_user():
    if CONFIG is None:
        raise ValueError("Locust config is not loaded yet. Set --config or LOCUST_CONFIG before running.")
    if "default_user" not in CONFIG:
        raise ValueError("Missing 'default_user' in Locust config JSON.")
    return CONFIG["default_user"]


def get_csv_path():
    if CONFIG is None:
        raise ValueError("Locust config is not loaded yet. Set --config or LOCUST_CONFIG before running.")
    if "csv_data_file" not in CONFIG:
        raise ValueError("Missing 'csv_data_file' in Locust config JSON.")
    csv_file = CONFIG["csv_data_file"]
    path = Path(csv_file)
    if not path.is_absolute():
        path = BASE_DIR.joinpath(csv_file)
    return path


def get_full_api_path(path: str):
    if API_BASE_PATH is None:
        raise ValueError("API base path is not configured. Ensure 'api_base_path' exists in the JSON config.")
    return f"{API_BASE_PATH}{path}"


@events.init_command_line_parser.add_listener
def add_config_parser(parser):
    parser.add_argument(
        "--perf-flow-data-config",
        dest="perf_flow_data_config",
        help="Path to JSON config file",
        default=None,
    )


@events.init.add_listener
def on_locust_init(environment, **kwargs):
    global CONFIG, API_BASE_PATH
    config_file = getattr(environment.parsed_options, "perf_flow_data_config", None)
    if not config_file:
        config_file = os.environ.get("LOCUST_CONFIG")
    if not config_file:
        raise ValueError("Please specify the JSON config file with --perf-flow-data-config or LOCUST_CONFIG.")
    CONFIG = load_config(config_file)
    if "api_base_path" not in CONFIG:
        raise ValueError("Missing 'api_base_path' in Locust config JSON.")
    API_BASE_PATH = CONFIG["api_base_path"]
    if not getattr(environment.parsed_options, "host", None):
        if "host" not in CONFIG:
            raise ValueError("Missing 'host' in Locust config JSON.")
        APIUser.host = CONFIG["host"]
        APIFastUser.host = CONFIG["host"]


# ============================================================================
# EXAMPLE 1: Advanced Correlation - Multi-step Transaction Flow
# ============================================================================

class AdvancedCorrelationExample(TaskSet):
    """
    Example of advanced correlation where data from one request
    is captured and used in multiple subsequent requests
    """

    def on_start(self):
        self.token = None
        self.user_id = None
        self.product_ids = []
        self.cart_id = None
        self.auth_headers = {}

    def login_and_extract_user_id(self):
        """Login and extract user ID from response for correlation"""
        user = get_default_user()
        response = self.client.post(
            get_full_api_path("/auth/login"),
            json={"username": user["username"], "password": user["password"]}
        )
        if response.status_code == 200:
            data = response.json()
            self.token = data.get("access_token")
            # Extract user ID if available in response
            self.user_id = data.get("user_id")
            self.auth_headers = {"Authorization": f"Bearer {self.token}"}

    @task
    def create_and_use_product(self):
        """
        Advanced correlation: Create product, use it in multiple operations,
        then clean up
        """
        # Step 1: Create product
        product_data = {
            "name": f"Product_{random.randint(1000, 9999)}",
            "description": "Test product for advanced correlation",
            "price": round(random.uniform(10, 1000), 2),
            "quantity": random.randint(1, 100)
        }
        create_response = self.client.post(
            get_full_api_path("/products"),
            json=product_data,
            headers=self.auth_headers
        )
        if create_response.status_code == 201:
            product = create_response.json()
            product_id = product["id"]
            # Step 2: Use the created product ID in subsequent requests
            # Get product details
            self.client.get(
                get_full_api_path(f"/products/{product_id}"),
                headers=self.auth_headers
            )
            # Step 3: Update the product
            update_data = {"price": round(product["price"] * 1.1, 2)}
            self.client.patch(
                get_full_api_path(f"/products/{product_id}"),
                json=update_data,
                headers=self.auth_headers
            )
            # Step 4: Use the product in another operation (simulated)
            # This could be adding to cart, creating an order, etc.
            # Step 5: Clean up - delete the product
            self.client.delete(
                get_full_api_path(f"/products/{product_id}"),
                headers=self.auth_headers
            )


# ============================================================================
# EXAMPLE 2: Data Parameterization from CSV
# ============================================================================

class CSVParameterizationExample(TaskSet):
    """
    Example of loading test data from CSV file for parameterization
    Useful for large datasets or data-driven testing
    """

    test_data = []

    def on_start(self):
        # Load CSV data once
        if not self.test_data:
            self.load_csv_data(get_csv_path())
        self.token = None
        self.login()

    @staticmethod
    def load_csv_data(filename):
        """Load test data from CSV file"""
        try:
            path = Path(filename)
            with path.open("r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                CSVParameterizationExample.test_data = list(reader)
                logger.info(f"Loaded {len(CSVParameterizationExample.test_data)} rows from {path}")
        except FileNotFoundError:
            logger.warning(f"CSV file {filename} not found")

    def login(self):
        user = get_default_user()
        response = self.client.post(get_full_api_path("/auth/login"),
            json={"username": user["username"], "password": user["password"]}
        )
        if response.status_code == 200:
            self.token = response.json().get("access_token")

    def get_headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    @task
    def create_product_from_csv(self):
        """Create products using data from CSV"""
        if not self.test_data:
            return
        # Randomly select a row from CSV data
        row = random.choice(self.test_data)
        payload = {
            "name": row.get("name"),
            "description": row.get("description"),
            "price": float(row.get("price", 0)),
            "quantity": int(row.get("quantity", 0))
        }
        self.client.post(
            get_full_api_path("/products"),
            json=payload,
            headers=self.get_headers()
        )


# ============================================================================
# EXAMPLE 3: Dynamic Think Time Based on Request Type
# ============================================================================

class DynamicThinkTimeExample(TaskSet):
    """
    Example of varying think time based on the type of request
    Simulates more realistic user behavior
    """

    def __init__(self, parent):
        super().__init__(parent)
        self.token = None
        self.last_request_time = None

    def wait_appropriate_time(self, request_type):
        """
        Wait an appropriate amount of time based on request type
        - Browse requests: longer think time
        - Checkout requests: shorter think time (urgency)
        """
        if request_type == "browse":
            think_time = random.uniform(3, 8)  # 3-8 seconds
        elif request_type == "search":
            think_time = random.uniform(2, 4)  # 2-4 seconds
        elif request_type == "checkout":
            think_time = random.uniform(0.5, 2)  # 0.5-2 seconds
        else:
            think_time = random.uniform(1, 5)
        self.wait_time = between(think_time, think_time)

    @task
    def browse_products(self):
        """Browse products - longer think time"""
        self.wait_appropriate_time("browse")
        headers = {"Authorization": f"Bearer {self.token}"}
        self.client.get(get_full_api_path("/products"), headers=headers)


# ============================================================================
# EXAMPLE 4: Custom Assertions and Error Handling
# ============================================================================

class CustomAssertionsExample(TaskSet):
    """
    Example of adding custom assertions to validate API responses
    beyond just HTTP status codes
    """

    def on_start(self):
        self.token = None
        self.login()

    def login(self):
        user = get_default_user()
        response = self.client.post(get_full_api_path("/auth/login"),
            json={"username": user["username"], "password": user["password"]}
        )
        if response.status_code == 200:
            self.token = response.json().get("access_token")

    def get_headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    @task
    def create_product_with_assertions(self):
        """Create product with detailed assertions"""
        payload = {
            "name": "Test Product",
            "description": "Test Description",
            "price": 99.99,
            "quantity": 10
        }
        response = self.client.post(
            get_full_api_path("/products"),
            json=payload,
            headers=self.get_headers()
        )
        # Custom assertion: Check status code
        if response.status_code != 201:
            response.failure(f"Expected 201, got {response.status_code}")
            return
        try:
            data = response.json()
            # Custom assertion: Check response fields exist
            required_fields = ["id", "name", "description", "price", "quantity"]
            for field in required_fields:
                if field not in data:
                    response.failure(f"Missing field: {field}")
                    return
            # Custom assertion: Check data types
            if not isinstance(data["id"], int):
                response.failure(f"Expected id to be int, got {type(data['id'])}")
            if not isinstance(data["price"], (int, float)):
                response.failure(f"Expected price to be number, got {type(data['price'])}")
            # Custom assertion: Check data values
            if data["price"] != payload["price"]:
                response.failure(f"Price mismatch: {data['price']} != {payload['price']}")
            logger.debug(f"Product created successfully with ID: {data['id']}")
        except json.JSONDecodeError:
            response.failure("Response is not valid JSON")


# ============================================================================
# EXAMPLE 5: Sequential Scenario - Realistic User Journey
# ============================================================================

class SequentialScenarioExample(TaskSet):
    """
    Example of a sequential scenario that mimics a real user journey:
    1. Browse products
    2. View product details
    3. Search for specific product
    4. Add to cart (simulated)
    5. Checkout (simulated)
    """

    def on_start(self):
        self.token = None
        self.product_ids = []
        self.login()

    def login(self):
        user = get_default_user()
        response = self.client.post(get_full_api_path("/auth/login"),
            json={"username": user["username"], "password": user["password"]}
        )
        if response.status_code == 200:
            self.token = response.json().get("access_token")

    def get_headers(self):
        return {"Authorization": f"Bearer {self.token}"}

    @task
    def user_journey(self):
        """Execute complete user journey"""
        headers = self.get_headers()
        # Step 1: Browse products (with pagination)
        browse_response = self.client.get(
            get_full_api_path("/products?skip=0&limit=10"),
            headers=headers,
            name="/api/products?skip=[int]&limit=[int]"
        )
        if browse_response.status_code == 200:
            products = browse_response.json().get("products", [])
            if products:
                self.product_ids = [p["id"] for p in products]
                # Step 2: View details of first product
                if self.product_ids:
                    detail_response = self.client.get(
                        get_full_api_path(f"/products/{self.product_ids[0]}"),
                        headers=headers,
                        name="/api/products/[int]"
                    )
                    if detail_response.status_code == 200:
                        # Step 3: Could add to cart (if endpoint exists)
                        # Step 4: View another product
                        if len(self.product_ids) > 1:
                            self.client.get(
                                get_full_api_path(f"/products/{self.product_ids[1]}"),
                                headers=headers,
                                name="/api/products/[int]"
                            )


# ============================================================================
# EXAMPLE 6: Custom Event Listeners for Metrics
# ============================================================================

class CustomMetricsCollector:
    """
    Custom metrics collector to track specific events during load test
    """

    @staticmethod
    def request_event_listener(request_type, name, response_time, response_length, response, context, exception, **kwargs):
        """
        Custom event listener to log and analyze requests
        """
        if exception:
            logger.error(f"Request failed: {name} - Exception: {exception}")

        if response.status_code >= 400:
            logger.warning(f"HTTP {response.status_code}: {name}")

        # Log slow requests
        if response_time > 2000:  # More than 2 seconds
            logger.warning(f"Slow request: {name} ({response_time}ms)")


# ============================================================================
# CSV Sample File Creation
# ============================================================================

def create_sample_csv():
    """Create a sample CSV file for parameterization"""
    csv_data = [
        {
            "name": "Gaming Laptop",
            "description": "High-performance gaming laptop",
            "price": "2499.99",
            "quantity": "5"
        },
        {
            "name": "Wireless Mouse",
            "description": "Ergonomic wireless mouse",
            "price": "49.99",
            "quantity": "50"
        },
        {
            "name": "Monitor",
            "description": "4K UHD Monitor",
            "price": "799.99",
            "quantity": "10"
        }
    ]
    csv_path = get_csv_path()
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fieldnames = ["name", "description", "price", "quantity"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_data)

    print(f"Created {csv_path}")


if __name__ == "__main__":
    create_sample_csv()
