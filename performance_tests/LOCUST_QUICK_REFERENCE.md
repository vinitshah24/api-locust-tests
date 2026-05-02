# Locust Quick Reference

## Common Commands

### Web UI Mode (Interactive)
```bash
# Default (8089 port)
locust -f locustfile.py --host=http://localhost:5000

# Custom port
locust -f locustfile.py --host=http://localhost:5000 --web-port 8090

# Without browser auto-open
locust -f locustfile.py --host=http://localhost:5000 --web-no-browser
```

### Headless Mode (Non-interactive)
```bash
# Basic run
locust -f locustfile.py --host=http://localhost:5000 \
  --users 100 --spawn-rate 10 --run-time 10m --headless

# With CSV export
locust -f locustfile.py --host=http://localhost:5000 \
  --users 100 --spawn-rate 10 --run-time 10m --headless \
  --csv=results

# With loglevel
locust -f locustfile.py --host=http://localhost:5000 \
  --users 100 --spawn-rate 10 --run-time 10m --headless \
  --loglevel DEBUG
```

## Parameter Reference

| Parameter | Example | Description |
|-----------|---------|-------------|
| `-f, --locustfile` | `-f locustfile.py` | Path to locustfile |
| `--host` | `--host http://localhost:5000` | Target host URL |
| `-u, --users` | `-u 100` | Number of concurrent users |
| `-r, --spawn-rate` | `-r 10` | Users spawned per second |
| `-t, --run-time` | `-t 10m` | Duration (10m, 300s, etc.) |
| `--headless` | `--headless` | Run without web UI |
| `--web-port` | `--web-port 8090` | Web UI port (default 8089) |
| `--web-no-browser` | `--web-no-browser` | Don't open browser automatically |
| `--csv` | `--csv=results` | Export stats to CSV |
| `-c, --classes` | `-c APIFastUser` | Specify user class to run |
| `--loglevel` | `--loglevel INFO` | Log level (DEBUG, INFO, WARNING, ERROR) |
| `-s, --stop-timeout` | `-s 60` | Graceful shutdown timeout (seconds) |

## Web UI Guide

### Starting the Test
1. **Number of users** - Total concurrent users
2. **Spawn rate** - Users started per second
3. **Host** - Pre-filled from command line
4. Click **Start swarming**

### Monitoring
- **Statistics** - Request stats (min, avg, max, 95th, 99th percentiles)
- **Charts** - Response time and request rate over time
- **Failures** - List of failed requests
- **Exceptions** - Python exceptions during test

### Stopping
- Click **Stop** to gracefully stop
- Click **Quit** to exit web UI

## Performance Metrics Explained

### Response Time Percentiles
- **50th percentile (median)** - 50% of requests faster than this
- **95th percentile** - 95% of requests faster than this
- **99th percentile** - 99% of requests faster than this (worst-case acceptable)

### Example Interpretation
```
Request Name      Min   Avg   Max   95%   99%    RPS    Failures
/api/products    10   150   2000  400   1500   45.2   0.5%

Interpretation:
- Fastest response: 10ms
- Average response: 150ms
- Slowest response: 2000ms (2 seconds) - SLOW!
- 95% of requests: under 400ms
- 99% of requests: under 1500ms (may indicate occasional slowdowns)
- Throughput: 45.2 requests/second
- Failure rate: 0.5% (likely due to timeouts or server errors)
```

## Test Design Best Practices

### Ramp-up Period
Always give the API time to stabilize:
```bash
# First 2 minutes: ramp up, ignore stats
locust -f locustfile.py --users 100 --spawn-rate 1 --run-time 12m
# Last 10 minutes: collect stable stats
```

### Think Time
Adjust in config.json to match real usage:
```json
{
  "think_time_range": [1, 5]  // 1-5 seconds between requests
}
```

### Task Weights
- Higher weight = executed more frequently
- Adjust in locustfile.py based on usage patterns:
  ```python
  @task(20)  # Run 20x more often than @task(1)
  def popular_endpoint(self):
      pass
  ```

## Troubleshooting

### Issue: "Connection refused"
```bash
# Check if API is running
curl http://localhost:5000/api/health

# Start API if needed
python api/app.py
```

### Issue: "401 Unauthorized" in load test
```bash
# Verify credentials in config.json
# Check if JWT_SECRET_KEY matches
# Ensure token expiration is set appropriately
```

### Issue: "Timeout" errors
```bash
# Increase request timeout in config.json
"request_timeout": 60  // was 30

# Reduce spawn rate to ease server load
locust --spawn-rate 5  // was 10

# Check server resources
# - CPU usage
# - Memory usage
# - Disk I/O
```

### Issue: "Too many requests queued"
```bash
# Locust is generating requests faster than server can handle
# Solutions:
# 1. Reduce number of users
# 2. Reduce spawn rate
# 3. Increase think time
```

### Issue: High memory usage
```bash
# Use FastHTTP user instead of regular HttpUser
locust -f locustfile.py -c APIFastUser --users 500

# Enable request response body optimization
# (Only possible with custom client)
```

### Issue: "No response received"
```bash
# Check network connectivity
ping localhost

# Verify host URL in config.json
"host": "http://localhost:5000"  // not https or wrong port

# Check firewall rules
```

## Performance Tuning

### For Better Throughput
```bash
# Use FastHTTP
locust -f locustfile.py -c APIFastUser

# Increase spawn rate
locust --spawn-rate 50

# Reduce think time in config.json
"think_time_range": [0.1, 0.5]

# Use distributed testing
# (Advanced - see Locust docs)
```

### For More Realistic Testing
```bash
# Increase think time
"think_time_range": [2, 8]

# Add longer delays for complex operations
# Reduce spawn rate

# Adjust task weights to match real usage patterns
```

## CSV Export Analysis

After running with `--csv=results`:

### stats.csv columns
- Name: Endpoint name
- # requests: Total requests
- # failures: Failed requests
- Median response time (ms)
- Average response time (ms)
- Min response time (ms)
- Max response time (ms)
- Average content size
- Requests/s: Throughput

### failures.csv columns
- Method: HTTP method
- Name: Endpoint name
- # failures: Count of failures
- Failure: Error message

### Analyze with Python
```python
import pandas as pd

stats = pd.read_csv('results_stats_*.csv')
print(stats.describe())

# Find slowest endpoints
slow = stats.nlargest(5, 'Average Response Time')
print(slow[['Name', 'Average Response Time']])
```

## Example Test Scenarios

### Scenario: E-commerce Platform
```
Task Distribution:
- Browse products: 40% (@task(40))
- View details: 30% (@task(30))
- Search: 20% (@task(20))
- Add to cart: 5% (@task(5))
- Checkout: 5% (@task(5))

Think times: 3-8 seconds
Users: 500
Duration: 30 minutes
```

### Scenario: API Documentation Site
```
Task Distribution:
- View endpoints: 60% (@task(60))
- Search docs: 20% (@task(20))
- Try it out: 15% (@task(15))
- Download: 5% (@task(5))

Think times: 2-10 seconds
Users: 100
Duration: 15 minutes
```

### Scenario: Real-time Data API
```
Task Distribution:
- Get latest data: 70% (@task(70))
- Subscribe: 20% (@task(20))
- Update: 10% (@task(10))

Think times: 0.1-1 second
Users: 1000
Duration: 10 minutes
```

## Distributed Testing (Advanced)

Run multiple locust instances for massive load:

```bash
# Master node
locust -f locustfile.py --host=http://localhost:5000 \
  --master --master-bind-host 127.0.0.1 --master-bind-port 5557

# Worker nodes (in separate terminals)
locust -f locustfile.py --host=http://localhost:5000 \
  --worker --master-host 127.0.0.1 --master-port 5557

locust -f locustfile.py --host=http://localhost:5000 \
  --worker --master-host 127.0.0.1 --master-port 5557
```

## Useful Links

- [Locust Documentation](https://docs.locust.io/)
- [Configuration Options](https://docs.locust.io/en/stable/configuration.html)
- [Writing Locustfiles](https://docs.locust.io/en/stable/writing-a-locustfile.html)
- [Performance Testing Concepts](https://www.wikipedia.org/wiki/Software_performance_testing)

## Key Takeaways

1. **Always use Web UI first** to understand test dynamics
2. **Start small, scale gradually** (5 → 10 → 50 → 100 users)
3. **Watch 95th percentile**, not just averages
4. **Correlate data** between requests realistically
5. **Parameterize test data** to simulate real scenarios
6. **Monitor server resources** during tests
7. **Repeat tests** for consistency and trending
8. **Document test scenarios** and results for comparison
