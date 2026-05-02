"""
Locust performance test script for Flask REST API
Features:
  - Correlation: JWT tokens obtained from login are used in subsequent requests
  - Parameterization: Test data is loaded from config.json
  - Realistic user scenarios with think time
  - Multiple test users with different request patterns
"""

import json
import random
import sys
import os
from locust import HttpUser, task, between, TaskSet, events
from locust.contrib.fasthttp import FastHttpUser
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration from JSON file
CONFIG = None


def load_config(config_file='config.json'):
    """Load test configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Config file '{config_file}' not found")
        raise
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in config file '{config_file}'")
        raise


@events.init_command_line_parser.add_listener
def add_data_config_parser(parser):
    parser.add_argument(
        '--perf-data-config',
        dest='perf_data_config',
        help='Path to JSON data config file',
        default=None,
    )


@events.init.add_listener
def on_locust_init(environment, **kwargs):
    global CONFIG
    config_file = getattr(environment.parsed_options, 'perf_data_config', None)
    if not config_file:
        config_file = os.environ.get('LOCUST_CONFIG', 'config.json')
    CONFIG = load_config(config_file)
    if not getattr(environment.parsed_options, 'host', None):
        APIUser.host = CONFIG['host']
        APIFastUser.host = CONFIG['host']
    if 'think_time_range' in CONFIG:
        APIUser.wait_time = between(CONFIG['think_time_range'][0], CONFIG['think_time_range'][1])
        APIFastUser.wait_time = between(CONFIG['think_time_range'][0], CONFIG['think_time_range'][1])


class APIUserTasks(TaskSet):
    """Task set for API user behavior"""

    def on_start(self):
        """Called when a user starts - performs login to get JWT token (correlation)"""
        self.token = None
        self.product_ids = []
        self.login()

    def login(self):
        """Login endpoint - obtains JWT token for correlation"""
        user_creds = random.choice(CONFIG['test_users'])
        response = self.client.post(
            '/api/auth/login',
            json={
                'username': user_creds['username'],
                'password': user_creds['password']
            },
            timeout=CONFIG['request_timeout'],
            name='/api/auth/login'
        )
        if response.status_code == 200:
            self.token = response.json().get('access_token')
            logger.info(f"User {user_creds['username']} logged in successfully")
        else:
            logger.error(f"Login failed with status {response.status_code}")

    def get_headers(self):
        """Get headers with JWT token for authenticated requests"""
        return {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }

    @task(20)
    def get_products_list(self):
        """Task: Get list of all products - High weight (20)"""
        headers = self.get_headers()
        skip = random.randint(0, 10)
        limit = random.randint(10, 50)
        response = self.client.get(
            f'/api/products?skip={skip}&limit={limit}',
            headers=headers,
            timeout=CONFIG['request_timeout'],
            name='/api/products?skip=[int]&limit=[int]'
        )
        if response.status_code == 200:
            products = response.json().get('products', [])
            # Store product IDs for later use in other tasks (correlation)
            self.product_ids = [p['id'] for p in products]

    @task(15)
    def get_product_detail(self):
        """Task: Get single product details - Medium weight (15)"""
        if not self.product_ids:
            return
        product_id = random.choice(self.product_ids)
        headers = self.get_headers()
        self.client.get(
            f'/api/products/{product_id}',
            headers=headers,
            timeout=CONFIG['request_timeout'],
            name='/api/products/[int]'
        )

    @task(10)
    def create_product(self):
        """Task: Create new product with parameterized payload - Medium weight (10)"""
        headers = self.get_headers()
        payload = random.choice(CONFIG['product_payloads'])
        response = self.client.post(
            '/api/products',
            json=payload,
            headers=headers,
            timeout=CONFIG['request_timeout'],
            name='/api/products [POST]'
        )
        if response.status_code == 201:
            created_product = response.json()
            # Store the created product ID for later use (correlation)
            self.product_ids.append(created_product['id'])
            logger.debug(f"Created product with ID: {created_product['id']}")

    @task(10)
    def update_product(self):
        """Task: Update existing product with parameterized payload - Medium weight (10)"""
        if not self.product_ids:
            return
        product_id = random.choice(self.product_ids)
        headers = self.get_headers()
        payload = random.choice(CONFIG['product_update_payloads'])
        # Randomly choose between PUT and PATCH
        method = random.choice(['PUT', 'PATCH'])
        if method == 'PUT':
            # For PUT, we need all required fields
            update_payload = random.choice(CONFIG['product_payloads']).copy()
            self.client.put(
                f'/api/products/{product_id}',
                json=update_payload,
                headers=headers,
                timeout=CONFIG['request_timeout'],
                name='/api/products/[int] [PUT]'
            )
        else:
            # For PATCH, send partial update
            self.client.patch(
                f'/api/products/{product_id}',
                json=payload,
                headers=headers,
                timeout=CONFIG['request_timeout'],
                name='/api/products/[int] [PATCH]'
            )

    @task(5)
    def delete_product(self):
        """Task: Delete product - Low weight (5)"""
        # Create a product first, then delete it to avoid deleting existing products
        create_payload = random.choice(CONFIG['product_payloads'])
        headers = self.get_headers()
        # Create product
        create_response = self.client.post(
            '/api/products',
            json=create_payload,
            headers=headers,
            timeout=CONFIG['request_timeout'],
            name='/api/products [POST]'
        )
        if create_response.status_code == 201:
            product_id = create_response.json()['id']
            # Delete the created product
            self.client.delete(
                f'/api/products/{product_id}',
                headers=headers,
                timeout=CONFIG['request_timeout'],
                name='/api/products/[int] [DELETE]'
            )

    @task(3)
    def register_user(self):
        """Task: Register new user - Low weight (3)"""
        username = f"testuser_{random.randint(1000, 9999)}"
        password = f"password_{random.randint(1000, 9999)}"
        self.client.post(
            '/api/auth/register',
            json={
                'username': username,
                'password': password
            },
            timeout=CONFIG['request_timeout'],
            name='/api/auth/register [POST]'
        )

    @task(2)
    def health_check(self):
        """Task: Health check - Minimal weight (2)"""
        self.client.get(
            '/api/health',
            timeout=CONFIG['request_timeout'],
            name='/api/health'
        )


class APIUser(HttpUser):
    """Regular HTTP User for performance testing"""

    host = None
    tasks = [APIUserTasks]
    wait_time = between(1, 1)

    def on_start(self):
        """Initialize user"""
        pass


class APIFastUser(FastHttpUser):
    """Fast HTTP User for high-throughput testing"""

    host = None
    tasks = [APIUserTasks]
    wait_time = between(1, 1)

    def on_start(self):
        """Initialize user"""
        pass


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    logger.info(f"Starting load test against {CONFIG['host']}")
    logger.info(f"Test configuration loaded from config.json")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops"""
    logger.info("Load test completed")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length,
               response, context, exception, **kwargs):
    """Called after each request to log responses"""
    url = None
    if response is not None:
        # requests-based response holds url on the request object
        req = getattr(response, 'request', None)
        if req is not None:
            url = getattr(req, 'url', None)
        if url is None:
            url = getattr(response, 'url', None)
    if url is None and isinstance(context, dict):
        url = context.get('url')
    if exception:
        logger.error(f"Request failed: {request_type} {name} - {exception} - url={url}")
    else:
        status = getattr(response, 'status_code', None)
        logger.info(f"Request completed: {request_type} {name} - status={status} - url={url}")
