import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fixtures'))
from verify_frame_probe import audit

def rows(run, paths, t=100.0):
    return [{'path': f'{p}?run={run}&case=x', 't': t} for p in paths]

COMPLETE = ['/cold.html', '/ok/allowed.js', '/ok/frame.html', '/ok/frame-inner.gif']

class FrameProbeAuditTest(unittest.TestCase):
    def test_complete_loads_pass_and_frameless_steps_are_not_loads(self):
        data = rows('bug035ab0a', COMPLETE) + rows('bug035ab0b', COMPLETE) + rows('bug035ab0p', ['/scriptlet.html'])
        self.assertEqual(audit(data, 0), (2, []))
    def test_historical_signature_frame_without_inner_image_fails(self):
        count, failed = audit(rows('bug035ab1a', COMPLETE[:-1]), 0)
        self.assertEqual(count, 1)
        self.assertEqual([run for run, _ in failed], ['bug035ab1a'])
        self.assertIn('frameInner=False', failed[0][1])
    def test_duplicate_document_leak_and_old_rows(self):
        data = rows('bug035ab2a', COMPLETE + ['/cold.html']) + rows('bug035ab3a', COMPLETE + ['/ads/frame.html'])
        data += rows('bug035ab4a', ['/cold.html'], t=1.0)
        count, failed = audit(data, 50)
        self.assertEqual(count, 2)
        self.assertEqual([run for run, _ in failed], ['bug035ab2a', 'bug035ab3a'])
    def test_other_runs_ignored(self):
        self.assertEqual(audit(rows('searchprivacy', ['/cold.html']), 0), (0, []))

if __name__ == '__main__':
    unittest.main()
