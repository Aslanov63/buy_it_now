import React, { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./CreateListingPage.css";
import VehicleDiagram from "../../components/VehicleDiagram/VehicleDiagram";
import {
  fieldKey,
  zoneFor,
  zones,
} from "../../components/VehicleDiagram/zones";
import PricePanel from "../../components/PricePanel/PricePanel";
import SearchField from "../../components/SearchField/SearchField";
import Auth from "../AuthPage/AuthPage";
const labels = {
  brand_name: "Brand",
  model_name: "Model",
  base_type: "Body type",
  production_year: "Year",
  mileage: "Mileage (km)",
  engine_volume: "Engine (L)",
  number_of_gears: "Gears",
  listing_price_eur: "Price (EUR)",
  city: "City",
  phone: "Phone",
};
export default function Create() {
  const { id } = useParams(),
    go = useNavigate(),
    { user, options, refresh } = useMarket();
  const [old, set] = useState(null),
    [files, select] = useState([]),
    [error, fail] = useState(""),
    [busy, wait] = useState(false),
    [preview, display] = useState([]);
  useEffect(() => {
    if (user && id)
      api("mine")
        .then((rows) => {
          const c = rows.find((x) => x.listing_id === +id);
          if (c) set(c);
          else fail("Listing unavailable");
        })
        .catch((e) => fail(e.message));
  }, [id, user]);
  useEffect(() => {
    const urls = files.map((f) => URL.createObjectURL(f));
    display(urls);
    return () => urls.forEach((u) => URL.revokeObjectURL(u));
  }, [files]);
  const editor = React.useRef(null);
  const [active, setActive] = useState(null);
  const [pulse, replay] = React.useReducer((n) => n + 1, 0);
  function activate(zone) {
    setActive(zone);
    replay();
  }
  const [diagram, update] = useState({ type: "", filled: [] });
  function sync() {
    const form = editor.current;
    if (!form) return;
    const filled = Array.from(form.elements)
      .filter(
        (el) =>
          el.name &&
          el.validity.valid &&
          (el.type === "checkbox" ? el.checked : el.value.trim()),
      )
      .map(fieldKey);
    update({
      type: form.elements.base_type.value,
      drive: form.elements.drivetrain.value,
      filled,
    });
  }
  useEffect(sync, [old, user]);
  function jump(zone) {
    const keys = zones[zone][1].split(" ");
    const inputs = Array.from(editor.current.elements);
    const fields = keys
      .map((key) => inputs.find((el) => fieldKey(el) === key))
      .filter(Boolean);
    const target = fields.find((el) => !el.validity.valid) || fields[0];
    target?.focus({ preventScroll: true });
    target?.scrollIntoView({ block: "center" });
  }
  const [pickedBrand, pickBrand] = useState(null);
  const [review, setReview] = useState(null);
  const [price, setPrice] = useState(null);
  if (!user) return <Auth />;
  if (id && !old) return <main>{error || "Loading…"}</main>;
  const brand = pickedBrand ?? old?.brand_name ?? "";
  const brands = Object.keys(options.vehicles);
  if (old && !brands.includes(old.brand_name)) brands.push(old.brand_name);
  const models = [
    ...(Object.hasOwn(options.vehicles, brand) ? options.vehicles[brand] : []),
  ];
  if (old && old.brand_name === brand && !models.includes(old.model_name))
    models.push(old.model_name);
  async function submit(e) {
    e.preventDefault();
    if (busy) return;
    const form = new FormData(e.target);
    const payload = {
      ...Object.fromEntries(form),
      equipment: form.getAll("equipment"),
    };
    if (!id && !files.length) return fail("Add at least one photo.");
    if (
      !/^\+?[0-9][0-9 -]{6,19}$/.test(payload.phone) ||
      !/^[0-9]{7,15}$/.test(payload.phone.replace(/[^0-9]/g, ""))
    )
      return fail("Use 7–15 digits for the phone number.");
    if (![payload.city, payload.base_color].every((v) => /\p{L}/u.test(v)))
      return fail("City and color must contain a letter.");
    if (!payload.description.trim()) return fail("Add a description.");
    fail("");
    const car = Object.fromEntries(
      Object.keys(options.fields).map((k) => [k, payload[k]]),
    );
    if (!review || JSON.stringify(car) !== JSON.stringify(review)) {
      setReview(car);
      return;
    }
    wait(true);
    const body = new FormData();
    body.append("payload", JSON.stringify(payload));
    files.forEach((f) => body.append("photos", f));
    try {
      const key = await api(
        id ? "listings/" + id : "listings",
        id ? "PUT" : "POST",
        body,
      );
      await refresh();
      go("/cars/" + key);
    } catch (e) {
      fail(e.message);
      wait(false);
    }
  }
  return (
    <main>
      <h2>{id ? "Edit listing" : "Sell a car"}</h2>
      <div className="listing-layout">
        <form
          ref={editor}
          onSubmit={submit}
          className="editor panel"
          onFocus={(e) => activate(zoneFor(fieldKey(e.target)))}
          onBlur={() => activate(null)}
          onChange={(e) => {
            if (e.target.name === "listing_price_eur") return;
            setReview(null);
            activate(zoneFor(fieldKey(e.target)));
            sync();
          }}
        >
          <h3>Vehicle details</h3>
          <div className="fields">
            {Object.entries({
              base_type: options.fields.base_type,
              ...options.fields,

              city: { maxLength: 100 },
              phone: { maxLength: 20 },
            })
              .filter(([k]) => k !== "equipment")
              .map(([k, v]) =>
                k === "brand_name" ? (
                  <SearchField
                    key={k}
                    name={k}
                    label={labels[k]}
                    items={brands}
                    initial={old?.brand_name}
                    onPick={pickBrand}
                  />
                ) : k === "model_name" ? (
                  <SearchField
                    key={k + brand}
                    name={k}
                    label={labels[k]}
                    items={models}
                    disabled={!brand}
                    initial={pickedBrand === null ? old?.model_name : ""}
                  />
                ) : (
                  <label key={k}>
                    {labels[k] || v.title}
                    {v.enum ? (
                      <select name={k} required defaultValue={old?.[k] || ""}>
                        <option value="">Choose…</option>
                        {v.enum.map((o) => (
                          <option key={o} value={o}>
                            {o.replaceAll("_", " ")}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        name={k}
                        required
                        defaultValue={old?.[k]}
                        type={
                          ["number", "integer"].includes(v.type)
                            ? "number"
                            : "text"
                        }
                        min={v.minimum}
                        max={v.maximum}
                        maxLength={v.maxLength}
                        step={v.type === "number" ? "0.01" : undefined}
                        placeholder={k === "phone" ? "+371 00000000" : ""}
                      />
                    )}
                  </label>
                ),
              )}
          </div>
          <h3>Equipment</h3>
          <div className="checks">
            {options.features.map((k) => (
              <label key={k}>
                <input
                  type="checkbox"
                  name="equipment"
                  value={k}
                  defaultChecked={old?.equipment.includes(k)}
                />
                {k.replaceAll("_", " ")}
              </label>
            ))}
          </div>
          <h3>Description</h3>
          <textarea
            required
            name="description"
            rows={5}
            maxLength={2000}
            defaultValue={old?.description}
          />
          <h3>Photos</h3>
          <p>
            1–15 images, up to 10 MB each. Select a preview to make it the
            cover.
            {id && " New photos replace all previous photos."}
          </p>
          <input
            aria-label="Photos"
            type="file"
            accept="image/jpeg,image/png,image/webp"
            multiple
            onChange={(e) => {
              const a = [...files, ...e.target.files];
              e.target.value = "";
              if (a.length > 15 || a.some((f) => f.size > 10485760))
                return fail("Too many photos or file too large");
              fail("");
              select(a);
            }}
          />
          <div className="previews">
            {(preview.length ? preview : old?.images || []).map((src, i) => (
              <div key={src}>
                <button
                  type="button"
                  disabled={!files.length}
                  onClick={() =>
                    select([files[i], ...files.filter((_, j) => j !== i)])
                  }
                >
                  <img src={src} alt={i ? "Photo" : "Cover"} />
                </button>
                {files.length > 0 && (
                  <button
                    type="button"
                    className="plain"
                    onClick={() => select(files.filter((_, j) => j !== i))}
                  >
                    Remove
                  </button>
                )}
              </div>
            ))}
          </div>
          {error && <p role="alert">{error}</p>}
          <button
            disabled={busy}
            type={review ? "button" : "submit"}
            aria-expanded={!!review}
            onClick={review ? () => setReview(null) : undefined}
          >
            {review ? "Back to details" : id ? "Review price" : "List it"}
          </button>
          {review && (
            <PricePanel
              car={review}
              price={price ?? old?.listing_price_eur ?? ""}
              setPrice={setPrice}
              editing={!!id}
              busy={busy}
            />
          )}
        </form>
        <VehicleDiagram
          pulse={pulse}
          {...diagram}
          active={active}
          jump={jump}
        />
      </div>
    </main>
  );
}
