import io
import unittest
import zipfile
from candidate_preflight import apk_assets

def apk(extra):
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for n,v in [('assets/omni.ja',b'engine'),('classes.dex',b'x'),('lib/arm64-v8a/lib.so',b'x'),*extra]: z.writestr(n,v)
    return stream.getvalue()

class ResourceCaseTest(unittest.TestCase):
    def test_android_resource_case_distinction(self):
        self.assertEqual(apk_assets(apk([('res/zR.png',b'a'),('res/zr.png',b'b')]),{},b'engine'),1)

    def test_duplicate_resource_and_colliding_assets_refused(self):
        for extra in [[('res/a',b'a'),('res/a',b'b')],[('assets/X',b'a'),('assets/x',b'b')]]:
            with self.assertRaises(ValueError): apk_assets(apk(extra),{},b'engine')
