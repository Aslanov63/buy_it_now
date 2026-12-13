import CarPhoto from "../../components/CarPhoto/CarPhoto";
import React, { useState, useEffect } from "react";
import { Link, useParams, useLocation } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./CarDetailPage.css";
import { Heart, Phone } from "lucide-react";
export default function Detail() {
  const { state } = useLocation();
  const { id } = useParams(),
    { price, favorite, saved } = useMarket(),
    [c, set] = useState(),
    [estimating, setEstimating] = useState(false),
    [index, pick] = useState(0),
    [phone, show] = useState(""),
    [error, fail] = useState("");
  useEffect(() => {
    let active = true;
    set(null);
    show("");
    pick(0);
    fail("");
    api("cars/" + id)
      .then(async (car) => {
        if (!active) return;
        set(car);
        setEstimating(!car.predicted_price_eur);
        if (car.predicted_price_eur) return;
        try {
          const estimate = await api("cars/" + id + "/valuation", "POST");
          if (active) set({ ...car, ...estimate });
        } catch {
          // Keep the listing usable when the prediction service is offline.
        } finally {
          if (active) setEstimating(false);
        }
      })
      .catch((e) => { if (active) fail(e.message); });
    return () => { active = false; };
  }, [id]);
  if (!c) return <main>{error || "Loading…"}</main>;
  const p = c.predicted_price_eur,
    diff = Math.round(100 * (c.listing_price_eur / p - 1));
  return (
    <main>
      <Link to={"/cars" + (state?.catalog || "")}>← Browse cars</Link>
      <h2>
        {c.brand_name} {c.model_name}
      </h2>
      <div className="detail">
        <div>
          <CarPhoto large car={c} src={c.images[index]} />
          <div className="thumbs">
            {c.images.map((src, i) => (
              <button key={src} onClick={() => pick(i)}>
                <img
                  src={src}
                  onError={(e) => (e.currentTarget.parentElement.hidden = true)}
                  alt={"Photo " + (i + 1)}
                />
              </button>
            ))}
          </div>
        </div>
        <aside className="panel">
          <h2>
            {c.listing_status === "sold" ? "Sold" : price(c.listing_price_eur)}
          </h2>
          <div className="valuation">
            {p ? (
              <>
                <b>Market estimate · {price(p)}</b>
                <p>
                  {Math.abs(diff) <= 10
                    ? "Fair price"
                    : Math.abs(diff) +
                      "% " +
                      (diff > 0 ? "above" : "below") +
                      " market"}
                </p>
              </>
            ) : (
              estimating ? "Calculating market estimate…" : "Market valuation unavailable"
            )}
          </div>
          <p>
            {c.seller} · {c.city} · {c.views_count} views
          </p>
          <button
            onClick={async () => {
              try {
                show((await api("cars/" + id + "/phone")) || "Unavailable");
              } catch (e) {
                alert(e.message);
              }
            }}
          >
            <Phone size={18} />
            {phone || "Show phone"}
          </button>
          <button className="plain" onClick={() => favorite(+id)}>
            <Heart size={18} />
            {saved.includes(+id) ? "Remove favorite" : "Save to favorites"}
          </button>
        </aside>
      </div>
      <h3>Specifications</h3>
      <div className="facts">
        {[
          "production_year",
          "mileage",
          "engine_volume",
          "transmission",
          "fuel_type",
          "drivetrain",
          "base_type",
          "base_color",
          "number_of_gears",
          "status",
        ].map((k) => (
          <div key={k}>
            {k.replaceAll("_", " ")}
            <b>
              {String(c[k] ?? "—").replaceAll("_", " ")}
              {k === "mileage" ? " km" : k === "engine_volume" ? " L" : ""}
            </b>
          </div>
        ))}
      </div>
      <h3>Equipment</h3>
      {c.equipment.join(" • ").replaceAll("_", " ") || "None listed"}
      <h3>Description</h3>
      <p style={{ whiteSpace: "pre-wrap" }}>{c.description}</p>
    </main>
  );
}
