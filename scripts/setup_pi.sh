#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

echo "======================================"
echo "Smart Desk Raspberry Pi Setup"
echo "======================================"

if [ "$(uname -s)" != "Linux" ]; then
    echo "Run this script on the Raspberry Pi only."
    exit 1
fi

if [ ! -f /proc/device-tree/model ] ||
   ! grep -aq "Raspberry Pi" /proc/device-tree/model; then
    echo "Raspberry Pi hardware not detected."
    exit 1
fi

echo "System information:"
uname -m
python3 --version

echo "Installing system dependencies..."

sudo apt update

sudo apt install -y \
    python3-pip \
    python3-venv \
    python3-dev \
    build-essential \
    libgl1 \
    libglib2.0-0 \
    libgpiod-dev \
    i2c-tools \
    git

echo "Enabling SPI and I2C..."

sudo raspi-config nonint do_spi 0
sudo raspi-config nonint do_i2c 0

echo "Creating Python virtual environment..."

python3 -m venv .venv

source .venv/bin/activate

python -m pip install --upgrade pip setuptools wheel

echo "Installing software dependencies..."

python -m pip install -r requirements.txt

echo "Installing hardware dependencies..."

python -m pip install -r requirements-pi.txt

echo "Running automated software tests..."

python -m unittest discover \
    -s tests -p "test_environment.py" -v

python -m unittest discover \
    -s tests -p "test_adc0831.py" -v

echo "Setup completed."
echo "Reboot the Raspberry Pi before hardware testing."
