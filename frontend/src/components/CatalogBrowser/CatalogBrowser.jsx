import React, { useState } from "react";
import { Link } from "react-router-dom";
import { CarFront, Shapes, Wallet, Search, ArrowRight } from "lucide-react";
import { useMarket } from "../../market";
import {
  makes,
  bodies,
  logo,
  matches,
  searchParams,
} from "../../pages/CarsCatalogPage/catalog";
import BodyArt from "../BodyArt/BodyArt";
import "./CatalogBrowser.css";

const tabs = [
  ["brand", "By brand", Shapes],
  ["body", "By body type", CarFront],
  ["price", "By price", Wallet],
];
const budgets = [
  [0, 4999],
  [5000, 9999],
  [10000, 14999],
  [15000, 24999],
  [25000, 39999],
  [40000, null],
];
export default function CatalogBrowser({ tab, onChoose }) {
  const { cars, options, currency } = useMarket();
  const [term, set] = useState("");
  const brands = makes(cars, options.vehicles).filter((b) =>
    b.toLowerCase().includes(term.trim().toLowerCase()),
  );
  const money = (n) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency,
      maximumFractionDigits: 0,
    }).format(n);
  function choice(key, values, title, icon) {
    const count = cars.filter((c) => matches(c, values, options.rates)).length;
    return (
      <button
        type="button"
        className="choice"
        key={key}
        onClick={() => onChoose({ tab, ...values })}
      >
        {icon}
        <b>{title}</b>
        <span>
          {count} {count === 1 ? "car" : "cars"}
        </span>
      </button>
    );
  }
  return (
    <div className="browser">
      <div className="ways">
        <div className="waysLinks">
          {tabs.map(([key, title, Icon]) => (
            <Link
              aria-current={tab === key ? "page" : undefined}
              key={key}
              to={"/cars?" + searchParams({ tab: key })}
            >
              <Icon size={19} />
              {title}
            </Link>
          ))}
        </div>
        {tab === "brand" && (
          <label className="brandSearch">
            <Search size={18} />
            <input
              aria-label="Search brands"
              type="search"
              placeholder="Search brands"
              value={term}
              onChange={(e) => set(e.target.value)}
            />
          </label>
        )}
      </div>
      {tab === "brand" && (
        <>
          <div className="brandChoices">
            {brands.map((b) =>
              choice(
                b,
                { brand_name: b },
                b,
                logo(b, options.vehicles) ? (
                  <img src={logo(b, options.vehicles)} alt="" />
                ) : (
                  <CarFront size={42} />
                ),
              ),
            )}
          </div>
          {!brands.length && <p>No brands found. Try a different name.</p>}
        </>
      )}
      {tab === "body" && (
        <div className="bodyChoices">
          {Object.entries(bodies).map(([k, name]) =>
            choice(k, { base_type: k }, name, <BodyArt type={k} />),
          )}
        </div>
      )}
      {tab === "price" && (
        <>
          <div className="priceChoices">
            {budgets.map(([min, max], i) =>
              choice(
                min,
                { min, max, currency },
                !min
                  ? "Under " + money(max + 1)
                  : !max
                    ? money(min) + "+"
                    : money(min) + " – " + money(max),
                <div className="bars">
                  {budgets.map((_, j) => (
                    <i
                      key={j}
                      className={j <= i ? "filled" : ""}
                      style={{ height: 6 + j * 4 }}
                    />
                  ))}
                </div>,
              ),
            )}
          </div>
          <form
            className="budget"
            onSubmit={(e) => {
              e.preventDefault();
              onChoose({
                tab,
                currency,
                ...Object.fromEntries(new FormData(e.target)),
              });
            }}
          >
            <b>Custom budget ({currency})</b>
            <input
              name="min"
              aria-label="Minimum price"
              placeholder="From"
              min="0"
              type="number"
              onInput={(e) =>
                (e.target.form.elements.max.min = e.target.value || 0)
              }
            />
            <input
              name="max"
              aria-label="Maximum price"
              placeholder="To"
              type="number"
              min="0"
            />
            <button>
              Search <ArrowRight size={17} />
            </button>
          </form>
        </>
      )}
    </div>
  );
}
