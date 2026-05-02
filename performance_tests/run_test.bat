@echo off
REM Quick start script for running Locust performance tests

echo ========================================
echo   Locust Performance Test Runner
echo ========================================
echo.
echo Select test scenario:
echo 1 - Web UI (Interactive)
echo 2 - Smoke Test (5 users, 1 minute)
echo 3 - Load Test (50 users, 10 minutes)
echo 4 - Stress Test (200 users, 10 minutes)
echo 5 - Spike Test (100 users spawned instantly)
echo 6 - Custom (Enter your own parameters)
echo.

set /p choice="Enter your choice (1-6): "

if "%choice%"=="1" goto webui
if "%choice%"=="2" goto smoke
if "%choice%"=="3" goto load
if "%choice%"=="4" goto stress
if "%choice%"=="5" goto spike
if "%choice%"=="6" goto custom
echo Invalid choice
goto end

:webui
echo Starting Locust Web UI on http://localhost:8089
locust -f locustfile.py --host=http://localhost:5000
goto end

:smoke
echo Running Smoke Test...
locust -f locustfile.py --host=http://localhost:5000 --users 5 --spawn-rate 1 --run-time 1m --headless
goto end

:load
echo Running Load Test...
locust -f locustfile.py --host=http://localhost:5000 --users 50 --spawn-rate 10 --run-time 10m --headless
goto end

:stress
echo Running Stress Test...
locust -f locustfile.py --host=http://localhost:5000 --users 200 --spawn-rate 20 --run-time 10m --headless
goto end

:spike
echo Running Spike Test...
locust -f locustfile.py --host=http://localhost:5000 --users 100 --spawn-rate 100 --run-time 5m --headless
goto end

:custom
set /p users="Enter number of users: "
set /p spawn_rate="Enter spawn rate (users/sec): "
set /p run_time="Enter run time (e.g., 5m, 300s): "
echo Running custom test with %users% users...
locust -f locustfile.py --host=http://localhost:5000 --users %users% --spawn-rate %spawn_rate% --run-time %run_time% --headless
goto end

:end
echo.
echo Test completed. Press any key to exit.
pause
