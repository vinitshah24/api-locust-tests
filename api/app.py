"""
Flask REST API for testing
Includes Products endpoints and JWT authentication
"""

from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from flasgger import Flasgger, swag_from
from datetime import timedelta
from functools import wraps
import json

app = Flask(__name__)

# Configuration
app.config['JWT_SECRET_KEY'] = 'your-secret-key-change-this-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=30)

# Initialize extensions
jwt = JWTManager(app)
CORS(app)

# Initialize Swagger/Flasgger
swagger = Flasgger(app, template={
    "swagger": "2.0",
    "info": {
        "title": "Products API",
        "version": "1.0.0",
        "description": "REST API for managing products with JWT authentication",
        "contact": {
            "name": "API Support"
        }
    },
    "basePath": "/api",
    "schemes": ["http", "https"],
    "securityDefinitions": {
        "Bearer": {
            "type": "apiKey",
            "name": "Authorization",
            "in": "header",
            "description": "JWT Authorization header using the Bearer scheme. Example: 'Bearer {token}'"
        }
    }
})

# In-memory storage for products
products_db = {
    1: {
        'id': 1,
        'name': 'Laptop',
        'description': 'High-performance laptop',
        'price': 999.99,
        'quantity': 10
    },
    2: {
        'id': 2,
        'name': 'Mouse',
        'description': 'Wireless mouse',
        'price': 29.99,
        'quantity': 50
    },
    3: {
        'id': 3,
        'name': 'Keyboard',
        'description': 'Mechanical keyboard',
        'price': 79.99,
        'quantity': 25
    }
}

# Counter for next product ID
next_product_id = 4

# In-memory user storage for testing
users_db = {
    'testuser': 'testpassword123',
    'admin': 'admin123'
}


# ==================== Authentication Endpoints ====================

@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    Authenticate user and return JWT token
    ---
    tags:
      - Authentication
    summary: User Login
    description: Authenticate with username and password to get a JWT token valid for 30 minutes
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        description: User credentials
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: testuser
            password:
              type: string
              example: testpassword123
    responses:
      200:
        description: Successfully authenticated
        schema:
          type: object
          properties:
            access_token:
              type: string
              description: JWT token to use for authenticated requests
            expires_in:
              type: integer
              description: Token expiration time in seconds (1800 = 30 minutes)
            token_type:
              type: string
              example: Bearer
      400:
        description: Missing username or password
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Invalid credentials
        schema:
          type: object
          properties:
            message:
              type: string
    """
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing username or password'}), 400

    username = data.get('username')
    password = data.get('password')

    # Check credentials
    if username not in users_db or users_db[username] != password:
        return jsonify({'message': 'Invalid credentials'}), 401

    # Create JWT token
    access_token = create_access_token(identity=username)

    return jsonify({
        'access_token': access_token,
        'expires_in': 1800,  # 30 minutes in seconds
        'token_type': 'Bearer'
    }), 200


@app.route('/api/auth/register', methods=['POST'])
def register():
    """
    Register a new user (for testing purposes)
    ---
    tags:
      - Authentication
    summary: User Registration
    description: Register a new user account
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        description: New user credentials
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: newuser
            password:
              type: string
              example: password123
    responses:
      201:
        description: User registered successfully
        schema:
          type: object
          properties:
            message:
              type: string
      400:
        description: Missing username or password
        schema:
          type: object
          properties:
            message:
              type: string
      409:
        description: User already exists
        schema:
          type: object
          properties:
            message:
              type: string
    """
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Missing username or password'}), 400

    username = data.get('username')
    password = data.get('password')

    if username in users_db:
        return jsonify({'message': 'User already exists'}), 409

    users_db[username] = password

    return jsonify({'message': 'User registered successfully'}), 201


# ==================== Products Endpoints ====================

@app.route('/api/products', methods=['GET'])
@jwt_required()
def get_products():
    """
    List all products
    ---
    tags:
      - Products
    summary: Get All Products
    description: Retrieve a list of all products with pagination support
    security:
      - Bearer: []
    parameters:
      - in: query
        name: skip
        type: integer
        default: 0
        description: Number of products to skip for pagination
      - in: query
        name: limit
        type: integer
        default: 100
        description: Maximum number of products to return
    produces:
      - application/json
    responses:
      200:
        description: Successfully retrieved products
        schema:
          type: object
          properties:
            products:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  name:
                    type: string
                  description:
                    type: string
                  price:
                    type: number
                  quantity:
                    type: integer
            total:
              type: integer
            skip:
              type: integer
            limit:
              type: integer
      401:
        description: Unauthorized - Token missing or invalid
    """
    skip = request.args.get('skip', 0, type=int)
    limit = request.args.get('limit', 100, type=int)

    all_products = list(products_db.values())
    total = len(all_products)

    paginated_products = all_products[skip:skip + limit]

    return jsonify({
        'products': paginated_products,
        'total': total,
        'skip': skip,
        'limit': limit
    }), 200


@app.route('/api/products/<int:product_id>', methods=['GET'])
@jwt_required()
def get_product(product_id):
    """
    Retrieve a specific product by ID
    ---
    tags:
      - Products
    summary: Get Product by ID
    description: Retrieve a single product by its ID
    security:
      - Bearer: []
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
        description: The product ID
    produces:
      - application/json
    responses:
      200:
        description: Successfully retrieved product
        schema:
          type: object
          properties:
            id:
              type: integer
            name:
              type: string
            description:
              type: string
            price:
              type: number
            quantity:
              type: integer
      401:
        description: Unauthorized - Token missing or invalid
      404:
        description: Product not found
        schema:
          type: object
          properties:
            message:
              type: string
    """
    if product_id not in products_db:
        return jsonify({'message': 'Product not found'}), 404

    return jsonify(products_db[product_id]), 200


@app.route('/api/products', methods=['POST'])
@jwt_required()
def create_product():
    """
    Create a new product
    ---
    tags:
      - Products
    summary: Create Product
    description: Create a new product with the provided details
    security:
      - Bearer: []
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: body
        name: body
        description: Product data to create
        required: true
        schema:
          type: object
          required:
            - name
            - description
            - price
            - quantity
          properties:
            name:
              type: string
              example: Monitor
            description:
              type: string
              example: 4K Monitor
            price:
              type: number
              example: 399.99
            quantity:
              type: integer
              example: 15
    responses:
      201:
        description: Product created successfully
        schema:
          type: object
          properties:
            id:
              type: integer
            name:
              type: string
            description:
              type: string
            price:
              type: number
            quantity:
              type: integer
      400:
        description: Bad request - missing or invalid fields
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Unauthorized - Token missing or invalid
    """
    global next_product_id

    data = request.get_json()

    if not data:
        return jsonify({'message': 'Request body is required'}), 400

    # Validate required fields
    required_fields = ['name', 'description', 'price', 'quantity']
    if not all(field in data for field in required_fields):
        return jsonify({
            'message': 'Missing required fields',
            'required': required_fields
        }), 400

    # Validate data types
    try:
        price = float(data['price'])
        quantity = int(data['quantity'])
    except (ValueError, TypeError):
        return jsonify({'message': 'Invalid price or quantity format'}), 400

    if price < 0 or quantity < 0:
        return jsonify({'message': 'Price and quantity must be non-negative'}), 400

    # Create new product
    new_product = {
        'id': next_product_id,
        'name': str(data['name']),
        'description': str(data['description']),
        'price': price,
        'quantity': quantity
    }

    products_db[next_product_id] = new_product
    next_product_id += 1

    return jsonify(new_product), 201


@app.route('/api/products/<int:product_id>', methods=['PUT', 'PATCH'])
@jwt_required()
def update_product(product_id):
    """
    Update an existing product
    ---
    tags:
      - Products
    summary: Update Product
    description: Update an existing product. Use PUT for full replacement (all fields required) or PATCH for partial update (only changed fields required)
    security:
      - Bearer: []
    consumes:
      - application/json
    produces:
      - application/json
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
        description: The product ID to update
      - in: body
        name: body
        description: Product data to update (all fields required for PUT, optional for PATCH)
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
              example: Gaming Laptop
            description:
              type: string
              example: High-performance gaming laptop
            price:
              type: number
              example: 1299.99
            quantity:
              type: integer
              example: 8
    responses:
      200:
        description: Product updated successfully
        schema:
          type: object
          properties:
            id:
              type: integer
            name:
              type: string
            description:
              type: string
            price:
              type: number
            quantity:
              type: integer
      400:
        description: Bad request - invalid data or missing required fields for PUT
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Unauthorized - Token missing or invalid
      404:
        description: Product not found
        schema:
          type: object
          properties:
            message:
              type: string
    """
    if product_id not in products_db:
        return jsonify({'message': 'Product not found'}), 404

    data = request.get_json()

    if not data:
        return jsonify({'message': 'Request body is required'}), 400

    product = products_db[product_id]

    # For PUT, all fields are required; for PATCH, they're optional
    if request.method == 'PUT':
        required_fields = ['name', 'description', 'price', 'quantity']
        if not all(field in data for field in required_fields):
            return jsonify({
                'message': 'Missing required fields',
                'required': required_fields
            }), 400

    # Update fields if provided
    if 'name' in data:
        product['name'] = str(data['name'])
    if 'description' in data:
        product['description'] = str(data['description'])
    if 'price' in data:
        try:
            price = float(data['price'])
            if price < 0:
                return jsonify({'message': 'Price must be non-negative'}), 400
            product['price'] = price
        except (ValueError, TypeError):
            return jsonify({'message': 'Invalid price format'}), 400
    if 'quantity' in data:
        try:
            quantity = int(data['quantity'])
            if quantity < 0:
                return jsonify({'message': 'Quantity must be non-negative'}), 400
            product['quantity'] = quantity
        except (ValueError, TypeError):
            return jsonify({'message': 'Invalid quantity format'}), 400

    products_db[product_id] = product

    return jsonify(product), 200


@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@jwt_required()
def delete_product(product_id):
    """
    Delete a product
    ---
    tags:
      - Products
    summary: Delete Product
    description: Delete a product by its ID
    security:
      - Bearer: []
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
        description: The product ID to delete
    produces:
      - application/json
    responses:
      200:
        description: Product deleted successfully
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Unauthorized - Token missing or invalid
      404:
        description: Product not found
        schema:
          type: object
          properties:
            message:
              type: string
    """
    if product_id not in products_db:
        return jsonify({'message': 'Product not found'}), 404

    del products_db[product_id]

    return jsonify({'message': 'Product deleted successfully'}), 200


# ==================== Health Check ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint
    ---
    tags:
      - Health
    summary: Health Check
    description: Check if the API is running and healthy
    produces:
      - application/json
    responses:
      200:
        description: API is healthy
        schema:
          type: object
          properties:
            status:
              type: string
              example: healthy
    """
    return jsonify({'status': 'healthy'}), 200


# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Endpoint not found'}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'message': 'Method not allowed'}), 405


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'message': 'Internal server error'}), 500


# ==================== JWT Error Handlers ====================

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'message': 'Authorization token is missing'}), 401


@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'message': 'Invalid token'}), 401


@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_data):
    return jsonify({'message': 'Token has expired'}), 401


if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)
