# Smart Desk Drowsiness Detection System

## Overview

A Raspberry Pi-based smart desk system designed to detect
signs of drowsiness in students while studying. The system
combines computer vision, environmental monitoring, and
sensor-based interaction to provide real-time alerts.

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

- Raspberry Pi
- Arducam
- DHT11 Temperature and Humidity Sensor
- Touch Sensor
- Red LED
- Resistor
- Breadboard
- Jumper Wires

## Software and Technologies

- Python
- OpenCV
- MediaPipe
- NumPy
- Raspberry Pi GPIO

## System Functionality

1. The touch sensor activates the monitoring system.
2. The Arducam captures the user's face in real time.
3. Computer vision monitors eye closure using the
   Eye Aspect Ratio (EAR).
4. Prolonged eye closure triggers a drowsiness alert.
5. The red LED activates to alert the user.
6. The DHT11 sensor monitors temperature and humidity.
7. The touch sensor deactivates the monitoring system.

## Project Structure

- `vision/`: Camera and drowsiness detection
- `sensors/`: Environmental and touch sensors
- `actuators/`: LED alert system
- `tests/`: Individual component testing
- `docs/`: Hardware setup and documentation
- `main.py`: Main system integration
- `config.py`: System configuration
- `requirements.txt`: Python dependencies

## Development Progress

## Development Progress

- [x] Repository setup
- [x] Real-time eye detection
- [x] Drowsiness detection
- [x] MacBook camera testing
- [ ] Advanced drowsiness detection
- [ ] Arducam integration
- [ ] DHT11 sensor integration
- [ ] Touch sensor integration
- [ ] LED alert integration
- [ ] Full system integration
- [ ] Testing and performance evaluation

## Project Status

Currently under development.
