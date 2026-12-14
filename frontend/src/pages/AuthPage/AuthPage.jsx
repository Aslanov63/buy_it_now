import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./AuthPage.css";
export default function Auth() {
  const [signUp, set] = useState(false),
    [error, fail] = useState(""),
    { setUser, setSaved, user } = useMarket(),
    go = useNavigate();
  async function submit(e) {
    e.preventDefault();
    try {
      const u = await api(
        signUp ? "signup" : "signin",
        "POST",
        Object.fromEntries(new FormData(e.target)),
      );
      localStorage.token = u.token;
      setSaved(await api("favorites"));
      setUser(u);
      if (location.pathname === "/auth") go("/mine");
    } catch (e) {
      fail(e.message);
    }
  }
  if (user)
    return (
      <main>
        <Link to="/mine">My listings</Link>
      </main>
    );
  return (
    <main>
      <form className="auth panel" onSubmit={submit}>
        <h2>{signUp ? "Create account" : "Sign in"}</h2>
        {signUp && (
          <label>
            Name
            <input name="name" required maxLength={60} />
          </label>
        )}
        <label>
          Email
          <input name="email" type="email" required />
        </label>
        <label>
          Password
          <input
            name="password"
            type="password"
            minLength={8}
            maxLength={128}
            pattern={signUp ? ".*[0-9].*" : undefined}
            required
          />
          {signUp && (
            <small>Use at least 8 characters, including a digit.</small>
          )}
        </label>
        {error && <span role="alert">{error}</span>}
        <button>{signUp ? "Sign up" : "Sign in"}</button>
        <button
          type="button"
          className="plain"
          onClick={() => {
            set(!signUp);
            fail("");
          }}
        >
          {signUp ? "Already registered? Sign in" : "New here? Sign up"}
        </button>
      </form>
    </main>
  );
}
