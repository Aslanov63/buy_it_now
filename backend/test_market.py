"""Run from backend with python -m unittest. Uses a disposable database."""

import os, tempfile, unittest, io, json
from unittest.mock import patch
from PIL import Image
from fastapi.testclient import TestClient


class Marketplace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        env = patch.dict(
            os.environ,
            DATABASE_URL=f"sqlite:///{tmp.name}/test.db",
            UPLOAD_DIR=f"{tmp.name}/uploads",
            ML_URL="",
            PREDICT_URL="",
            SUPABASE_KEY="",
            SUPABASE_SECRET_KEY="",
            SUPABASE_SERVICE_ROLE_KEY="",
            SUPABASE_URL="",
            SEED_DEMO="1",
            ML_ACCESS_CODE="",
        )
        env.start()
        cls.addClassCleanup(env.stop)
        from app.main import app

        cls.client = cls.enterClassContext(TestClient(app))

    def test_storage_headers(self):
        from app.services.image_service import storage_headers

        self.assertEqual(
            storage_headers("sb_secret_example"), {"apikey": "sb_secret_example"}
        )
        self.assertEqual(storage_headers("legacy")["Authorization"], "Bearer legacy")

    def test_auth_and_permissions(self):
        c = self.client
        credentials = {
            "email": "test@example.com",
            "password": "testing-password",
            "name": "Tester",
        }
        u = c.post("/api/signup", json=credentials)
        self.assertEqual(u.status_code, 200)
        auth = {"Authorization": "Bearer " + u.json()["token"]}
        self.assertEqual(c.post("/api/signup", json=credentials).status_code, 409)
        self.assertEqual(c.delete("/api/listings/1", headers=auth).status_code, 404)
        self.assertEqual(c.post("/api/listings/1/sold", headers=auth).status_code, 404)
        self.assertEqual(
            c.get("/api/me", headers=auth).json()["email"], credentials["email"]
        )
        c.post("/api/signout", headers=auth)
        self.assertEqual(c.get("/api/me", headers=auth).status_code, 401)

    def test_photos_and_prediction(self):
        c = self.client
        token = c.post(
            "/api/signin",
            json={"email": "demo@example.com", "password": "Marketplace123"},
        ).json()["token"]
        auth = {"Authorization": "Bearer " + token}
        listings = c.get("/api/cars").json()
        self.assertEqual(len(listings), 10)
        data = {**listings[0], "phone": "+37100000000", "base_type": "wagon"}
        self.assertIsNone(
            c.post("/api/cars/predict-price", json=data, headers=auth).json()[
                "predicted_price_eur"
            ]
        )
        with (
            patch.dict(
                os.environ, ML_URL="http://localhost/predict", ML_ACCESS_CODE="test"
            ),
            patch("app.services.prediction_service.httpx.post") as post,
        ):
            post.return_value.raise_for_status.return_value.json.return_value = {
                "predicted_price": 12345
            }
            self.assertEqual(
                c.post("/api/cars/predict-price", json=data, headers=auth).json()[
                    "predicted_price_eur"
                ],
                12345,
            )
            self.assertEqual(post.call_args.kwargs["json"]["body_type"], "universal")

        def publish(raw):
            return c.post(
                "/api/listings",
                headers=auth,
                data={"payload": json.dumps(data)},
                files={"photos": ("car.png", raw, "image/png")},
            )

        self.assertEqual(publish(b"invalid").status_code, 422)
        buf = io.BytesIO()
        Image.new("RGB", (10, 10)).save(buf, "PNG")
        key = publish(buf.getvalue()).json()
        item = c.get(f"/api/cars/{key}").json()
        self.assertEqual(item["views_count"], 1)
        self.assertNotIn("phone", item)
        self.assertEqual(c.get(item["thumbnail"]).headers["content-type"], "image/webp")
        self.assertEqual(
            c.delete(f"/api/listings/{key}", headers=auth).status_code, 200
        )
        self.assertEqual(c.get(item["thumbnail"]).status_code, 404)
        self.assertEqual(len(c.get("/api/cars").json()), 10)
