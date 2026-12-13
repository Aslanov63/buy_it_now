import CarPhoto from "../CarPhoto/CarPhoto";
import React from "react";
import { useLocation, Link } from "react-router-dom";
import { useMarket } from "../../market";
import "./CarCard.css";
import { Heart, MapPin, Fuel, Gauge, CalendarDays } from "lucide-react";
export default function Card({ car: c }) {
  const { price, saved, favorite } = useMarket(),
    id = c.listing_id;
  const location = useLocation();
  return (
    <article>
      <button
        className="heart"
        aria-label="Toggle favorite"
        aria-pressed={saved.includes(id)}
        onClick={() => favorite(id)}
      >
        <Heart size={19} />
      </button>
      <Link
        state={{
          catalog: location.pathname === "/cars" ? location.search : "",
        }}
        to={"/cars/" + id}
      >
        <div className="photo">
          <CarPhoto car={c} src={c.thumbnail} />
        </div>
        <section>
          <strong>
            {c.brand_name} {c.model_name}
          </strong>
          <div className="meta">
            <CalendarDays />
            {c.production_year}
            <Gauge />
            {c.mileage.toLocaleString()} km
            <Fuel />
            {c.fuel_type}
          </div>
          <div className="bottom">
            <b>{price(c.listing_price_eur)}</b>
            <small>
              <MapPin size={15} />
              {c.city}
            </small>
          </div>
        </section>
      </Link>
    </article>
  );
}
