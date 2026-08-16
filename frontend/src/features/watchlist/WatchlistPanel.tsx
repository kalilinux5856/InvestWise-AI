import { useEffect, useState } from "react";
import { addWatchlistItem, getWatchlist, removeWatchlistItem, type WatchlistItem } from "../../api/watchlist";

export function WatchlistPanel() {
  const [items, setItems] = useState<WatchlistItem[]>([]);
  const [symbol, setSymbol] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = async () => {
    try { setLoading(true); setError(""); setItems(await getWatchlist()); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to load watchlist."); }
    finally { setLoading(false); }
  };

  useEffect(() => { void Promise.resolve().then(load); }, []);

  async function add(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      setError("");
      const item = await addWatchlistItem({ symbol: symbol.trim().toUpperCase(), company_name: companyName.trim(), target_price: null, alert_enabled: true });
      setItems((current) => [...current, item]);
      setSymbol(""); setCompanyName("");
    } catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to add item."); }
  }

  async function remove(id: string) {
    try { await removeWatchlistItem(id); setItems((current) => current.filter((item) => item.id !== id)); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to remove item."); }
  }

  return <section className="dashboard-panel watchlist-panel">
    <div className="panel-header"><div><p className="section-label">MARKET TRACKING</p><h2>Watchlist</h2></div></div>
    <form className="inline-form" onSubmit={add}>
      <input value={symbol} onChange={(event) => setSymbol(event.target.value)} placeholder="Symbol (AAPL)" required />
      <input value={companyName} onChange={(event) => setCompanyName(event.target.value)} placeholder="Company name" required />
      <button className="primary-button">Add</button>
    </form>
    {error && <p className="form-error">{error}</p>}
    {loading ? <p>Loading watchlist…</p> : items.length === 0 ? <p className="empty-state">No stocks on your watchlist yet.</p> : <div className="simple-list">{items.map((item) => <div key={item.id} className="simple-list-row"><div><strong>{item.symbol}</strong><span>{item.company_name}</span></div><button className="text-button" onClick={() => void remove(item.id)}>Remove</button></div>)}</div>}
  </section>;
}
