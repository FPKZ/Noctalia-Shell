import json
import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import session

class TestSession(unittest.TestCase):
    def test_resolve_executable_class_map(self):
        self.assertEqual(session.resolve_executable("antigravity-ide"), "antigravity-ide")
        self.assertEqual(session.resolve_executable("ai.storyteller.figcraft"), "figcraft")
        self.assertEqual(session.resolve_executable("firefox"), "firefox")
        self.assertEqual(session.resolve_executable("org.kde.dolphin"), "dolphin")
        self.assertEqual(session.resolve_executable("kitty"), "kitty")

    def test_resolve_executable_ignores(self):
        self.assertEqual(session.resolve_executable(""), "")
        self.assertEqual(session.resolve_executable("com-azefsw-audioconnect-desktop-app-MainKt"), "")
        self.assertEqual(session.resolve_executable("steam_app_3678970"), "")

    @patch("session.get_clients")
    def test_save_and_restore_session(self, mock_clients):
        mock_clients.return_value = [
            {"class": "firefox", "workspace": {"id": 2}, "pid": 100},
            {"class": "kitty", "workspace": {"id": 1}, "pid": 200},
            {"class": "noctalia", "workspace": {"id": 1}, "pid": 300},
            {"class": "steam_app_12345", "workspace": {"id": 4}, "pid": 400},
            {"class": "com-azefsw-audioconnect-desktop-app-MainKt", "workspace": {"id": 1}, "pid": 500},
        ]

        with tempfile.NamedTemporaryFile("w+", delete=False) as tf:
            temp_path = tf.name

        try:
            with patch("session.SESSION_FILE", temp_path):
                session.save_session(force=True)

                with open(temp_path, "r") as f:
                    data = json.load(f)

                # Deve conter firefox e kitty, ignorando noctalia, steam_app e audiorelay
                cmds = [item["cmd"] for item in data]
                self.assertIn("firefox", cmds)
                self.assertIn("kitty", cmds)
                self.assertNotIn("noctalia", cmds)
                self.assertNotIn("steam_app_12345", cmds)
                self.assertEqual(len(data), 2)

                # Testar proteção contra sobrescrita vazia sem --force
                mock_clients.return_value = []
                session.save_session(force=False)
                with open(temp_path, "r") as f:
                    preserved_data = json.load(f)
                self.assertEqual(len(preserved_data), 2)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

if __name__ == "__main__":
    unittest.main()
