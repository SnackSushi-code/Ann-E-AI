import unittest
from unittest.mock import patch

import httpx
from pydantic import ValidationError

from anne.__main__ import main
from anne.app import Settings, create_app


class ConfigurationTests(unittest.TestCase):
    @patch.dict("os.environ", {}, clear=True)
    def test_local_defaults(self):
        self.assertEqual((Settings().host, Settings().port), ("127.0.0.1", 8000))

    @patch.dict("os.environ", {"ANN_E_PORT": "8210"}, clear=True)
    @patch("anne.__main__.uvicorn.run")
    def test_startup(self, run):
        main()
        self.assertEqual(run.call_args.kwargs["port"], 8210)
        self.assertEqual(run.call_args.kwargs["host"], "127.0.0.1")

    @patch.dict("os.environ", {"ANN_E_HOSST": "secret-placeholder"}, clear=True)
    @patch("anne.__main__.uvicorn.run")
    def test_unknown_key(self, run):
        with self.assertRaises(SystemExit) as failure:
            main()
        self.assertIn("ANN_E_", str(failure.exception))
        self.assertNotIn("secret-placeholder", str(failure.exception))
        run.assert_not_called()

    def test_invalid_settings(self):
        for key, value in [
            ("HOST", "0.0.0.0"),
            ("PORT", "0"),
            ("PORT", "65536"),
            ("ENV", "production"),
            ("LOG_LEVEL", "DEBUG"),
        ]:
            with self.subTest(key=key, value=value):
                with patch.dict("os.environ", {"ANN_E_" + key: value}, clear=True):
                    with self.assertRaises(ValidationError):
                        Settings()

    @patch.dict("os.environ", {"ANN_E_PORT": "private-test-value"}, clear=True)
    @patch("anne.__main__.uvicorn.run")
    def test_invalid_config_stops_before_binding(self, run):
        with self.assertRaises(SystemExit) as failure:
            main()
        self.assertNotIn("private-test-value", str(failure.exception))
        run.assert_not_called()


class HealthTests(unittest.IsolatedAsyncioTestCase):
    async def test_health(self):
        transport = httpx.ASGITransport(app=create_app())
        async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
            response = await client.get("/health")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json(), {"status": "ok"})
            self.assertEqual((await client.post("/health")).status_code, 405)
            for path in ("/docs", "/redoc", "/openapi.json"):
                self.assertEqual((await client.get(path)).status_code, 404)
