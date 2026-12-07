"""simulates original video by allowing detector to process frames as though they were captured by a camera"""
import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

CONSTANTS = ('EAR_THRESHOLD', 'WARNING_TIME', 'ALERT_TIME', 'LEFT_EYE',
             'RIGHT_EYE', 'DETECTION_CONFIDENCE', 'TRACKING_CONFIDENCE')


def load_detector(config_path):
    config_path = Path(config_path).resolve()
    spec = importlib.util.spec_from_file_location('config', config_path)
    config = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(config)
    for name in CONSTANTS:
        if not hasattr(config, name):
            raise ValueError(f'Configuration is missing {name}')
    path = Path(__file__).with_name('detector.py')
    spec = importlib.util.spec_from_file_location(
        'original_desk_detector', path)
    module = importlib.util.module_from_spec(spec)
    previous_config = sys.modules.get('config')
    sys.modules['config'] = config
    try:
        spec.loader.exec_module(module)
    finally:
        if previous_config is None:
            sys.modules.pop('config', None)
        else:
            sys.modules['config'] = previous_config
    return module, config


def replay_frame(module, detector, frame, timestamp):

    clock = SimpleNamespace(monotonic=lambda: timestamp)
    with patch.object(module, 'time', clock):
        return detector.process_frame(frame)


def prediction_from_status(status):
    states = {
        'AWAKE': 'open',
        'EYES CLOSED': 'closed',
        'DROWSINESS DETECTED': 'closed',
        'WAKE UP!': 'closed',
        'NO FACE DETECTED': 'no_face',
    }
    return states[status]
