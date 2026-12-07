"""Evaluation checks"""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
from evaluate import read_annotations, binary_metrics
from replay import load_detector, replay_frame, prediction_from_status


class OriginalDetectorTests(unittest.TestCase):
    def setUp(self):
        self.module, self.config = load_detector(
            Path(__file__).with_name('configuration.py'))
        with patch.object(self.module.mp.solutions.face_mesh, 'FaceMesh') as factory:
            self.detector = self.module.DrowsinessDetector()
            self.mesh = factory.return_value
        self.frame = np.zeros((480, 640, 3), dtype=np.uint8)

    def observe(self, ear, timestamp):
        landmarks = [SimpleNamespace(x=0.0, y=0.0) for _ in range(468)]
        if ear is None:
            result = SimpleNamespace(multi_face_landmarks=None)
        else:
            height = ear * 20
            points = [(100, 200), (110, 200-height), (130, 200-height),
                      (140, 200), (130, 200+height), (110, 200+height)]
            for indices in (self.config.LEFT_EYE, self.config.RIGHT_EYE):
                for index, (x, y) in zip(indices, points):
                    landmarks[index] = SimpleNamespace(x=x/640, y=y/480)
            result = SimpleNamespace(multi_face_landmarks=[
                                     SimpleNamespace(landmark=landmarks)])
        self.mesh.process.return_value = result
        return replay_frame(self.module, self.detector, self.frame.copy(), timestamp)

    def test_original_ear_and_status(self):
        result = self.observe(0.3, 0)
        self.assertAlmostEqual(result['ear'], 0.3)
        self.assertEqual(result['status'], 'AWAKE')
        self.assertEqual(prediction_from_status(result['status']), 'open')

    def test_warning_alert_reopen(self):
        self.assertEqual(self.observe(0.1, 0)['status'], 'EYES CLOSED')
        self.assertEqual(self.observe(0.1, 1)['status'], 'DROWSINESS DETECTED')
        self.assertTrue(self.observe(0.1, 2)['alert'])
        self.assertFalse(self.observe(0.3, 2.1)['alert'])
        self.assertEqual(self.detector.blink_count, 0)

    def test_blink_and_face_loss(self):
        self.observe(0.1, 0)
        self.assertEqual(self.observe(0.3, 0.2)['blink_count'], 1)
        self.observe(0.1, 1)
        self.assertEqual(self.observe(None, 1.8)['status'], 'NO FACE DETECTED')
        self.assertEqual(self.observe(0.1, 3)['closed_duration'], 0)

    def test_clock_is_restored(self):
        original_time = self.module.time
        self.observe(0.1, 12)
        self.assertIs(self.module.time, original_time)
        self.assertEqual(self.detector.closed_start, 12)

    def test_annotation_labels(self):
        rows = ['0:-1:X:X:X:X:X', '1:1:X:X:X:X:X', '2:1:X:C:X:C:X',
                '3:1:X:C:X:X:X', '4:1:X:X:N:X:X']
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'sample.tag'
            path.write_text('\n'.join(row + ':0' * 12 for row in rows))
            annotations = read_annotations(path)
        self.assertEqual([annotations[i]['label']
                         for i in range(3)], ['open', 'partial', 'closed'])
        self.assertEqual(annotations[3]['exclusion'], 'asymmetric_closure')
        self.assertEqual(annotations[4]['exclusion'], 'eye_not_visible')

    def test_metrics(self):
        metrics = binary_metrics(
            np.array([0, 0, 1, 1]), np.array([0, 1, 1, 1]))
        self.assertEqual(metrics['recall'], 1)
        self.assertEqual(metrics['false_positive_rate'], 0.5)
        self.assertAlmostEqual(metrics['precision'], 2 / 3)


if __name__ == '__main__':
    unittest.main()
