"""Exercise FastAPI and the Supabase SDK with offline HTTP responses."""

from collections import OrderedDict
import io
import json
import os
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from PIL import Image

from app.database import db
from app.main import app
from app.services.user_service import hasher

CAR = dict(
    brand_name="BMW",
    model_name="320",
    production_year=2020,
    mileage=10000,
    engine_volume=2,
    number_of_gears=7,
    base_color="Red",
    drivetrain="rwd",
    transmission="automatic",
    fuel_type="diesel",
    base_type="wagon",
    status="used",
)
SESSION = dict(
    session_id=3,
    user_id=4,
    users=dict(name="Alex", email="alex@example.com", is_active=True),
)
ROW = dict(
    listing_id=2,
    user_id=4,
    listing_price_eur=10000,
    predicted_price_eur=None,
    views_count=1,
    listing_status="active",
    city="Riga",
    description="Test",
    users=dict(name="Alex"),
    cars=dict(**CAR, car_specs=dict(abs=True)),
    listing_images=[],
)


class Marketplace(unittest.TestCase):
    def setUp(self):
        db.cache_clear()
        self.addCleanup(db.cache_clear)
        self.enterContext(
            patch.dict(
                os.environ,
                SUPABASE_URL="https://test.supabase.co",
                SUPABASE_SECRET_KEY="sb_secret_test",
                ML_ACCESS_CODE="",
            )
        )
        self.client = self.enterContext(TestClient(app, base_url="https://testserver"))
        self.client.headers["X-Buy-It-Now"] = "1"
        self.client.cookies.set("bin_session", "test", domain="testserver.local", path="/api")
        self.enterContext(patch("app.security._attempts", OrderedDict()))
        self.steps = []
        self.enterContext(
            patch.object(
                httpx.HTTPTransport, "handle_request", side_effect=self.respond
            )
        )

    def respond(self, request):
        method, suffix, data, status = self.steps.pop(0)
        self.assertEqual(request.method, method)
        self.assertIn(suffix, request.url.path)
        self.assertEqual(request.headers["apikey"], "sb_secret_test")
        self.assertNotIn("authorization", request.headers)
        if callable(data):
            data = data(request)
        return httpx.Response(status, json=data, request=request)

    def tearDown(self):
        self.assertFalse(self.steps)

    def step(self, table, data, method="GET", status=200):
        self.steps.append((method, "/" + table, data, status))

    def test_configuration(self):
        with patch.dict(os.environ, SUPABASE_SECRET_KEY=""):
            self.assertEqual(self.client.get("/api/cars").status_code, 503)
        self.step(
            "listings",
            dict(message="denied", code="42501", details="", hint=""),
            status=403,
        )
        self.assertEqual(self.client.get("/api/cars").status_code, 502)

    def test_catalog(self):
        def second(req):
            self.assertEqual(req.url.params["listing_id"], "lt.2")
            self.assertNotIn("phone", req.url.params["select"])
            self.assertIn("users!listings_user_id_fkey!inner(name)", req.url.params["select"])
            return [dict(ROW, listing_id=1)]

        self.step(
            "listings",
            [
                dict(
                    ROW,
                    listing_images=[
                        dict(
                            storage_path="2/a.webp",
                            thumbnail_path="2/t.webp",
                            position=0,
                            is_main=True,
                        )
                    ],
                )
            ],
        )
        self.step("listings", second)
        self.step("listings", [])
        cars = self.client.get("/api/cars").json()
        self.assertEqual(len(cars), 2)
        self.assertEqual(cars[1]["equipment"], ["abs"])
        self.assertTrue(cars[0]["thumbnail"].endswith("/car-images/2/t.webp"))
        self.step("currency_rate", [])
        self.assertEqual(
            self.client.get("/api/cars/options").json()["rates"], {"EUR": 1}
        )

    def test_browser_protection(self):
        for headers in ({"X-Buy-It-Now": ""}, {"Sec-Fetch-Site": "cross-site"}):
            result = self.client.post("/api/signout", headers=headers)
            self.assertEqual(result.status_code, 403)
            self.assertEqual(result.headers["cache-control"], "no-store")
        result = self.client.post("/api/signup", json={"password": "xyz77"})
        self.assertEqual(result.status_code, 422)
        self.assertNotIn("xyz77", result.text)

    def test_rate_limit(self):
        for _ in range(10):
            self.assertEqual(self.client.post("/api/signin", json={}).status_code, 422)
        self.assertEqual(self.client.post("/api/signin", json={}).status_code, 429)

    def test_session(self):
        payload = {
            "email": "alex@example.com",
            "password": "testing-password1",
            "name": "Alex",
        }
        user = dict(
            user_id=4,
            name="Alex",
            is_active=True,
            password_hash=hasher.hash(payload["password"]),
        )
        self.step("users", [])
        self.step("users", [user], "POST")
        self.step("user_sessions", [{}], "POST")
        response = self.client.post("/api/signup", json=payload)
        response.raise_for_status()
        self.assertNotIn("token", response.json())
        for flag in ("HttpOnly", "Secure", "SameSite=strict", "Path=/api"):
            self.assertIn(flag, response.headers["set-cookie"])
        self.step("users", [user])
        self.assertEqual(self.client.post("/api/signup", json=payload).status_code, 409)
        self.step("users", [user])
        self.step("user_sessions", [{}], "POST")
        response = self.client.post("/api/signin", json=payload)
        response.raise_for_status()
        self.assertNotIn("token", response.json())
        for flag in ("HttpOnly", "Secure", "SameSite=strict", "Path=/api"):
            self.assertIn(flag, response.headers["set-cookie"])
        self.step("user_sessions", [SESSION])
        self.assertEqual(self.client.get("/api/me").json()["id"], 4)
        self.step("user_sessions", [SESSION])
        self.step("user_sessions", [], "DELETE")
        self.client.post("/api/signout").raise_for_status()
        self.assertNotIn("bin_session", self.client.cookies)
        self.assertEqual(self.client.get("/api/me").status_code, 401)

    def test_permissions(self):
        self.step("user_sessions", [SESSION])

        def check(req):
            self.assertEqual(req.url.params["user_id"], "eq.4")
            return []

        self.step("listings", check)
        self.assertEqual(self.client.delete("/api/listings/1").status_code, 404)

    def test_publish(self):
        payload = dict(
            **CAR,
            city="Riga",
            listing_price_eur=12500,
            phone="+37100000000",
            description="Test",
        )
        buf = io.BytesIO()
        Image.new("RGB", (10, 10)).save(buf, "PNG")
        self.step("user_sessions", [SESSION])
        self.step("cars", [{"car_id": 7}], "POST")
        self.step("car_specs", [{}], "POST")
        self.step("listings", [ROW], "POST")
        self.step("object/car-images/2/full/", {"Key": "full"}, "POST")
        self.step("object/car-images/2/thumbnails/", {"Key": "thumb"}, "POST")
        self.step("listing_images", [{}], "POST")
        self.step("listings", [ROW], "PATCH")
        response = self.client.post(
            "/api/listings",
            data={"payload": json.dumps(payload)},
            files={"photos": ("x.png", buf.getvalue(), "image/png")},
        )
        self.assertEqual(response.json(), 2)

    def test_edit_and_sold(self):
        payload = dict(
            **CAR,
            city="Riga",
            listing_price_eur=12500,
            phone="+37100000000",
            description="Test",
        )
        self.step("user_sessions", [SESSION])
        self.step("listings", [dict(ROW, car_id=7)])
        self.step("cars", [{"car_id": 8}], "POST")
        self.step("car_specs", [{}], "POST")
        self.step("listings", [ROW], "PATCH")
        self.step("listings", [])
        self.step("car_specs", [], "DELETE")
        self.step("cars", [], "DELETE")
        self.assertEqual(
            self.client.put(
                "/api/listings/2", data={"payload": json.dumps(payload)}
            ).json(),
            2,
        )
        self.step("user_sessions", [SESSION])
        self.step("listings", [ROW], "PATCH")
        self.client.post("/api/listings/2/sold").raise_for_status()

    def test_favorite_and_detail(self):
        self.step("user_sessions", [SESSION])
        self.step("listings", [ROW])
        self.step("favorites", [], "DELETE")
        self.step("favorites", [{}], "POST")
        self.step("favorites", [{"listing_id": 2}])
        self.step("favorites", [])
        self.assertEqual(self.client.post("/api/favorites/2").json(), [2])
        self.step("listings", [ROW])
        self.step("listings", [ROW], "PATCH")
        self.assertEqual(self.client.get("/api/cars/2").json()["views_count"], 2)

    def test_upload_cleanup(self):
        payload = dict(
            **CAR,
            city="Riga",
            listing_price_eur=12500,
            phone="+37100000000",
            description="Test",
        )
        buf = io.BytesIO()
        Image.new("RGB", (10, 10)).save(buf, "PNG")
        self.step("user_sessions", [SESSION])
        self.step("cars", [{"car_id": 7}], "POST")
        self.step("car_specs", [{}], "POST")
        self.step("listings", [ROW], "POST")
        self.step("object/car-images/2/full/", {"Key": "full"}, "POST")
        self.step(
            "object/car-images/2/thumbnails/",
            dict(message="denied", statusCode=403, error="unauthorized"),
            "POST",
            403,
        )
        self.step("listings", [], "DELETE")
        self.step("object/car-images", [], "DELETE")
        self.step("listings", [])
        self.step("car_specs", [], "DELETE")
        self.step("cars", [], "DELETE")
        response = self.client.post(
            "/api/listings",
            data={"payload": json.dumps(payload)},
            files={"photos": ("x.png", buf.getvalue(), "image/png")},
        )
        self.assertEqual(response.status_code, 502)

    def test_prediction(self):
        self.step("user_sessions", [SESSION])
        with (
            patch.dict(
                os.environ,
                PREDICT_URL="http://localhost/predict",
                ML_ACCESS_CODE="test",
                ML_PRICE_FIELD="predicted_price",
            ),
            patch("app.services.prediction_service.httpx.post") as post,
        ):
            post.return_value.raise_for_status.return_value.json.return_value = {
                "predicted_price": 12345
            }
            self.assertEqual(
                self.client.post("/api/cars/predict-price", json=CAR).json()[
                    "predicted_price_eur"
                ],
                12345,
            )
            payload = post.call_args.kwargs["json"]
            self.assertEqual(payload["body_type"], "universal")
            self.assertEqual(payload["brand"], "BMW")
            self.assertEqual(payload["access_code"], "test")
            self.assertNotIn("base_color", payload)
            self.step("user_sessions", [SESSION])
            self.client.post("/api/cars/predict-price", json=dict(CAR, fuel_type="petrol"))
            self.assertEqual(post.call_args.kwargs["json"]["fuel"], "gasoline")

    def test_imported_valuation(self):
        self.step("listings", [ROW])
        with patch("app.services.listing_service.predict", return_value=12500) as model:
            result = self.client.post("/api/cars/2/valuation")
            self.assertEqual(result.json()["predicted_price_eur"], 12500)
            self.assertEqual(model.call_args.args[0].equipment, ["abs"])

    def test_saved_valuation(self):
        self.step("listings", [dict(ROW, predicted_price_eur=9000)])
        with patch("app.services.listing_service.predict") as model:
            self.assertEqual(self.client.post("/api/cars/2/valuation").json()["predicted_price_eur"], 9000)
            model.assert_not_called()

    def test_listing_rejects_mismatched_brand(self):
        self.step("user_sessions", [SESSION])
        payload = dict(CAR, model_name="Corolla", listing_price_eur=10000,
                       city="Riga", phone="12345678", description="Test")
        response = self.client.post("/api/listings", data={"payload": json.dumps(payload)})
        self.assertEqual(response.status_code, 422)
        self.assertIn("selected brand", response.json()["detail"])

    def test_signup_requires_digit_and_length(self):
        for password in ("abcdefgh", "1234567"):
            result = self.client.post("/api/signup", json={
                "name": "Alex", "email": "alex@example.com", "password": password
            })
            self.assertEqual(result.status_code, 422)

    def test_listing_limits(self):
        from app.schemas.listing_schema import ListingInput
        payload = dict(CAR, city="Riga", phone="12345678", description="Test",
                       listing_price_eur=10000)
        for key, value in [("city", "123"), ("phone", "1-------"),
                           ("listing_price_eur", 0), ("equipment", ["unknown"]),
                           ("number_of_gears", 11), ("mileage", -1)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                ListingInput.model_validate({**payload, key: value})
