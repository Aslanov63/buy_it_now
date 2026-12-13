import models from "./models.json";

export const bodies = {
  sedan: "Sedan",
  suv: "SUV",
  hatchback: "Hatchback",
  wagon: "Wagon",
  coupe: "Coupe",
  convertible: "Convertible",
  pickup: "Pickup",
  van: "Van",
  commercial_van: "Commercial van",
};
export const unique = (items) =>
  [...new Set(items.filter(Boolean))].sort((a, b) =>
    a.localeCompare(b, "en", { numeric: true }),
  );
export const makes = (cars) =>
  unique([...Object.keys(models), ...cars.map((c) => c.brand_name)]);
export const modelsFor = (brand, cars) =>
  unique([
    ...(Object.hasOwn(models, brand) ? models[brand] : []),
    ...cars.filter((c) => c.brand_name === brand).map((c) => c.model_name),
  ]);
export const logo = (brand) =>
  Object.hasOwn(models, brand)
    ? "/brands/" +
      (brand === "VAZ" ? "lada" : brand.toLowerCase().replaceAll(" ", "-")) +
      ".png"
    : null;
export function filters(params) {
  return {
    ...Object.fromEntries(params),
    model_name: params.getAll("model_name").filter(Boolean),
  };
}
export function searchParams(values) {
  const p = new URLSearchParams();
  for (const [key, value] of Object.entries(values)) {
    for (const entry of [].concat(value))
      if (entry !== "" && entry != null) p.append(key, entry);
  }
  return p;
}
export function matches(c, q, rates) {
  const price = c.listing_price_eur * (rates[q.currency] || 1);
  return (
    ["brand_name", "base_type", "fuel_type", "city", "transmission"].every(
      (k) => !q[k] || c[k] === q[k],
    ) &&
    (!q.model_name?.length || q.model_name.includes(c.model_name)) &&
    (!q.year || c.production_year >= Number(q.year)) &&
    (!q.until || c.production_year <= Number(q.until)) &&
    (!q.min || price >= Number(q.min)) &&
    (!q.max || price <= Number(q.max)) &&
    (!q.mileage || c.mileage <= Number(q.mileage))
  );
}
