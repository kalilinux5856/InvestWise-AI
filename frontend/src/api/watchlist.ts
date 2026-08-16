import { apiFetch } from "./client";

export interface WatchlistItem {
  id: string;
  symbol: string;
  company_name: string;
  target_price: number | null;
  alert_enabled: boolean;
}

export async function getWatchlist(): Promise<WatchlistItem[]> {
  const response = await apiFetch("/watchlist");
  if (!response.ok) throw new Error(`Watchlist request failed: ${response.status}`);
  return response.json();
}

export async function addWatchlistItem(data: Omit<WatchlistItem, "id">): Promise<WatchlistItem> {
  const response = await apiFetch("/watchlist", {
    method: "POST",
    body: JSON.stringify(data),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(error?.detail || `Unable to add watchlist item: ${response.status}`);
  }
  return response.json();
}

export async function removeWatchlistItem(id: string): Promise<void> {
  const response = await apiFetch(`/watchlist/${id}`, { method: "DELETE" });
  if (!response.ok) throw new Error(`Unable to remove watchlist item: ${response.status}`);
}
