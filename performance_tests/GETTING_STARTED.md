# Getting Started with Locust Performance Testing

## 📋 What Was Created

A comprehensive Locust performance testing suite for your Flask REST API with the following features:

✅ **Correlation** - JWT tokens from login are used in subsequent requests
✅ **Parameterization** - Test data loaded from JSON configuration
✅ **Realistic Scenarios** - Multiple weighted tasks simulating user behavior
✅ **Think Time** - Random delays between requests
✅ **Production-Ready** - Logging, error handling, assertions

## 📁 Project Files

### Core Files

| File | Purpose |
|------|---------|
| `locustfile.py` | Main Locust test script with all performance tests |
| `config.json` | Configuration and test data (payloads, users, hosts, etc.) |
| `requirements.txt` | Updated with Locust and requests dependencies |

### Documentation Files

| File | Purpose |
|------|---------|
| `LOCUST_GUIDE.md` | Comprehensive guide (installation, usage, examples) |
| `LOCUST_QUICK_REFERENCE.md` | Command reference, troubleshooting, quick tips |
| `CONFIG_REFERENCE.md` | Detailed config.json field documentation |
| `GETTING_STARTED.md` | This file - quick start guide |

### Helper Files

| File | Purpose |
|------|---------|
| `run_test.bat` | Interactive test launcher for Windows |
| `run_test.sh` | Interactive test launcher for Linux/macOS |
| `locustfile_advanced_examples.py` | Advanced examples and patterns (reference) |

## 🚀 Quick Start (5 minutes)

### Step 1: Install Dependencies
```bash
cd api/
pip install -r requirements.txt
```

### Step 2: Start Your API
```bash
python app.py
```

The API will run on `http://localhost:5000`

### Step 3: Run Locust Tests

#### Option A: Interactive Web UI (Recommended for first time)
```bash
locust -f locustfile.py --host=http://localhost:5000
```

Then open **http://localhost:8089** in your browser

#### Option B: Quick Test (Headless)
```bash
locust -f locustfile.py --host=http://localhost:5000 \
  --users 10 --spawn-rate 2 --run-time 2m --headless
```

#### Option C: Use Helper Script
```bash
# Windows
run_test.bat

# Linux/macOS
bash run_test.sh
```

## 📊 Test Scenarios Included

The test script automatically runs these tasks with realistic traffic distribution:

| Task | Weight | Description |
|------|--------|-------------|
| 🔍 Get Products | 20 | Browse product list (most common) |
| 📖 Product Details | 15 | View single product details |
| ➕ Create Product | 10 | Add new products to inventory |
| ✏️ Update Product | 10 | Modify product details (PUT/PATCH) |
| 🗑️ Delete Product | 5 | Remove products (create & delete) |
| 👤 Register User | 3 | Create new user accounts |
| 💚 Health Check | 2 | Monitor API health |

## 🔗 Understanding Correlation

Correlation means using data from one request in subsequent requests:

```
1. Login → Get JWT token (stored)
   ↓
2. Use token in header for all authenticated requests
   ↓
3. Create product → Capture product ID
   ↓
4. Use product ID in get/update/delete requests
```

**This is already implemented in `locustfile.py`** - the `on_start()` method logs in and the `get_headers()` method includes the token in all requests.

## ⚙️ Customization Guide

### Change API Host
Edit `config.json`:
```json
{
  "host": "http://your-api-server.com:5000"
}
```

### Add More Test Users
Edit `config.json`:
```json
{
  "test_users": [
    {"username": "user1", "password": "pass1"},
    {"username": "user2", "password": "pass2"},
    {"username": "user3", "password": "pass3"}
  ]
}
```

### Add More Product Variations
Edit `config.json`:
```json
{
  "product_payloads": [
    {"name": "Product A", "description": "Desc A", "price": 100, "quantity": 5},
    {"name": "Product B", "description": "Desc B", "price": 200, "quantity": 10},
    {"name": "Product C", "description": "Desc C", "price": 50, "quantity": 20}
  ]
}
```

### Adjust Think Time (delay between requests)
Edit `config.json`:
```json
{
  "think_time_range": [2, 8]  // 2-8 seconds (realistic user)
}
```

See [CONFIG_REFERENCE.md](CONFIG_REFERENCE.md) for complete customization details.

## 📈 Running Different Test Types

### Smoke Test (Quick validation)
```bash
locust -f locustfile.py --users 5 --run-time 1m --headless
```
✓ Verify API is responding
✓ Check for obvious errors
✓ ~1 minute to run

### Load Test (Baseline performance)
```bash
locust -f locustfile.py --users 50 --spawn-rate 10 --run-time 10m --headless
```
✓ Measure typical performance
✓ Get response time metrics
✓ Check stability
✓ ~10 minutes to run

### Stress Test (Find breaking point)
```bash
locust -f locustfile.py --users 500 --spawn-rate 50 --run-time 10m --headless
```
⚠️ May cause errors
⚠️ Observe when server breaks
⚠️ ~10 minutes to run

### Spike Test (Sudden traffic)
```bash
locust -f locustfile.py --users 200 --spawn-rate 200 --run-time 5m --headless
```
⚠️ All users start at once
⚠️ Observe burst handling
⚠️ ~5 minutes to run

## 📊 Understanding Results

### Key Metrics

**Response Times**
- **Min/Max/Avg** - Time range for requests
- **95th percentile** - 95% of requests are faster than this (target metric)
- **99th percentile** - Worst-case performance

**Throughput**
- **RPS** - Requests per second your API handles

**Reliability**
- **Failures** - Percentage of failed requests

### Example Results
```
Request              Min    Avg    Max    95%    RPS    Failures
/api/products        10ms   150ms  2000ms 400ms  45.2   0.5%

✓ Acceptable: 400ms at 95th percentile
✗ Investigate: 2000ms max indicates occasional slowdown
```

## 🔗 Documentation Files

**Start here for detailed guides:**

1. **[LOCUST_GUIDE.md](LOCUST_GUIDE.md)** - Complete guide
   - Installation & setup
   - How to use Web UI
   - How to run headless
   - Advanced scenarios
   - Troubleshooting

2. **[LOCUST_QUICK_REFERENCE.md](LOCUST_QUICK_REFERENCE.md)** - Command reference
   - Common commands
   - All CLI parameters
   - Metric explanations
   - Troubleshooting tips

3. **[CONFIG_REFERENCE.md](CONFIG_REFERENCE.md)** - Configuration guide
   - All config.json fields explained
   - Multiple example configs
   - Validation rules
   - Best practices

## ⚡ Tips for Success

1. **Always use Web UI first** to understand test dynamics before running headless
2. **Start small** - Begin with 10 users, increase gradually
3. **Watch the 95th percentile**, not just averages
4. **Let tests stabilize** - First 2 minutes may show high latency
5. **Check API resources** - Monitor CPU, memory during tests
6. **Correlate properly** - Use tokens/IDs from responses (already done!)
7. **Parameterize data** - Use different product data (already configured!)
8. **Repeat tests** - Run multiple times to confirm results

## 🐛 Troubleshooting

### "Connection refused"
```bash
# Make sure API is running
python app.py
```

### "401 Unauthorized"
```bash
# Check credentials in config.json match API
# Make sure you're using the right username/password
```

### "Timeout" errors
```bash
# Increase request timeout in config.json
"request_timeout": 60
```

### "No tasks" / No requests
```bash
# Ensure locustfile.py is in correct directory
# Verify config.json exists and is valid JSON
```

See [LOCUST_QUICK_REFERENCE.md](LOCUST_QUICK_REFERENCE.md#troubleshooting) for more issues.

## 📁 Directory Structure

```
api/
├── app.py                              # Flask API application
├── requirements.txt                    # Updated with Locust
├── config.json                         # ⭐ Test data & configuration
├── locustfile.py                       # ⭐ Main Locust test script
├── locustfile_advanced_examples.py     # Advanced examples (reference)
├── run_test.bat                        # Windows launcher
├── run_test.sh                         # Linux/macOS launcher
├── LOCUST_GUIDE.md                     # ⭐ Complete guide
├── LOCUST_QUICK_REFERENCE.md           # ⭐ Quick reference
├── CONFIG_REFERENCE.md                 # ⭐ Config documentation
├── GETTING_STARTED.md                  # ⭐ This file
└── README.md                           # Original API documentation
```

(⭐ = New/Updated files)

## 🔍 What's Already Implemented

✅ **Correlation**
- Login happens automatically in `on_start()`
- JWT token stored and reused in all requests
- Product IDs captured and used in other tasks

✅ **Parameterization**
- Test users from `config.json`
- Product payloads from `config.json`
- Update payloads from `config.json`
- Think times from `config.json`
- Host URL from `config.json`

✅ **Realistic Scenarios**
- 7 different tasks with varying weights
- Random task selection
- Think time between requests
- Proper HTTP headers and authentication

✅ **Error Handling**
- Logging of failures
- Graceful handling of 401/404/500 errors
- Request timeout handling

## 🚀 Next Steps

1. ✅ Review [LOCUST_GUIDE.md](LOCUST_GUIDE.md) for comprehensive documentation
2. ✅ Run smoke test to verify setup: `locust -f locustfile.py --users 5 --run-time 1m --headless`
3. ✅ Try Web UI: `locust -f locustfile.py` then open `http://localhost:8089`
4. ✅ Customize `config.json` with your actual test data
5. ✅ Run load test: `locust -f locustfile.py --users 50 --spawn-rate 10 --run-time 10m --headless`
6. ✅ Analyze results and optimize

## 📚 Learn More

- **Locust Documentation**: https://docs.locust.io/
- **Performance Testing Best Practices**: https://docs.locust.io/en/stable/running-locust-distributed.html
- **API Performance Metrics**: https://en.wikipedia.org/wiki/Web_performance

## 💡 Pro Tips

### Tip 1: Environment Variables
```bash
# Run against different servers without editing config.json
HOST=http://staging.example.com locust -f locustfile.py
```

### Tip 2: Saving Results
```bash
# Export results to CSV for analysis
locust -f locustfile.py --users 50 --run-time 10m --headless --csv=results
```

### Tip 3: Increasing Throughput
```bash
# Use FastHTTP for higher throughput
locust -f locustfile.py -c APIFastUser --users 500
```

### Tip 4: Production Testing
```bash
# Always test in staging/QA first!
# Never run heavy load tests on production without approval
```

## ❓ FAQ

**Q: Can I change the host without editing config.json?**
A: Yes, modify the command line: `--host=http://new-host.com`

**Q: How do I test multiple API versions?**
A: Create separate config files (config.v1.json, config.v2.json) and modify locustfile.py to accept a config parameter

**Q: Can I add custom tasks?**
A: Yes! See [locustfile_advanced_examples.py](locustfile_advanced_examples.py) for examples, then add to locustfile.py

**Q: How do I run this on a remote machine?**
A: Use SSH: `ssh user@host "cd /path/to/api && locust -f locustfile.py --host=http://api.example.com"`

**Q: Can I run multiple user types simultaneously?**
A: Yes, add multiple user classes to locustfile.py and Locust will run them in parallel

**Q: Is my test data safe?**
A: Test data in config.json is local-only. Never commit real credentials to git.

---

**You're all set! Start with the Web UI and happy load testing! 🎉**

Questions? See [LOCUST_GUIDE.md](LOCUST_GUIDE.md) or [LOCUST_QUICK_REFERENCE.md](LOCUST_QUICK_REFERENCE.md)
