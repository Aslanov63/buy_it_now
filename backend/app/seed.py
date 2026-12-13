from .database import connect, demo
from .models import listing_model as sql
from .schemas.car_schema import CarInput
from .schemas.user_schema import Signup
from .services.car_service import create_car
from .services.user_service import create_user


def seed():
    if not demo:
        return
    with connect() as s:
        if s.one("SELECT 1 FROM users LIMIT 1"):
            return
        user = create_user(
            s, Signup(name="Alex", email="demo@example.com", password="Marketplace123")
        )
        s.execute(
            "INSERT INTO currency_rate(cof_usd,cof_gbp,cof_azn,cof_pln) VALUES (1.09,0.85,1.85,4.3)"
        )
        models = [
            "Tesla Model X",
            "Tesla Model S",
            "Audi e-tron",
            "Porsche Cayman",
            "Porsche Panamera",
            "Porsche Taycan GTS",
            "Porsche Taycan 4S",
            "Porsche Taycan",
            "Porsche Boxster",
            "Porsche Cayman S",
        ]
        for i in [9, 6, 8, 7, 5, 4, 0, 3, 2, 1]:
            brand, model = models[i].split(" ", 1)
            ev = i in (0, 1, 2, 5, 6, 7)
            car = CarInput(
                equipment=["abs", "heated_seats", "navigation"],
                brand_name=brand,
                model_name=model,
                production_year=2023 - i % 6,
                mileage=18400 + i * 5230,
                engine_volume=0 if ev else 3,
                base_color=["White", "Red", "Grey", "Blue", "Black"][i % 5],
                fuel_type="electric" if ev else "petrol",
                transmission="automatic",
                number_of_gears=1 if ev else 7,
                drivetrain="awd" if ev else "rwd",
                base_type="suv"
                if i in (0, 2)
                else "coupe"
                if i in (3, 8, 9)
                else "sedan",
                status="used",
            )
            price = [
                45900,
                38900,
                32900,
                54500,
                62800,
                85500,
                75000,
                68900,
                43900,
                51000,
            ][i]
            key = s.one(
                sql.CREATE,
                (
                    create_car(s, car),
                    ["Jūrmala", "Riga", "Liepāja", "Riga"][i % 4],
                    price,
                    "+371 00000000",
                    "Demo listing. One owner, full service history and two sets of wheels.",
                    price + [8000, 500, -5000][i % 3],
                    None,
                    user["user_id"],
                ),
            )["listing_id"]
            path = (
                "demo/" + ("featured" if i < 5 else "popular") + str(i % 5 + 1) + ".png"
            )
            s.execute(sql.ADD_IMAGE, (key, 0, True, path, None))
        s.commit()
