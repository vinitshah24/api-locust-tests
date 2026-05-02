# Flask REST API for Testing

A complete REST API built with Flask for testing purposes. Includes products management and JWT authentication.

## Features

- **Products Management**: List, retrieve, create, update, and delete products
- **JWT Authentication**: Secure endpoints with 30-minute token expiration
- **User Management**: Register and login endpoints
- **Error Handling**: Comprehensive error responses
- **CORS Support**: Cross-origin requests enabled
- **Health Check**: No-auth endpoint to verify API is running

## Installation

1. Clone/create the project directory
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

```bash
python app.py
```

The API will start on `http://localhost:5000`

## Swagger UI Documentation

Once the API is running, access the interactive Swagger UI at:

```
http://localhost:5000/apidocs/
```

The Swagger UI provides:
- ✅ Interactive documentation for all endpoints
- ✅ Try-it-out feature to test endpoints directly
- ✅ Automatic request/response schema validation
- ✅ Authorization configuration for JWT tokens
- ✅ Code examples for different languages

You can also view the raw OpenAPI specification at:
```
http://localhost:5000/apispec.json
```

## API Endpoints

### Authentication Endpoints

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
    "username": "testuser",
    "password": "testpassword123"
}
```

**Default test credentials:**
- Username: `testuser`, Password: `testpassword123`
- Username: `admin`, Password: `admin123`

**Response:**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "expires_in": 1800,
    "token_type": "Bearer"
}
```

#### Register
```http
POST /api/auth/register
Content-Type: application/json

{
    "username": "newuser",
    "password": "newpassword123"
}
```

### Products Endpoints

All product endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

#### List Products
```http
GET /api/products?skip=0&limit=100
Authorization: Bearer <token>
```

**Response:**
```json
{
    "products": [
        {
            "id": 1,
            "name": "Laptop",
            "description": "High-performance laptop",
            "price": 999.99,
            "quantity": 10
        },
        ...
    ],
    "total": 3,
    "skip": 0,
    "limit": 100
}
```

#### Get Product by ID
```http
GET /api/products/1
Authorization: Bearer <token>
```

**Response:**
```json
{
    "id": 1,
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 999.99,
    "quantity": 10
}
```

#### Create Product
```http
POST /api/products
Authorization: Bearer <token>
Content-Type: application/json

{
    "name": "Monitor",
    "description": "4K Monitor",
    "price": 399.99,
    "quantity": 15
}
```

**Response:** (201 Created)
```json
{
    "id": 4,
    "name": "Monitor",
    "description": "4K Monitor",
    "price": 399.99,
    "quantity": 15
}
```

#### Update Product (PATCH - Partial Update)
```http
PATCH /api/products/1
Authorization: Bearer <token>
Content-Type: application/json

{
    "price": 899.99,
    "quantity": 8
}
```

#### Replace Product (PUT - Full Update)
```http
PUT /api/products/1
Authorization: Bearer <token>
Content-Type: application/json

{
    "name": "Gaming Laptop",
    "description": "High-performance gaming laptop",
    "price": 1299.99,
    "quantity": 8
}
```

#### Delete Product
```http
DELETE /api/products/1
Authorization: Bearer <token>
```

**Response:**
```json
{
    "message": "Product deleted successfully"
}
```

### Health Check

```http
GET /api/health
```

No authentication required. Returns:
```json
{
    "status": "healthy"
}
```

## Testing with cURL

### Login and get token
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpassword123"}'
```

### Use token to access products
```bash
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGc..."

curl -X GET http://localhost:5000/api/products \
  -H "Authorization: Bearer $TOKEN"
```

### Create a product
```bash
curl -X POST http://localhost:5000/api/products \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name":"Headphones",
    "description":"Noise-cancelling headphones",
    "price":199.99,
    "quantity":30
  }'
```

## Testing with Python

```python
import requests
import json

BASE_URL = "http://localhost:5000"

# Login
login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "testuser", "password": "testpassword123"}
)
token = login_response.json()["access_token"]

# Set headers with token
headers = {"Authorization": f"Bearer {token}"}

# Get all products
products = requests.get(f"{BASE_URL}/api/products", headers=headers)
print(products.json())

# Create a product
new_product = requests.post(
    f"{BASE_URL}/api/products",
    headers=headers,
    json={
        "name": "Webcam",
        "description": "HD Webcam",
        "price": 49.99,
        "quantity": 20
    }
)
print(new_product.json())

# Get specific product
product = requests.get(f"{BASE_URL}/api/products/1", headers=headers)
print(product.json())

# Update product
updated = requests.patch(
    f"{BASE_URL}/api/products/1",
    headers=headers,
    json={"price": 899.99, "quantity": 5}
)
print(updated.json())
```

## Configuration

### Change JWT Secret Key

Edit `app.py` and replace the JWT secret key (do NOT use the default in production):

```python
app.config['JWT_SECRET_KEY'] = 'your-very-secure-secret-key-here'
```

### Change Token Expiration

Edit `app.py` to modify token expiration time:

```python
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=60)  # 60 minutes
```

### Change Port

Edit `app.py` and modify the port in the `if __name__ == '__main__':` section:

```python
app.run(debug=True, host='0.0.0.0', port=8000)  # Run on port 8000
```

## Data Storage

Currently, the API uses in-memory storage. Data is lost when the server stops. For persistent storage, you can:

1. **Add SQLite**: Use Flask-SQLAlchemy
2. **Add PostgreSQL**: Use Flask-SQLAlchemy with PostgreSQL
3. **Add MongoDB**: Use PyMongo or MongoEngine

## Error Responses

| Status | Message | Meaning |
|--------|---------|---------|
| 200 | Success | Request successful |
| 201 | Created | Resource created successfully |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Missing or invalid token |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Resource already exists |
| 500 | Internal Error | Server error |

## Security Notes

- ⚠️ **Change the JWT secret key before production use**
- ⚠️ **Don't store passwords in plain text in production**
- ⚠️ **Use HTTPS in production**
- ⚠️ **Implement proper user authentication and authorization**
- ⚠️ **Add input validation and sanitization**
- ⚠️ **Implement rate limiting**
- ⚠️ **Use environment variables for sensitive configuration**

## License

MIT License
