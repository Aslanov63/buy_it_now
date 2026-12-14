export const zones = {
  body: [
    "Body",
    "base_type brand_name model_name production_year status base_color alarm keyless sunroof",
  ],
  engine: ["Engine", "engine_volume fuel_type"],
  gearbox: ["Gearbox", "transmission number_of_gears"],
  drive: ["Drivetrain", "drivetrain tcs"],
  cabin: [
    "Interior",
    "heated_seats leather_seats ac climate_control airbag multimedia car_play navigation cruise_control adaptive_cruise",
  ],
  wheels: ["Wheels", "alloy_wheels air_suspension abs"],
  lights: ["Lights", "led_lights xenon_lights intelligent_lights"],
  rear: ["Rear", "rear_camera park_sensors tow_bar"],
  dash: ["Dashboard", "mileage service_book"],
};
export function fieldKey(input) {
  return input.name === "equipment" ? input.value : input.name;
}
export function zoneFor(key) {
  return Object.keys(zones).find((z) => zones[z][1].split(" ").includes(key));
}
// Sprite cell, front and rear hubs, hood centre.
export const models = {
  sedan: [0, 270, 258, 449, 235, 166, 183],
  coupe: [1, 280, 257, 458, 234, 170, 184],
  suv: [2, 279, 253, 449, 231, 154, 157],
  van: [3, 261, 265, 448, 243, 143, 169],
  commercial_van: [4, 264, 267, 447, 244, 146, 164],
  hatchback: [5, 282, 254, 462, 241, 165, 179],
  wagon: [6, 274, 236, 451, 217, 155, 158],
  convertible: [7, 265, 231, 447, 206, 151, 159],
  pickup: [8, 261, 237, 448, 216, 139, 130],
};
