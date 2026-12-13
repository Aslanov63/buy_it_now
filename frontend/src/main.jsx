import React, { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Routes,
  Route,
  useNavigate,
  useLocation,
} from "react-router-dom";
import { Market, api } from "./market";
import Header from "./components/Header/Header";
import Menu from "./pages/MenuPage/MenuPage";
import Cars from "./pages/CarsCatalogPage/CarsCatalogPage";
import Detail from "./pages/CarDetailPage/CarDetailPage";
import Create from "./pages/CreateListingPage/CreateListingPage";
import Auth from "./pages/AuthPage/AuthPage";
import "./style.css";

function App() {
  const [user, setUser] = useState(null),
    [cars, setCars] = useState([]),
    [options, setOptions] = useState(),
    [saved, setSaved] = useState([]),
    [currency, setCurrency] = useState("EUR"),
    [error, setError] = useState("");
  const go = useNavigate(),
    loc = useLocation();
  const refresh = async () => setCars(await api("cars"));
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [loc.pathname]);
  useEffect(() => {
    async function init() {
      if (localStorage.token)
        try {
          setUser(await api("me"));
          setSaved(await api("favorites"));
        } catch {
          delete localStorage.token;
          setUser(null);
        }
      await refresh();
      setOptions(await api("cars/options"));
    }
    init().catch((e) => setError(e.message));
  }, []);
  async function favorite(id) {
    if (!user) return go("/auth");
    try {
      setSaved(await api("favorites/" + id, "POST"));
    } catch (e) {
      alert(e.message);
    }
  }
  const price = (n) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency,
      maximumFractionDigits: 0,
    }).format(n * options.rates[currency]);
  if (!options) return <main>{error || "Loading cars…"}</main>;
  return (
    <Market.Provider
      value={{
        user,
        setUser,
        refresh,
        cars,
        saved,
        setSaved,
        favorite,
        options,
        currency,
        setCurrency,
        price,
      }}
    >
      <Header />
      <Routes>
        <Route path="/" element={<Menu />} />
        <Route path="/cars" element={<Cars />} />
        <Route
          path="/favorites"
          element={<Cars key="saved" mode="favorites" />}
        />
        <Route path="/mine" element={<Cars key="mine" mode="mine" />} />
        <Route path="/cars/:id" element={<Detail />} />
        <Route path="/create" element={<Create />} />
        <Route path="/edit/:id" element={<Create />} />
        <Route path="/auth" element={<Auth />} />
        <Route path="*" element={<main>Page not found</main>} />
      </Routes>
      <footer>
        Buy It Now • Latvia{" "}
        {options.demo && " / Demo listings, valuations and exchange rates"}
      </footer>
    </Market.Provider>
  );
}
createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <App />
  </BrowserRouter>,
);
