import React from "react";
import { Check } from "lucide-react";
import { zones, models } from "./zones";
import "./VehicleDiagram.css";

export default function VehicleDiagram({
  type,
  active,
  filled,
  jump,
  drive,
  pulse,
}) {
  const [index, x, y, u, v, h, k] = models[type] || models.sedan;
  const done = Object.keys(zones).filter((z) =>
    zones[z][1].split(" ").some((key) => filled.includes(key)),
  );
  const wheels = active === "wheels" || active === "drive";
  const front = active !== "drive" || drive !== "rwd";
  const rear = active !== "drive" || drive !== "fwd";
  const points = {
    engine: [h, k],
    gearbox: [x + 52, y - 50],
    lights: [h + 31, k + 27],
    rear: [u + 22, v - 64],
    dash: [h + 62, k - 35],
    body: [u - 62, v - 42],
    wheels: [x, y],
    drive: [u, v],
  };
  function position([cx, cy]) {
    return { left: (cx / 512) * 100 + "%", top: (cy / 341.333) * 100 + "%" };
  }
  return (
    <aside className="vehicle-map" aria-label="Vehicle diagram">
      <div className="map-title">
        <strong>{type?.replaceAll("_", " ") || "Body preview"}</strong>
        <span aria-live="polite">
          {type ? zones[active]?.[0] || "Select a part" : "Choose a body type"}
        </span>
      </div>
      <div
        className={"vehicle-art" + (!type ? " sample" : "")}
        style={{
          backgroundPosition:
            (index % 3) * 50 + "% " + Math.floor(index / 3) * 50 + "%",
        }}
      >
        {type && (
          <>
            {Object.entries(points).map(([z, point]) => (
              <button
                type="button"
                className="part-target"
                key={z}
                style={position(point)}
                aria-label={"Go to " + zones[z][0]}
                tabIndex={-1}
                onClick={() => jump(z)}
              />
            ))}
            <div key={pulse} className="part-flash" aria-hidden="true">
              {["engine", "gearbox"].includes(active) && (
                <i
                  className={"part-photo " + active}
                  style={position(points[active])}
                />
              )}
              {wheels && front && (
                <i className="wheel-glow" style={position([x, y])} />
              )}
              {wheels && rear && (
                <i className="wheel-glow back" style={position([u, v])} />
              )}
              {["lights", "rear", "dash", "body"].includes(active) && (
                <i className="part-glow" style={position(points[active])} />
              )}
            </div>
          </>
        )}
      </div>
      <div className="map-links">
        {Object.entries(zones).map(([z, [label]], i) => (
          <button
            type="button"
            key={z}
            data-active={active === z && z !== "cabin"}
            className={z !== "cabin" && done.includes(z) ? "marked" : ""}
            onClick={() => jump(z)}
          >
            {z !== "cabin" && done.includes(z) ? (
              <Check size={15} aria-label="Entered" />
            ) : (
              <span>0{i + 1}</span>
            )}
            {label}
          </button>
        ))}
      </div>
    </aside>
  );
}
