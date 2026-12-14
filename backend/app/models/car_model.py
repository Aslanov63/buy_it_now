import json
from pathlib import Path

vehicles = json.loads(Path(__file__).with_name("vehicles.json").read_text(encoding="utf-8"))

features = "abs tcs airbag park_sensors rear_camera alarm ac cruise_control climate_control heated_seats leather_seats xenon_lights intelligent_lights multimedia car_play alloy_wheels sunroof air_suspension navigation adaptive_cruise keyless service_book tow_bar led_lights".split()
