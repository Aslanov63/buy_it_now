import { createContext, useContext } from "react";
export const Market = createContext();
export const useMarket = () => useContext(Market);
export async function api(path, method = "GET", body) {
  const headers = {};
  if (localStorage.token)
    headers.Authorization = "Bearer " + localStorage.token;
  if (body && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }
  const r = await fetch("/api/" + path, { method, headers, body });
  if (!r.ok) {
    const detail = (await r.json().catch(() => ({}))).detail;
    const error = Error(
      Array.isArray(detail)
        ? detail[0].msg
        : detail || "Request failed. Please try again.",
    );
    error.status = r.status;
    throw error;
  }
  return r.json();
}
