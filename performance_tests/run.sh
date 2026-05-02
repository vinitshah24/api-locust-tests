# export LOCUST_CONFIG=configs/dev-perf-test.json
# python -m locust \
#   --locustfile products_perf_test.py \
#   --headless \
#   --users 100 \
#   --spawn-rate 10 \
#   --run-time 60s \
#   --json-file results/products_perf_test_results \
#   --loglevel INFO \
#   --logfile logs/products_perf_test.log

# export LOCUST_CONFIG=configs/dev-flow-perf-test.json
python -m locust \
  --perf-flow-data-config configs/dev-flow-perf-test.json \
  --perf-data-config configs/dev-perf-test.json \
  --locustfile products_flow_perf_test.py \
  --headless \
  --users 100 \
  --spawn-rate 10 \
  --run-time 60s \
  --json-file results/products_flow_perf_test_results \
  --loglevel INFO \
  --logfile logs/products_flow_perf_test.log \
  --csv results/products_flow_perf_test_results \
  --csv-full-history \
  --only-summary