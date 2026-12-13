import React, { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./CarsCatalogPage.css";
import Card from "../../components/CarCard/CarCard";
import CatalogBrowser from "../../components/CatalogBrowser/CatalogBrowser";
import ListingFilters from "../../components/ListingFilters/ListingFilters";
import { filters, matches, searchParams } from "./catalog";
import Auth from "../AuthPage/AuthPage";
export default function Catalog({ mode }) {
  const { user, cars, saved, options, refresh } = useMarket(),
    [params, setParams] = useSearchParams(),
    q = filters(params);
  const tab = ["brand", "price", "body"].includes(q.tab) ? q.tab : "brand";
  const filtering = Boolean(
    q.results ||
    q.brand_name ||
    q.city ||
    q.base_type ||
    q.min ||
    q.max ||
    q.year ||
    q.model_name.length,
  );
  function update(values, replace = true) {
    setParams(searchParams({ ...values, results: "1" }), { replace });
  }
  const [limit, show] = useState(24);

  const [mine, set] = useState([]),
    [sort, order] = useState("");
  useEffect(() => show(24), [params, sort]);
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
        : cars.filter((c) => matches(c, q, options.rates));
  if (sort)
    rows.sort(
      (a, b) => (a.listing_price_eur - b.listing_price_eur) * Number(sort),
    );
  return (
    <main className={mode ? "" : "catalog"}>
      {(mode || !filtering) && (
        <h2>
          {mode === "mine"
            ? user.name + "’s listings"
            : mode
              ? "Favorites"
              : "Browse cars"}
        </h2>
      )}
      {!mode &&
        (filtering ? (
          <ListingFilters tab={tab} q={q} update={update} count={rows.length} />
        ) : (
          <CatalogBrowser
            tab={tab}
            onChoose={(v) => {
              update(v, false);
              window.scrollTo(0, 0);
            }}
          />
        ))}
      <div className="heading" id="results">
        <b aria-live="polite">
          {rows.length} {rows.length === 1 ? "car" : "cars"}
        </b>
        <select aria-label="Sort" onChange={(e) => order(e.target.value)}>
          <option value="">Newest</option>
          <option value="1">Price ascending</option>
          <option value="-1">Price descending</option>
        </select>
      </div>
      {!rows.length && (
        <p>
          {filtering
            ? "No cars match your filters. Try changing the selection."
            : "No listings here yet."}
        </p>
      )}
      <div className="grid">
        {rows.slice(0, limit).map((c) => (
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
      {rows.length > limit && (
        <button className="loadCars" onClick={() => show(limit + 24)}>
          Show more cars
        </button>
      )}
    </main>
  );
}
