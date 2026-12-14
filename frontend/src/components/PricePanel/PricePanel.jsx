import React, { useEffect, useRef, useState } from "react";
import { api } from "../../market";
import "./PricePanel.css";

const eur = new Intl.NumberFormat("en", {
  style: "currency",
  currency: "EUR",
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
});
export default function PricePanel({ car, price, setPrice, busy, editing }) {
  const [estimate, show] = useState(undefined);
  const panel = useRef(null);
  useEffect(() => {
    let active = true;
    panel.current.scrollIntoView({ block: "center" });
    api("cars/predict-price", "POST", car)
      .then((data) => {
        if (active) show(data.predicted_price_eur ?? null);
      })
      .catch(() => {
        if (active) show(null);
      });
    return () => {
      active = false;
    };
  }, [car]);
  const diff =
    estimate && price > 0 ? Math.round((price / estimate - 1) * 100) : null;
  return (
    <section ref={panel} className="asking-price">
      <h3>Set your price</h3>
      <div aria-live="polite">
        Market estimate
        <strong>
          {estimate === undefined
            ? "Calculating…"
            : estimate
              ? eur.format(estimate)
              : "Unavailable"}
        </strong>
        {!estimate && estimate !== undefined && (
          <small>You can still set your own price.</small>
        )}
      </div>
      <label>
        Asking price (EUR)
        <input
          name="listing_price_eur"
          type="number"
          inputMode="decimal"
          min="0.01"
          max="999999999"
          step="0.01"
          required
          value={price}
          onChange={(e) => setPrice(e.target.value)}
        />
      </label>
      {diff !== null && (
        <p>
          {diff === 0
            ? "Matches the estimate"
            : Math.abs(diff) +
              "% " +
              (diff > 0 ? "above" : "below") +
              " the estimate"}
        </p>
      )}
      <button disabled={busy || estimate === undefined}>
        {busy ? "Saving…" : editing ? "Save changes" : "Publish listing"}
      </button>
    </section>
  );
}
