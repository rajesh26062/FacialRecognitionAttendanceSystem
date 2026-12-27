"""Offline guardrails. These tests do not start MySQL or read local credentials."""
import unittest
from unittest.mock import patch

import app_paths
import setup_demo
from database import database_config


class DemoSafetyTests(unittest.TestCase):
    def setUp(self):
        env = dict(DB_HOST="127.0.0.1", DB_PORT="3307", DB_USER="attendance_demo_app",
                   DB_NAME="attendance_demo", DB_PASSWORD="mock-only")
        for mock in (patch.dict("os.environ", env, clear=True),
                     patch("database.dotenv_values", return_value={})):
            mock.start()
            self.addCleanup(mock.stop)

    def test_dedicated_target(self):
        self.assertEqual(setup_demo.demo_settings()["port"], 3307)

    def test_wrong_targets_fail_before_connection(self):
        with patch("mysql.connector.connect") as connect:
            for key, value in [("DB_HOST", "localhost"), ("DB_PORT", "3306"),
                               ("DB_PORT", ""), ("DB_NAME", "other"),
                               ("DB_USER", "root"), ("DB_PASSWORD", " ")]:
                with self.subTest(key=key), patch.dict("os.environ", {key: value}):
                    with self.assertRaises(ValueError):
                        setup_demo.main()
            connect.assert_not_called()

    def test_port_bounds(self):
        for value in ["0", "-1", "65536", "1.0", "１２", "port"]:
            with self.subTest(value=value), patch.dict("os.environ", DB_PORT=value):
                with self.assertRaises(ValueError):
                    database_config()
        for value in ["1", "65535"]:
            with patch.dict("os.environ", DB_PORT=value):
                self.assertEqual(database_config()["port"], int(value))

    def test_private_outputs(self):
        for path in (app_paths.MODEL, app_paths.ATTENDANCE):
            self.assertEqual(path.parent, app_paths.RUNTIME)
