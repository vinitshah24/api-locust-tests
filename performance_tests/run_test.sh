#!/bin/bash

# Quick start script for running Locust performance tests

echo "========================================"
echo "  Locust Performance Test Runner"
echo "========================================"
echo ""
echo "Select test scenario:"
echo "1 - Web UI (Interactive)"
echo "2 - Smoke Test (5 users, 1 minute)"
echo "3 - Load Test (50 users, 10 minutes)"
echo "4 - Stress Test (200 users, 10 minutes)"
echo "5 - Spike Test (100 users spawned instantly)"
echo "6 - Custom (Enter your own parameters)"
echo ""

read -p "Enter your choice (1-6): " choice

case $choice in
  1)
    echo "Starting Locust Web UI on http://localhost:8089"
    locust -f locustfile.py --host=http://localhost:5000
    ;;
  2)
    echo "Running Smoke Test..."
    locust -f locustfile.py --host=http://localhost:5000 --users 5 --spawn-rate 1 --run-time 1m --headless
    ;;
  3)
    echo "Running Load Test..."
    locust -f locustfile.py --host=http://localhost:5000 --users 50 --spawn-rate 10 --run-time 10m --headless
    ;;
  4)
    echo "Running Stress Test..."
    locust -f locustfile.py --host=http://localhost:5000 --users 200 --spawn-rate 20 --run-time 10m --headless
    ;;
  5)
    echo "Running Spike Test..."
    locust -f locustfile.py --host=http://localhost:5000 --users 100 --spawn-rate 100 --run-time 5m --headless
    ;;
  6)
    read -p "Enter number of users: " users
    read -p "Enter spawn rate (users/sec): " spawn_rate
    read -p "Enter run time (e.g., 5m, 300s): " run_time
    echo "Running custom test with $users users..."
    locust -f locustfile.py --host=http://localhost:5000 --users "$users" --spawn-rate "$spawn_rate" --run-time "$run_time" --headless
    ;;
  *)
    echo "Invalid choice"
    ;;
esac

echo ""
echo "Test completed."
