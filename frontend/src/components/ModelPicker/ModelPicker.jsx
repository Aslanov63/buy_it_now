import React, { useEffect, useRef, useState } from "react";
import { ChevronDown, Search } from "lucide-react";
import "./ModelPicker.css";
export default function ModelPicker({ models, selected, change, counts }) {
  const ref = useRef(null),
    trigger = useRef(null);
  const [open, toggle] = useState(false),
    [search, set] = useState("");
  const visible = models.filter((m) =>
    m.toLowerCase().includes(search.trim().toLowerCase()),
  );
  function close() {
    toggle(false);
    set("");
  }
  function finish() {
    close();
    trigger.current.focus();
  }
  useEffect(() => {
    if (!open) return;
    function outside(e) {
      if (!ref.current.contains(e.target)) close();
    }
    document.addEventListener("pointerdown", outside);
    return () => document.removeEventListener("pointerdown", outside);
  }, [open]);
  function update(list, on) {
    change(
      on
        ? [...new Set([...selected, ...list])]
        : selected.filter((m) => !list.includes(m)),
    );
  }
  return (
    <div
      className="picker"
      ref={ref}
      onKeyDown={(e) => {
        if (e.key === "Escape") finish();
      }}
      onBlur={(e) => {
        if (e.relatedTarget && !ref.current.contains(e.relatedTarget)) close();
      }}
    >
      <span>Model</span>
      <button
        ref={trigger}
        className="modelTrigger"
        type="button"
        aria-expanded={open}
        onClick={() => (open ? close() : toggle(true))}
      >
        {selected.length ? selected.length + " selected" : "All models"}
        <ChevronDown size={16} />
      </button>
      {open && (
        <div className="modelMenu">
          <label>
            <Search size={16} />
            <input
              autoFocus
              aria-label="Search models"
              placeholder="Search models"
              value={search}
              onChange={(e) => set(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  finish();
                }
              }}
            />
          </label>
          <div className="checkList">
            {visible.length ? (
              <label>
                <input
                  type="checkbox"
                  checked={visible.every((m) => selected.includes(m))}
                  onChange={(e) => update(visible, e.target.checked)}
                />
                Select all{search ? " matches" : ""}
              </label>
            ) : (
              <p>No matching models</p>
            )}
            {visible.map((m) => (
              <label key={m}>
                <input
                  type="checkbox"
                  checked={selected.includes(m)}
                  onChange={(e) => update([m], e.target.checked)}
                />
                <span>{m}</span>
                <small>{counts.get(m) || 0}</small>
              </label>
            ))}
          </div>
          <div className="modelFoot">
            <button type="button" className="plain" onClick={() => change([])}>
              Clear
            </button>
            <button type="button" onClick={finish}>
              Apply
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
