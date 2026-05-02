# config.json Configuration Reference

## Overview

The `config.json` file contains all parameterized test data and configuration settings for the Locust performance test script. This document explains each field and how to customize it.

## Complete Configuration Structure

```json
{
  "host": "http://localhost:5000",
  "api_base_path": "/api",
  "test_users": [
    {
      "username": "testuser",
      "password": "testpassword123"
    }
  ],
  "product_payloads": [
    {
      "name": "Product Name",
      "description": "Product Description",
      "price": 99.99,
      "quantity": 10
    }
  ],
  "product_update_payloads": [
    {
      "price": 299.99,
      "quantity": 5
    }
  ],
  "think_time_range": [1, 5],
  "request_timeout": 30
}
```

## Field Reference

### `host` (string, required)
**Base URL of the API server**

- Default: `http://localhost:5000`
- Examples:
  - Local development: `http://localhost:5000`
  - Remote server: `http://api.example.com`
  - HTTPS: `https://api.example.com:8443`
  - Docker container: `http://api:5000`

```json
"host": "http://localhost:5000"
```

### `api_base_path` (string, optional)
**Base path for all API endpoints**

- Default: `/api`
- Used if all endpoints have a common prefix
- Examples:
  - `/api`
  - `/v1/api`
  - `` (empty string for root-level endpoints)

```json
"api_base_path": "/api"
```

Note: The current locustfile doesn't use this field but it's available for future use.

### `test_users` (array, required)
**Array of user credentials for authentication testing**

Each user object must have:
- `username` (string): Username for login
- `password` (string): Password for login

**Minimum 1 user required.** Multiple users simulate different user accounts.

```json
"test_users": [
  {
    "username": "testuser",
    "password": "testpassword123"
  },
  {
    "username": "admin",
    "password": "admin123"
  },
  {
    "username": "user123",
    "password": "securepass456"
  }
]
```

#### Best Practices
- Use credentials that exist in your test database
- Add multiple users to simulate different accounts
- Do NOT use production credentials
- Test both regular users and admin accounts
- Change passwords in production copy

### `product_payloads` (array, required)
**Array of product data used for POST requests (create operations)**

Each product object must have:
- `name` (string): Product name
- `description` (string): Product description
- `price` (number): Product price (must be non-negative)
- `quantity` (integer): Product quantity (must be non-negative)

```json
"product_payloads": [
  {
    "name": "Gaming Laptop",
    "description": "High-performance gaming laptop with RTX 4090",
    "price": 2499.99,
    "quantity": 5
  },
  {
    "name": "Wireless Headphones",
    "description": "Noise-cancelling wireless headphones with 30h battery",
    "price": 299.99,
    "quantity": 20
  },
  {
    "name": "USB-C Hub",
    "description": "7-in-1 USB-C hub with multiple ports",
    "price": 49.99,
    "quantity": 50
  }
]
```

#### Best Practices
- Create 5-10 different product variations for realistic testing
- Include different price ranges
- Vary quantity values
- Use realistic product names and descriptions
- Match API validation rules (name length, price range, etc.)

### `product_update_payloads` (array, required)
**Array of partial update data used for PATCH requests**

Each update object can contain:
- `name` (string, optional): New product name
- `description` (string, optional): New product description
- `price` (number, optional): New product price
- `quantity` (integer, optional): New product quantity

```json
"product_update_payloads": [
  {
    "price": 2299.99,
    "quantity": 3
  },
  {
    "name": "Updated Product Name",
    "price": 199.99
  },
  {
    "description": "Updated description for the product"
  },
  {
    "quantity": 100
  }
]
```

#### Best Practices
- Include partial updates (not all fields)
- Include full updates (all fields)
- Include edge cases (very low/high prices)
- Test updating single fields
- Test updating multiple fields

### `think_time_range` (array, required)
**Range for random delay between requests (in seconds)**

Format: `[minimum, maximum]`

The test script randomly selects a value between min and max for each delay.

```json
"think_time_range": [1, 5]
```

Examples:
- Very fast API (internal): `[0.1, 0.5]`
- Normal browsing: `[1, 5]`
- Shopping/deliberation: `[3, 10]`
- Slow network/bad UX: `[5, 15]`

#### Recommended Values by Scenario
| Scenario | Range | Rationale |
|----------|-------|-----------|
| Load test (API limits) | [0.1, 0.5] | Stress the server |
| Load test (realistic) | [1, 5] | Typical user behavior |
| Browse products | [2, 8] | Users read descriptions |
| Checkout flow | [0.5, 2] | Urgency creates faster clicks |
| Document viewing | [5, 15] | Users read content |
| Real-time data | [0.1, 0.3] | Polling pattern |

### `request_timeout` (integer, required)
**Request timeout in seconds**

How long to wait for a response before timing out.

```json
"request_timeout": 30
```

Examples:
- Fast API: `10`
- Normal API: `30`
- Slow API: `60`
- Very slow operations: `120`

#### Best Practices
- Match your API's actual response times
- Use 2-3x the longest expected response time
- Increase if you see timeout errors
- Very high timeouts hide slow endpoints

## Configuration Examples

### Example 1: Development Environment
```json
{
  "host": "http://localhost:5000",
  "api_base_path": "/api",
  "test_users": [
    {
      "username": "testuser",
      "password": "testpassword123"
    }
  ],
  "product_payloads": [
    {
      "name": "Test Product",
      "description": "Test Description",
      "price": 99.99,
      "quantity": 10
    }
  ],
  "product_update_payloads": [
    {
      "price": 199.99,
      "quantity": 5
    }
  ],
  "think_time_range": [0.5, 2],
  "request_timeout": 30
}
```

### Example 2: Staging Environment
```json
{
  "host": "https://staging-api.example.com",
  "api_base_path": "/api/v1",
  "test_users": [
    {
      "username": "testuser1",
      "password": "staging_pass_123"
    },
    {
      "username": "testuser2",
      "password": "staging_pass_456"
    },
    {
      "username": "admin",
      "password": "admin_staging"
    }
  ],
  "product_payloads": [
    {
      "name": "Laptop Pro",
      "description": "High-end laptop for professionals",
      "price": 1999.99,
      "quantity": 5
    },
    {
      "name": "Budget Mouse",
      "description": "Affordable wireless mouse",
      "price": 19.99,
      "quantity": 100
    },
    {
      "name": "Premium Monitor",
      "description": "4K UHD professional monitor",
      "price": 899.99,
      "quantity": 15
    }
  ],
  "product_update_payloads": [
    {
      "price": 1799.99
    },
    {
      "quantity": 50
    },
    {
      "name": "Laptop Pro (Updated)",
      "description": "Updated description",
      "price": 1899.99
    }
  ],
  "think_time_range": [2, 6],
  "request_timeout": 45
}
```

### Example 3: Production Load Test
```json
{
  "host": "https://api.example.com",
  "api_base_path": "/api/v2",
  "test_users": [
    {
      "username": "loadtest_user_1",
      "password": "secure_test_password_1"
    },
    {
      "username": "loadtest_user_2",
      "password": "secure_test_password_2"
    }
  ],
  "product_payloads": [
    {
      "name": "Product A",
      "description": "Description A",
      "price": 50.00,
      "quantity": 20
    },
    {
      "name": "Product B",
      "description": "Description B",
      "price": 150.00,
      "quantity": 10
    },
    {
      "name": "Product C",
      "description": "Description C",
      "price": 500.00,
      "quantity": 5
    },
    {
      "name": "Product D",
      "description": "Description D",
      "price": 75.00,
      "quantity": 30
    },
    {
      "name": "Product E",
      "description": "Description E",
      "price": 200.00,
      "quantity": 15
    }
  ],
  "product_update_payloads": [
    {
      "price": 49.99
    },
    {
      "price": 149.99
    },
    {
      "quantity": 100
    },
    {
      "name": "Updated Name",
      "price": 175.00
    }
  ],
  "think_time_range": [1, 5],
  "request_timeout": 60
}
```

## Validation Rules

### Field Type Validation
```
host: string, must be valid URL
api_base_path: string
test_users: array of objects with username and password
product_payloads: array of objects with required fields
product_update_payloads: array of objects with optional fields
think_time_range: array of 2 integers [min, max] where min < max
request_timeout: integer > 0
```

### Common Validation Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "Invalid JSON" | Syntax error | Check for missing commas, quotes, brackets |
| "host is required" | Missing host field | Add `"host": "http://..."` |
| "Invalid URL" | Malformed URL | Fix URL format, ensure scheme (http/https) |
| "think_time_range" invalid | Min >= Max | Ensure `[min, max]` where min < max |
| "price must be number" | String instead of number | Remove quotes: `99.99` not `"99.99"` |
| "quantity must be integer" | Float instead of int | Use whole numbers: `10` not `10.5` |

## Tips for Customization

### Adding More Users
```json
"test_users": [
  {"username": "user1", "password": "pass1"},
  {"username": "user2", "password": "pass2"},
  {"username": "user3", "password": "pass3"}
]
```

### Adding More Products
```json
"product_payloads": [
  {"name": "Product 1", "description": "Desc 1", "price": 10, "quantity": 5},
  {"name": "Product 2", "description": "Desc 2", "price": 20, "quantity": 10},
  // ... more products
]
```

### Simulating Price Fluctuations
```json
"product_update_payloads": [
  {"price": 99.99},
  {"price": 89.99},
  {"price": 109.99},
  {"price": 95.50}
]
```

### Testing Different Quantity Levels
```json
"product_update_payloads": [
  {"quantity": 1},
  {"quantity": 10},
  {"quantity": 100},
  {"quantity": 1000}
]
```

## Best Practices

1. **Use realistic data** - Match your actual product catalog
2. **Multiple variations** - Different prices, quantities, descriptions
3. **Test edge cases** - Minimum/maximum values, special characters
4. **Safe credentials** - Never use production passwords
5. **Version control** - Keep config.json in git (without sensitive data)
6. **Comments** - Consider adding comments for complex configurations
7. **Environment-specific** - Create separate configs for dev/staging/prod
8. **Validate JSON** - Use online JSON validators before running tests

## Troubleshooting

### Config File Not Found
```bash
# Ensure config.json is in the same directory as locustfile.py
ls -la *.json

# Or specify full path in locustfile.py
CONFIG = load_config('/full/path/to/config.json')
```

### "KeyError: 'host'"
```bash
# config.json is not valid JSON
python -m json.tool config.json  # Validate JSON
```

### Users Getting 401 Errors
```bash
# Check credentials in config.json match database
# Verify API is accepting the usernames/passwords

# Test manually:
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"testpassword123"}'
```

## Switching Configurations

Create multiple config files for different scenarios:

```bash
# Development
cp config.json config.dev.json
# Modify config.dev.json for dev environment

# Staging
cp config.json config.staging.json
# Modify config.staging.json for staging

# Production
cp config.json config.prod.json
# Modify config.prod.json for production

# Run with specific config
python locustfile_with_config.py --config config.staging.json
```

## Performance Impact

| Setting | Impact | Higher = ? |
|---------|--------|-----------|
| think_time_range | Server load | Lower throughput |
| request_timeout | Timeout count | Hides slow endpoints |
| Number of payloads | Test variety | No performance change |
| request_timeout | Test duration | Longer tests |

## Next Steps

1. Customize `config.json` for your API
2. Run smoke test: `locust -f locustfile.py --users 5 --run-time 1m --headless`
3. Verify login works and endpoints respond
4. Scale up gradually
5. Analyze results and optimize

See [LOCUST_GUIDE.md](LOCUST_GUIDE.md) for running and interpreting tests.
