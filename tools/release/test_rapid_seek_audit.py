import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fixtures'))
from verify_youtube_controls import validate_seek_times

class RapidAuditTest(unittest.TestCase):
    def test_complete_and_duplicate_base_positions(self):
        self.assertTrue(validate_seek_times([20,30,20]+[30,20]*6+[35]))
        self.assertTrue(validate_seek_times([20,30,20]+[20,30,20]*6+[35]))
    def test_missing_reverse_wrong_distance_or_missing_pause_target(self):
        self.assertFalse(validate_seek_times([20,30,20,35]))
        self.assertFalse(validate_seek_times([20,30,10]+[30,20]*6+[35]))
        self.assertFalse(validate_seek_times([20,30,20]+[30,20]*6))
