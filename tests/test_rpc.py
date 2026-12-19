import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pypresence import ActivityType, StatusDisplayType
from src.api import BackendAPI
from src.core.discord_detect import detect_discord_processes
from src.core.discord_rpc import RPCController
from src.services.uploader import detect_mime_and_ext, upload_image_bytes


class RichDiscTests(unittest.TestCase):
    def test_discord_detector_shape(self):
        res = detect_discord_processes()
        self.assertIn("running", res)
        self.assertIn("clients", res)
        self.assertIn("ipc_pipes", res)
        self.assertIn("ipc_ready", res)
        self.assertIsInstance(res["clients"], list)
        self.assertIsInstance(res["ipc_pipes"], list)

    def test_modern_rpc_payload_fields(self):
        ctrl = RPCController()
        data = {
            "activity_type": 3,          # Watching
            "status_display_type": 1,    # State in friends list
            "activity_name": "Cinema",
            "details": "Episode 12",
            "details_url": "https://solyndei.github.io/",
            "state_tags": ["Night Mode", "AFK"],
            "state_url": "https://github.com/SolynDei/rich-disc",
            "large_img": "https://example.com/a.gif",
            "large_text": "Main Art",
            "large_url": "https://example.com/large",
            "small_img": "https://example.com/b.png",
            "small_text": "Badge",
            "small_url": "https://example.com/small",
            "party_current": 2,
            "party_max": 5,
            "b1_label": "Web",
            "b1_url": "https://solyndei.github.io/",
            "time_mode": "progress_bar",
            "custom_timestamp": "4",
        }
        ctrl._compute_timestamps(data)
        kw = ctrl.build_payload_kwargs(data, current_tag_index=1)
        self.assertEqual(kw["activity_type"], ActivityType.WATCHING)
        self.assertEqual(kw["status_display_type"], StatusDisplayType.STATE)
        self.assertEqual(kw["name"], "Cinema")
        self.assertEqual(kw["details"], "Episode 12")
        self.assertEqual(kw["details_url"], "https://solyndei.github.io/")
        self.assertEqual(kw["state"], "AFK")
        self.assertEqual(kw["state_url"], "https://github.com/SolynDei/rich-disc")
        self.assertEqual(kw["large_url"], "https://example.com/large")
        self.assertEqual(kw["small_url"], "https://example.com/small")
        self.assertEqual(kw["party_size"], [2, 5])
        self.assertEqual(len(kw["buttons"]), 1)
        self.assertIsNotNone(kw.get("start"))
        self.assertIsNotNone(kw.get("end"))
        self.assertGreater(kw["end"], kw["start"])

    def test_uploader_mime_and_size_guard(self):
        mime, ext = detect_mime_and_ext(b"GIF89a\x01\x00")
        self.assertEqual((mime, ext), ("image/gif", "gif"))
        res_empty = upload_image_bytes(b"", {})
        self.assertFalse(res_empty["ok"])

    def test_backend_loads_cleanly(self):
        api = BackendAPI()
        cfg = api.load_config()
        self.assertTrue(len(cfg.get("pixabay_api_key", "")) < 120)
        st = api.get_status()
        self.assertIn("discord_running", st)
        self.assertIn("cache", st)


if __name__ == "__main__":
    unittest.main()
