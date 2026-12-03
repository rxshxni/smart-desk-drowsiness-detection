#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "================================"
echo "Smart Desk Automated Tests"
echo "================================"

echo ""
echo "Checking Python syntax..."

python -m compileall -q \
    config.py \
    main.py \
    vision/ \
    sensors/ \
    actuators/ \
    environment/ \
    hardware/ \
    tests/

echo ""
echo "Running environment tests..."

python -m unittest discover \
    -s tests \
    -p "test_environment.py" -v

echo ""
echo "Running ADC0831 tests..."

python -m unittest discover \
    -s tests \
    -p "test_adc0831.py" -v

echo ""
echo "Running simulation tests..."

python -m unittest discover \
    -s tests \
    -p "test_simulation.py" -v

echo ""
echo "================================"
echo "All automated software tests passed."
echo "================================"
