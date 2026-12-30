import tempfile, unittest
from pathlib import Path
from unittest.mock import Mock
from studio.app import ResidentEngine

class ScratchTest(unittest.TestCase):
    def test_empty_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            e=ResidentEngine()
            e.scratch=Path(tmp)/'mine'
            e.scratch.mkdir()
            e.proc=Mock(pid=123)
            empty=e.scratch/'tela_serve_123_1'
            empty.mkdir()
            unrelated=e.scratch/'tela_serve_456_1'
            unrelated.mkdir()
            keep=e.scratch/'tela_serve_123_2'
            keep.mkdir()
            (keep/'file').write_text('preserve')
            e.stop()
            self.assertFalse(empty.exists())
            self.assertTrue(unrelated.exists())
            self.assertEqual((keep/'file').read_text(),'preserve')
