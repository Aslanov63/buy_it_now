import React, { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./CarsCatalogPage.css";
import Card from "../../components/CarCard/CarCard";
import Filter from "../../components/FilterPanel/FilterPanel";
import Auth from "../AuthPage/AuthPage";
export default function Catalog({ mode }) {
  const { user, cars, saved, options, refresh } = useMarket(),
    [params] = useSearchParams(),
    q = Object.fromEntries(params);
  const [mine, set] = useState([]),
    [sort, order] = useState("");
  async function reload() {
    set(await api("mine"));
  }
  useEffect(() => {
    if (mode === "mine" && user) reload().catch((e) => alert(e.message));
  }, [user]);
  if (mode && !user) return <Auth />;
  async function change(id, sold) {
    if (
      !confirm(
        sold ? "Mark this listing as sold?" : "Delete listing and its photos?",
      )
    )
      return;
    try {
      await api(
        "listings/" + id + (sold ? "/sold" : ""),
        sold ? "POST" : "DELETE",
      );
      await refresh();
      await reload();
    } catch (e) {
      alert(e.message);
    }
  }
  const rows =
    mode === "mine"
      ? [...mine]
      : mode
        ? cars.filter((c) => saved.includes(c.listing_id))
        : cars.filter(
            (c) =>
              ["brand_name", "model_name", "city"].every(
                (k) => !q[k] || q[k] === c[k],
              ) &&
              (!q.year || c.production_year >= +q.year) &&
              (!q.max ||
                c.listing_price_eur * (options.rates[q.currency] || 1) <=
                  +q.max),
          );
  if (sort)
    rows.sort(
      (a, b) => (a.listing_price_eur - b.listing_price_eur) * Number(sort),
    );
  return (
    <main>
      <h2>
        {mode === "mine"
          ? user.name + "’s listings"
          : mode
            ? "Favorites"
            : "Browse cars"}
      </h2>
      {!mode && <Filter key={params.toString()} />}
      <div className="heading">
        <b>{rows.length} cars</b>
        {!mode && <Link to="/cars">Clear filters</Link>}
        <select aria-label="Sort" onChange={(e) => order(e.target.value)}>
          <option value="">Newest</option>
          <option value="1">Price ascending</option>
          <option value="-1">Price descending</option>
        </select>
      </div>
      {!rows.length && <p>No listings here yet.</p>}
      <div className="grid">
        {rows.map((c) => (
          <div key={c.listing_id}>
            <Card car={c} />
            {mode === "mine" && (
              <div className="actions">
                <Link to={"/edit/" + c.listing_id}>Edit</Link>
                {c.listing_status === "active" ? (
                  <button onClick={() => change(c.listing_id, true)}>
                    Mark sold
                  </button>
                ) : (
                  <strong>Sold</strong>
                )}
                <button onClick={() => change(c.listing_id, false)}>
                  Delete
                </button>
              </div>
            )}
          </div>
        ))}
      </div>
    </main>
  );
}
