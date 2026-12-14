import React, { useState, useRef, useId, useLayoutEffect } from "react";
import { Search } from "lucide-react";
import "./SearchField.css";

const fold = (text) => text.trim().toLowerCase();
export default function SearchField({
  name,
  label,
  items,
  initial = "",
  onPick,
  disabled = false,
}) {
  const id = useId(),
    input = useRef(null);
  const [text, setText] = useState(initial),
    [open, show] = useState(false),
    [index, highlight] = useState(0);
  const matches = items.filter((item) => fold(item).includes(fold(text)));
  const exact = items.find((item) => fold(item) === fold(text));
  useLayoutEffect(() => {
    input.current.setCustomValidity(
      !text || items.includes(text)
        ? ""
        : "Choose a " + label.toLowerCase() + " from the list.",
    );
  }, [items, text, label]);
  useLayoutEffect(() => {
    if (open)
      document
        .getElementById(id + "-" + index)
        ?.scrollIntoView({ block: "nearest" });
  }, [open, index]);
  function change(value) {
    setText(value);
    onPick?.(items.includes(value) ? value : "");
    highlight(0);
  }
  function pick(value) {
    change(value);
    show(false);
  }
  function keyDown(e) {
    if (e.key === "Escape") {
      show(false);
      return;
    }
    if (e.key === "Enter" && open) {
      e.preventDefault();
      if (matches[index]) pick(matches[index]);
    }
    if (["ArrowDown", "ArrowUp"].includes(e.key)) {
      e.preventDefault();
      show(true);
      if (matches.length)
        highlight(
          open
            ? (index + (e.key === "ArrowDown" ? 1 : -1) + matches.length) %
                matches.length
            : 0,
        );
    }
  }
  return (
    <div className="search-field">
      <label htmlFor={id}>{label}</label>
      <div className="search-entry">
        <Search size={16} aria-hidden="true" />
        <input
          id={id}
          ref={input}
          name={name}
          value={text}
          required
          disabled={disabled}
          role="combobox"
          aria-autocomplete="list"
          aria-expanded={open}
          aria-controls={id + "-list"}
          aria-activedescendant={
            open && matches[index] ? id + "-" + index : undefined
          }
          placeholder={
            disabled
              ? "Choose a brand first"
              : "Search " + label.toLowerCase() + "…"
          }
          autoComplete="off"
          onFocus={(e) => {
            e.target.select();
            show(true);
            highlight(0);
          }}
          onClick={() => show(true)}
          onBlur={() => {
            if (exact) pick(exact);
            else show(false);
          }}
          onKeyDown={keyDown}
          onChange={(e) => {
            change(e.target.value);
            show(true);
          }}
        />
      </div>
      {open && (
        <div
          id={id + "-list"}
          role="listbox"
          aria-label={label}
          className="search-results"
        >
          {matches.map((item, i) => (
            <div
              key={item}
              role="option"
              aria-selected={i === index}
              id={id + "-" + i}
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => pick(item)}
            >
              {item}
            </div>
          ))}
          {!matches.length && <div role="status">No matches</div>}
        </div>
      )}
    </div>
  );
}
