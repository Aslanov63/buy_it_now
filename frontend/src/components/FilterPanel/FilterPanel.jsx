import React, { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useMarket } from "../../market";
import "./FilterPanel.css";
import { Search } from "lucide-react";
export default function Filter({ home }) {
  const { cars, currency } = useMarket(),
    go = useNavigate(),
    [q] = useSearchParams();
  const [brand, set] = useState(q.get("brand_name") || "");
  return (
    <form
      className="filters"
      onSubmit={(e) => {
        e.preventDefault();
        const p = new URLSearchParams(new FormData(e.target));
        p.set("currency", currency);
        go("/cars?" + p);
      }}
    >
      {Object.entries({
        brand_name: "Brand",
        model_name: "Model",
        city: "City",
      }).map(([field, label]) => (
        <label key={field}>
          {label}
          <select
            name={field}
            key={field === "model_name" ? brand : field}
            onChange={
              field === "brand_name" ? (e) => set(e.target.value) : undefined
            }
            defaultValue={q.get(field) || ""}
          >
            <option value="">
              All {label === "City" ? "cities" : label.toLowerCase() + "s"}
            </option>
            {[
              ...new Set(
                cars
                  .filter(
                    (c) =>
                      field !== "model_name" ||
                      !brand ||
                      brand === c.brand_name,
                  )
                  .map((c) => c[field])
                  .filter(Boolean),
              ),
            ]
              .sort()
              .map((v) => (
                <option key={v}>{v}</option>
              ))}
          </select>
        </label>
      ))}
      {!home && (
        <label>
          Year from
          <input
            name="year"
            type="number"
            min="1887"
            placeholder="Any year"
            defaultValue={q.get("year")}
          />
        </label>
      )}
      <label>
        Max price ({currency})
        <input
          name="max"
          type="number"
          min="1"
          placeholder="Any price"
          defaultValue={q.get("max")}
        />
      </label>
      <button>
        <Search size={19} />
        Search
      </button>
    </form>
  );
}
