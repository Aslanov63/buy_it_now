import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, useMarket } from "../../market";
import "./Header.css";
import { Heart, Plus, UserRound } from "lucide-react";
import { NavLink } from "react-router-dom";
export default function Header() {
  const { user, setUser, setSaved, currency, setCurrency, options } =
      useMarket(),
    go = useNavigate();
  async function logout() {
    try {
      await api("signout", "POST");
    } catch (e) {
      alert(e.message);
    }
    delete localStorage.token;
    setUser(null);
    setSaved([]);
    go("/");
  }
  return (
    <header>
      <nav>
        <Link className="brand" to="/">
          <i />
          BuyItNow
        </Link>
        <NavLink to="/">Home</NavLink>
        <NavLink to="/cars">Browse cars</NavLink>
        {user && <NavLink to="/mine">My listings</NavLink>}
        <select
          aria-label="Currency"
          value={currency}
          onChange={(e) => setCurrency(e.target.value)}
        >
          {Object.keys(options.rates).map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <Link aria-label="Favorites" to="/favorites">
          <Heart size={21} />
        </Link>
        {user ? (
          <button className="plain" title={user.name} onClick={logout}>
            Sign out
          </button>
        ) : (
          <Link to="/auth">
            <UserRound size={19} /> Sign in
          </Link>
        )}
        <Link className="btn" to="/create">
          <Plus size={19} />
          Sell a car
        </Link>
      </nav>
    </header>
  );
}
