"""Missing evidence must never produce release acceptance."""
import copy
import unittest
from release_acceptance import Failure, validate_measurements

class MeasurementsTest(unittest.TestCase):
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
