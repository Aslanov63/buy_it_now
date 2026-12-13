import React, { useState } from "react";
import BodyArt from "../BodyArt/BodyArt";
import { bodies } from "../../pages/CarsCatalogPage/catalog";
import "./CarPhoto.css";
export default function CarPhoto({ car, src, large = false }) {
  const [failed, setFailed] = useState(null);
  if (src && failed !== src)
    return (
      <img
        className={large ? "large" : undefined}
        loading={large ? "eager" : "lazy"}
        onError={() => setFailed(src)}
        src={src}
        alt={car.brand_name + " " + car.model_name}
      />
    );
  return (
    <div className={large ? "bodyFallback large" : "bodyFallback"}>
      <BodyArt type={car.base_type} />
      <small>{bodies[car.base_type] || "Car"}</small>
    </div>
  );
}
