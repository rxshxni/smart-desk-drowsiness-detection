# =====================================
# CAMERA CONFIGURATION
# =====================================

CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480


# =====================================
# DROWSINESS DETECTION
# =====================================

EAR_THRESHOLD = 0.20
WARNING_TIME = 1.0
ALERT_TIME = 2.0

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

DETECTION_CONFIDENCE = 0.5
TRACKING_CONFIDENCE = 0.5


# =====================================
# ENVIRONMENT CONFIGURATION
# =====================================

TARGET_TEMP_F = 70.0
MIN_TEMP_F = 67.0
MAX_TEMP_F = 73.0

MIN_HUMIDITY = 30.0
MAX_HUMIDITY = 50.0

LOW_LIGHT_THRESHOLD = 25.0
HIGH_LIGHT_THRESHOLD = 90.0

SENSOR_READ_INTERVAL = 2.5


# =====================================
# HARDWARE CONFIGURATION
# Pending final schematic verification
# =====================================

DHT_PIN = None
TOUCH_PIN = None
LED_PIN = None

ADC_SPI_BUS = None
ADC_SPI_DEVICE = None

LIGHT_BRIGHTER_IS_HIGHER = True


# =====================================
# SIMULATION CONFIGURATION
# For development on Mac
# =====================================

SIMULATED_TEMP_F = 70.0
SIMULATED_HUMIDITY = 42.0
SIMULATED_LIGHT = 65.0

