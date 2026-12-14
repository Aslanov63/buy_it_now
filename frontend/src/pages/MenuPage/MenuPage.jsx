import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useMarket } from "../../market";
import "./MenuPage.css";
import { ArrowUpRight, ArrowRight, ArrowLeft } from "lucide-react";
import { bodies, logo } from "../CarsCatalogPage/catalog";
import BodyArt from "../../components/BodyArt/BodyArt";
import Filter from "../../components/FilterPanel/FilterPanel";
import Card from "../../components/CarCard/CarCard";
export default function Menu() {
  const { cars, options } = useMarket(),
    [slide, set] = useState(0);
  const slides = [
    ["/hero.png", "BMW M2"],
    ...cars
      .filter((c) => c.thumbnail)
      .slice(0, 2)
      .map((c) => [c.images[0], c.brand_name + " " + c.model_name]),
  ];
  const [pic, name] = slides[slide] || slides[0];
  return (
    <main>
      <section className="hero">
        <div className="copy">
          <small>
            <i /> LATVIA’S CAR MARKETPLACE
          </small>
          <h1>
            Find your
            <br />
            <span>next</span> car.
          </h1>
          <Link className="btn" to="/cars">
            Browse cars <ArrowUpRight size={20} />
          </Link>
        </div>
        <div className="art">
          <img src={pic} alt={name} />
        </div>
        <div className="slider">
          <b>{name}</b>
          <button
            aria-label="Previous car"
            onClick={() => set((slide + slides.length - 1) % slides.length)}
          >
            <ArrowLeft />
          </button>
          <button
            aria-label="Next car"
            onClick={() => set((slide + 1) % slides.length)}
          >
            <ArrowRight />
          </button>
        </div>
      </section>
      <Filter home />
      <div className="heading">
        <h2>Browse by brand</h2>
        <Link to="/cars?tab=brand">
          View all <ArrowRight size={18} />
        </Link>
      </div>
      <div className="home-choices">
        {[
          "Toyota",
          "Ford",
          "BMW",
          "Volkswagen",
          "Honda",
          "Nissan",
          "Mercedes-Benz",
          "Audi",
          "Hyundai",
          "Kia",
          "Volvo",
          "Skoda",
        ].map((brand) => (
          <Link
            key={brand}
            to={"/cars?tab=brand&brand_name=" + encodeURIComponent(brand)}
          >
            <img alt="" src={logo(brand, options.vehicles)} />
            {brand}
          </Link>
        ))}
      </div>
      <div className="heading">
        <h2>Browse by body type</h2>
        <Link to="/cars?tab=body">
          View all <ArrowRight size={18} />
        </Link>
      </div>
      <div className="home-choices">
        {Object.entries(bodies)
          .slice(0, 6)
          .map(([type, label]) => (
            <Link key={type} to={"/cars?tab=body&base_type=" + type}>
              <BodyArt type={type} />
              {label}
            </Link>
          ))}
      </div>
      <section className="home-latest">
        <div className="heading">
          <h2>Latest listings</h2>
          <Link to="/cars">
            View all <ArrowRight size={18} />
          </Link>
        </div>
        <div className="grid">
          {cars.slice(0, 6).map((c) => (
            <Card key={c.listing_id} car={c} />
          ))}
        </div>
        {!cars.length && <Link to="/create">Publish the first listing</Link>}
      </section>
    </main>
  );
}
