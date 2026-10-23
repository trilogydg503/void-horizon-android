"""Missing evidence must never produce release acceptance."""
import copy
import unittest
from release_acceptance import Failure, validate_measurements, fully_drawn_ms, RELEASE, DEBUG

class MeasurementsTest(unittest.TestCase):
    def test_short_android_release_component(self):
        self.assertEqual(fully_drawn_ms('Fully drawn com.voidhorizon.browser/.MainActivity: +857ms', RELEASE),857)
        self.assertIsNone(fully_drawn_ms('Fully drawn com.voidhorizon.browser/.MainActivity: +857ms', DEBUG))

    def test_complete_measurements(self):
        validate_measurements({'cold_starts':[{'first_frame_ms':150,'ready_ms':400}], 'pss_kb':{'processes':3,'total':40000}})

    def test_missing_measurements_refused(self):
        good = {'cold_starts':[{'first_frame_ms':150,'ready_ms':400}], 'pss_kb':{'processes':3,'total':40000}}
        for field in ('first_frame_ms','ready_ms'):
            value = copy.deepcopy(good); value['cold_starts'][0][field] = None
            with self.assertRaises(Failure): validate_measurements(value)
        for field in ('processes','total'):
            value = copy.deepcopy(good); value['pss_kb'][field] = 0
            with self.assertRaises(Failure): validate_measurements(value)
