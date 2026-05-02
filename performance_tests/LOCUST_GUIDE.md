# Locust Performance Test Guide

## Overview

This project includes a comprehensive performance testing suite using **Locust** for testing the Flask REST API. The test script features:

- **Correlation**: JWT tokens obtained from login are automatically used in subsequent requests
- **Parameterization**: Test data (payloads, user credentials, etc.) is loaded from `config.json`
- **Realistic Scenarios**: Multiple tasks with weighted probabilities simulate realistic user behavior
- **Think Time**: Random delays between requests to simulate real user behavior
- **Multiple User Types**: Both standard HTTP and FastHTTP users for different testing scenarios

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
locust --version
```

## Configuration

Edit `config.json` to customize your test parameters:

### Key Configuration Fields

- **host**: Base URL of your API (e.g., `http://localhost:5000`)
- **api_base_path**: API base path (default: `/api`)
- **test_users**: Array of user credentials for login correlation
- **product_payloads**: Parameterized data for creating products
- **product_update_payloads**: Parameterized data for updating products
- **think_time_range**: [min, max] seconds between requests
- **request_timeout**: Timeout in seconds for API requests

### Example Configuration

```json
{
  "host": "http://localhost:5000",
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
  ]
}
```

## Running Tests

### Option 1: Web UI (Recommended for Initial Testing)

```bash
locust -f locustfile.py --host=http://localhost:5000
```

Then open your browser to **http://localhost:8089**

**Web UI Steps:**
1. Set "Number of users" (e.g., 10)
2. Set "Spawn rate" (e.g., 2 users/second)
3. Click "Start swarming"
4. Monitor real-time statistics, charts, and response times
5. Click "Stop" to end the test

### Option 2: Headless (Command-line) Mode

```bash
locust -f locustfile.py \
  --host=http://localhost:5000 \
  --users 100 \
  --spawn-rate 10 \
  --run-time 5m \
  --headless
```

**Parameters:**
- `--users`: Total number of concurrent users
- `--spawn-rate`: Users spawned per second
- `--run-time`: Duration (e.g., 5m = 5 minutes)
- `--headless`: Run without web UI

### Option 3: Using CSV File for User Data (Advanced)

Create `users.csv`:
```csv
username,password
user1,pass1
user2,pass2
```

Then modify config.json to use the CSV file instead of the hardcoded list.

## Test Scenarios Explained

### Task Weights and Distribution

The test script includes 7 different tasks with weighted probabilities:

| Task | Weight | Purpose | Usage |
|------|--------|---------|-------|
| `get_products_list` | 20 | List products with pagination | Most common operation |
| `get_product_detail` | 15 | Get single product details | Browse product details |
| `create_product` | 10 | Create new product | Add inventory |
| `update_product` | 10 | Update product (PUT/PATCH) | Modify inventory |
| `delete_product` | 5 | Create then delete product | Remove inventory |
| `register_user` | 3 | Register new user | Account creation |
| `health_check` | 2 | Health check endpoint | System monitoring |

**Total weight: 65** - Tasks are distributed proportionally

### Correlation Example

1. User logs in → Receives JWT token
2. Token stored in `self.token`
3. All subsequent authenticated requests include the token in the Authorization header
4. New product IDs are captured and reused in other tasks

### Parameterization Example

```python
# Randomly select from config.json payloads
payload = random.choice(CONFIG['product_payloads'])

# Create product with varied test data
response = self.client.post('/api/products', json=payload, headers=headers)
```

## Performance Metrics

After running the test, Locust provides:

- **Response Times**: Min, max, average, 50th/95th/99th percentiles
- **RPS**: Requests per second
- **Failures**: Number and percentage of failed requests
- **Charts**: Visual representation of response times and throughput

## Example Test Scenarios

### Scenario 1: Smoke Test (Quick Verification)
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 5 --spawn-rate 1 --run-time 1m --headless
```

### Scenario 2: Load Test (Baseline Performance)
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 50 --spawn-rate 10 --run-time 10m --headless
```

### Scenario 3: Stress Test (Find Limits)
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 500 --spawn-rate 50 --run-time 10m --headless
```

### Scenario 4: Spike Test (Sudden Traffic Increase)
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 100 --spawn-rate 100 --run-time 5m --headless
```

## Advanced Features

### Using FastHTTP for Higher Throughput

The `locustfile.py` includes both `APIUser` and `APIFastUser`. To use FastHTTP:

```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --classes APIFastUser \
  --users 100 --spawn-rate 20
```

### Custom Assertions

Add assertions to tasks to validate responses:

```python
if response.status_code != 200:
    response.failure(f"Expected 200, got {response.status_code}")
```

### Logging Requests

The script logs all errors and important events. Check logs for:
- Login failures
- Request failures
- Created product IDs

## Troubleshooting

### Issue: "Connection refused"
**Solution**: Ensure the Flask API is running on the configured host

```bash
python app.py
```

### Issue: "401 Unauthorized"
**Solution**: Check that test_users in config.json match the credentials in app.py

### Issue: "Slow response times"
**Solution**:
- Reduce `--spawn-rate`
- Increase `--run-time` for stabilization
- Check API server resources

### Issue: "Too many 400 errors"
**Solution**: Validate the payload structure in config.json matches API schema

## Export Results

### CSV Export
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 50 --spawn-rate 10 --run-time 5m --headless \
  --csv=results
```

Creates `results_stats.csv` and `results_failures.csv`

### HTML Report
Use Locust's web UI to download the report, or use third-party tools to convert CSV to HTML.

## Best Practices

1. **Start Small**: Begin with low user counts and increase gradually
2. **Stabilize**: Let tests run for 2-3 minutes before measuring
3. **Vary Scenarios**: Test different user distributions and behaviors
4. **Monitor API**: Watch server resources (CPU, memory, disk I/O) during tests
5. **Analyze Results**: Look at 95th percentile response times, not just averages
6. **Correlate Properly**: Always extract and use tokens/IDs from previous responses
7. **Parameterize Data**: Use config.json to simulate realistic test data variations

## Extending the Test Script

### Add New Tasks

```python
@task(10)
def my_new_task(self):
    """Task description"""
    headers = self.get_headers()
    response = self.client.post('/api/endpoint', json={...}, headers=headers)
```

### Add New Users

Create a new class inheriting from `HttpUser`:

```python
class AdminUser(HttpUser):
    tasks = [AdminTasks]
    wait_time = between(2, 5)
```

### Load Dynamic Data

Modify `load_config()` to fetch data from a database or API instead of JSON.

## References

- [Locust Documentation](https://docs.locust.io/)
- [Locust GitHub](https://github.com/locustio/locust)
- [Performance Testing Best Practices](https://docs.locust.io/en/stable/running-locust-distributed.html)

## Support

For issues with the API, check [api/README.md](./README.md)
