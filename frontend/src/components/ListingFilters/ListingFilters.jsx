import React from "react";
import { ArrowLeft, RotateCcw, Search, X } from "lucide-react";
import { Link } from "react-router-dom";
import { useMarket } from "../../market";
import {
  bodies,
  modelsFor,
  unique,
  logo,
} from "../../pages/CarsCatalogPage/catalog";
import ModelPicker from "../ModelPicker/ModelPicker";
import "./ListingFilters.css";
export default function ListingFilters({ q, update, count, tab }) {
  const { cars, options, currency } = useMarket();
  const brand = q.brand_name;
  const unit = q.currency || currency;
  const scope = brand ? cars.filter((c) => c.brand_name === brand) : cars;
  const counts = new Map();
  for (const car of scope)
    counts.set(car.model_name, (counts.get(car.model_name) || 0) + 1);
  const change = (k, v) => update({ ...q, [k]: v, currency: unit });
  function select(key, label, values, placeholder) {
    return (
      <label>
        {label}
        <select
          value={q[key] || ""}
          onChange={(e) => change(key, e.target.value)}
        >
          <option value="">{placeholder}</option>
          {values.map((v) => (
            <option key={v} value={v}>
              {bodies[v] ||
                v.charAt(0).toUpperCase() + v.slice(1).replaceAll("_", " ")}
            </option>
          ))}
        </select>
      </label>
    );
  }
  function number(k, label, placeholder, min = 0, max) {
    return (
      <label>
        {label}
        <input
          type="number"
          placeholder={placeholder}
          min={min}
          max={max}
          value={q[k] || ""}
          onChange={(e) => change(k, e.target.value)}
        />
      </label>
    );
  }
  const reset = () => update({ tab, brand_name: brand, results: "1" });
  return (
    <>
      <Link className="backTo" to={"/cars?tab=" + tab}>
        <ArrowLeft size={17} />
        {
          {
            brand: "All brands",
            body: "All body types",
            price: "All price ranges",
          }[tab]
        }
      </Link>
      <h2 className="selectedMake">
        {brand && logo(brand, options.vehicles) && (
          <img alt="" src={logo(brand, options.vehicles)} />
        )}
        {brand || bodies[q.base_type] || "Browse cars"}
      </h2>
      <form
        className="listingFilters"
        onSubmit={(e) => {
          e.preventDefault();
          document
            .getElementById("results")
            .scrollIntoView({ behavior: "smooth" });
        }}
      >
        <div className="criteria">
          {brand && (
            <ModelPicker
              counts={counts}
              models={modelsFor(brand, cars, options.vehicles).sort(
                (a, b) => Number(counts.has(b)) - Number(counts.has(a)),
              )}
              selected={q.model_name}
              change={(list) => change("model_name", list)}
            />
          )}
          {select("base_type", "Body type", Object.keys(bodies), "All types")}
          {select(
            "fuel_type",
            "Fuel",
            options.fields.fuel_type.enum,
            "All fuels",
          )}
          {select(
            "transmission",
            "Transmission",
            options.fields.transmission.enum,
            "Any",
          )}
          {select(
            "city",
            "City",
            unique([...scope.map((c) => c.city), q.city]),
            "All cities",
          )}
          {number(
            "year",
            "Year from",
            "From",
            1887,
            new Date().getFullYear() + 1,
          )}
          {number(
            "until",
            "Year to",
            "To",
            q.year || 1887,
            new Date().getFullYear() + 1,
          )}
          {number("min", "Price from (" + unit + ")", "From")}
          {number("max", "Price to (" + unit + ")", "To", q.min || 0)}
          {number("mileage", "Mileage (km)", "Up to")}
        </div>
        <div className="filterBottom">
          <div className="tags">
            {q.model_name.map((m) => (
              <button
                type="button"
                key={m}
                aria-label={"Remove " + m}
                onClick={() =>
                  change(
                    "model_name",
                    q.model_name.filter((x) => x !== m),
                  )
                }
              >
                {m}
                <X size={14} />
              </button>
            ))}
          </div>
          <button type="button" className="plain" onClick={reset}>
            <RotateCcw size={15} />
            Reset filters
          </button>
          <button>
            <Search size={18} />
            Show {count} {count === 1 ? "car" : "cars"}
          </button>
        </div>
      </form>
    </>
  );
}
