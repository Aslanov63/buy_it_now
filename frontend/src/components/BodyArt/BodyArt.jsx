import React, { useId } from "react";
import "./BodyArt.css";

// Side profiles share the wheelbase and lighting, but each has its own roof and windows.
const shapes = {
  sedan: [
    "L17 36 42 32 Q60 15 75 15 L108 15 Q117 15 143 32",
    "M49 32 Q65 17 74 18 H106 Q114 18 135 32Z",
  ],
  hatchback: [
    "L24 36 31 16 Q32 13 83 14 Q103 14 130 32",
    "M35 17 H86 Q99 17 122 32 H39Z",
  ],
  wagon: [
    "L15 34 21 15 Q22 12 96 14 Q108 14 135 32",
    "M26 17 H96 Q105 17 127 32 H29Z",
  ],
  suv: [
    "L13 34 19 11 Q30 8 97 10 Q109 10 135 30",
    "M24 14 H96 Q105 13 128 30 H25Z",
  ],
  coupe: ["L15 37 37 34 Q86 2 135 33", "M52 33 Q86 10 127 33Z"],
  convertible: [
    "L15 36 38 32 92 32 97 19 101 19 124 32",
    "M99 23 L102 32 H118Z",
  ],
  pickup: ["L10 34 64 34 66 11 H103 L129 31", "M70 14 H101 L122 31 H70Z"],
  van: [
    "L12 35 15 7 Q35 5 99 7 Q110 8 137 32",
    "M20 11 H98 Q108 11 129 32 H20Z",
  ],
  commercial_van: ["L10 35 12 5 H106 L139 32", "M86 10 H104 L131 32 H86Z"],
};
export default function BodyArt({ type }) {
  const id = useId().replaceAll(":", "");
  const [roof, glass] = shapes[type] || shapes.sedan;
  return (
    <svg className="bodyArt" viewBox="0 0 190 76" aria-hidden="true">
      <defs>
        <linearGradient id={id} x2="0" y2="1">
          <stop stopColor="#b6bcc3" />
          <stop offset=".52" stopColor="#f4f6fa" />
          <stop offset=".59" stopColor="#959da7" />
          <stop offset=".86" stopColor="#d2d7dd" />
          <stop offset="1" stopColor="#616974" />
        </linearGradient>
      </defs>
      <ellipse cx="95" cy="65" rx="88" ry="3" fill="#121419" opacity=".14" />
      <path
        d={"M9 55 V40 " + roof + " Q163 34 177 41 L182 54 176 59 H15Z"}
        fill={"url(#" + id + ")"}
        stroke="#717884"
        strokeWidth="1.2"
        strokeLinejoin="round"
      />
      <path d={glass} fill="#272e38" />
      {!["coupe", "convertible"].includes(type) && (
        <path d="M88 14 L85 32" stroke="#afbac6" strokeWidth="2" />
      )}
      <path d="M11 40h14l4 4H11" fill="#d32231" />
      <path d="M158 40l18 2 2 5h-11" fill="#fff" />
      <path d="M63 54h59M71 38h7m14 0h7" stroke="#535d69" strokeWidth="1.6" />
      {[43, 146].map((x) => (
        <g key={x}>
          <circle cx={x} cy="54" r="14" fill="#191c22" />
          <circle cx={x} cy="54" r="9" stroke="#eee" fill="#697480" />
          {[0, 45, 90, 135].map((a) => (
            <path
              key={a}
              transform={"rotate(" + a + " " + x + " 54)"}
              d={"M" + x + " 46v16"}
              stroke="#e4e6ea"
              strokeWidth="1.8"
            />
          ))}
        </g>
      ))}
    </svg>
  );
}
