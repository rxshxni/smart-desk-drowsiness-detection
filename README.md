# Smart Desk Drowsiness Detection System

## Overview

A Raspberry Pi-based smart desk system designed to detect signs of drowsiness in students while studying. The system combines computer vision, environmental monitoring, and touch-based interaction to provide real-time alerts and study environment recommendations.

## Course Information

- University: Rutgers University
- Course: Embedded Systems on Mobile Device AI
- Semester: Fall 2026
- Team: Team 9 (Raspberry Pi)

## Team Members

- Thomas Trieu
- Advaith Subramanian Sahasranamam
- Roshani Patel
- Sanjana Ashok

## Hardware Components

- Raspberry Pi 3 Model B
- Arducam Mini 2MP Plus (OV2640)
- DHT22 Temperature and Humidity Sensor
- TTP223B Touch Sensor
- ADC0831 8-bit Analog-to-Digital Converter
- Photoresistor (LDR)
- Red LED
- Resistors
- Breadboard
- Jumper wires

## Software and Technologies

- Python
- OpenCV
- MediaPipe Face Mesh
- NumPy
- GPIO Zero
- SPI
- I2C
- Adafruit CircuitPython DHT

## System Features

### Drowsiness Detection

- Real-time facial landmark detection.
- Eye Aspect Ratio (EAR) calculation.
- Blink monitoring.
- Eye closure duration tracking.
- Drowsiness warning after prolonged eye closure.
- Red LED alert activation.

### Environment Monitoring

A separate dashboard monitors room conditions and provides recommendations.

| Parameter | Target or recommended range |
|---|---|
| Temperature | 70°F |
| Comfortable temperature | 67–73°F |
| Humidity | 30–50% |
| Relative light level | 25–90% |

The system recommends increasing or decreasing room temperature and adjusting lighting when necessary. These are configurable comfort thresholds.

### Touch Activation

The touch sensor activates and deactivates camera monitoring, allowing the camera to remain inactive when monitoring is not needed.

## GPIO Configuration

All GPIO numbers use BCM numbering.

| Component | BCM GPIO | Physical Pin |
|---|---|---|
| DHT22 DATA | GPIO 4 | 7 |
| Touch sensor SIG | GPIO 17 | 11 |
| Red LED | GPIO 18 | 12 |
| Arducam SDA | GPIO 2 | 3 |
| Arducam SCL | GPIO 3 | 5 |
| SPI MOSI | GPIO 10 | 19 |
| SPI MISO | GPIO 9 | 21 |
| SPI SCLK | GPIO 11 | 23 |
| Arducam CS | GPIO 8 (CE0) | 24 |
| ADC0831 CS | GPIO 7 (CE1) | 26 |

The Arducam and ADC0831 share SPI bus 0 and use separate chip-select lines.

## Operating Modes

### Simulation Mode

Allows software development and testing on a computer without Raspberry Pi hardware.

Uses the computer's camera and simulated environmental sensor readings.

Run:

`python main.py --mode simulation`

| Key | Function |
|---|---|
| T | Toggle camera monitoring |
| W | Increase temperature |
| S | Decrease temperature |
| H | Increase humidity |
| J | Decrease humidity |
| L | Increase light level |
| K | Decrease light level |
| Q | Exit application |

### Raspberry Pi Mode

Uses the physical camera, environmental sensors, touch sensor, and LED.

Run:

`python main.py --mode pi`

Physical hardware validation is required before deployment.

## Installation

### Computer Development Setup

1. Create a virtual environment using `python3 -m venv .venv`.
2. Activate it using `source .venv/bin/activate`.
3. Install dependencies using `pip install -r requirements.txt`.
4. Run the application in simulation mode.

### Raspberry Pi Setup

1. Clone the project repository.
2. Verify operating system and Python compatibility.
3. Run `bash scripts/setup_pi.sh`.
4. Reboot the Raspberry Pi.
5. Test individual hardware components before running the full system.

## Hardware Testing

Run these commands from the project root on the Raspberry Pi.

| Component | Command |
|---|---|
| DHT22 | `python -m tests.test_dht22` |
| Light sensor | `python -m tests.test_light` |
| Touch sensor | `python -m tests.test_touch` |
| LED | `python -m tests.test_led` |
| Arducam | `python -m tests.test_arducam` |

## Automated Software Testing

Environment monitoring tests:

`python -m unittest discover -s tests -p "test_environment.py" -v`

ADC0831 software tests:

`python -m unittest discover -s tests -p "test_adc0831.py" -v`

## Project Structure

- `vision/`: Camera drivers and drowsiness detection.
- `sensors/`: Temperature, humidity, light, and touch sensors.
- `actuators/`: LED alert control.
- `environment/`: Environment monitoring and dashboard.
- `hardware/`: Physical hardware and simulation controllers.
- `tests/`: Automated and individual hardware tests.
- `scripts/`: Raspberry Pi setup scripts.
- `docs/`: Project documentation.
- `config.py`: Central system configuration.
- `main.py`: Main application.
- `requirements.txt`: Core Python dependencies.
- `requirements-pi.txt`: Raspberry Pi dependencies.
- `smart_desk.fzz`: Fritzing circuit design.
- `smart_desk_bb.png`: Breadboard diagram.
- `smart_desk_schem.png`: Circuit schematic.

## Development Progress

- [x] Repository setup
- [x] Real-time eye detection
- [x] Drowsiness detection
- [x] MacBook camera testing
- [x] Environment dashboard
- [x] Simulation mode
- [x] Touch activation logic
- [x] GPIO configuration
- [x] DHT22 driver implementation
- [x] ADC0831 driver implementation
- [x] LED driver implementation
- [x] Arducam image capture implementation
- [ ] Raspberry Pi installation validation
- [ ] Individual hardware testing
- [ ] ADC0831 calibration
- [ ] Arducam performance evaluation
- [ ] Full hardware integration testing
- [ ] Final performance evaluation

## Project Status

Software development and simulation testing are substantially complete. Physical hardware integration and validation are in progress.
