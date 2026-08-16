import { useEffect, useState } from "react";
import { getInvestments, type Investment } from "../../api/investment";
import { createTransaction, getTransactions, type Transaction } from "../../api/transaction";

const money = (value: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(value);

export function TransactionsPanel() {
  const [investments, setInvestments] = useState<Investment[]>([]);
  const [selected, setSelected] = useState("");
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ transaction_type: "BUY" as "BUY" | "SELL", quantity: "", price_per_share: "", brokerage_fee: "0", notes: "" });

  useEffect(() => { void Promise.resolve().then(async () => { try { const rows = await getInvestments(); setInvestments(rows); if (rows[0]) setSelected(rows[0].id); } catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to load investments."); } }); }, []);
  useEffect(() => { if (!selected) return; void Promise.resolve().then(async () => { try { setError(""); setTransactions(await getTransactions(selected)); } catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to load transactions."); } }); }, [selected]);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selected) return;
    try {
      const created = await createTransaction(selected, { transaction_type: form.transaction_type, quantity: Number(form.quantity), price_per_share: Number(form.price_per_share), brokerage_fee: Number(form.brokerage_fee), notes: form.notes || null });
      setTransactions((current) => [created, ...current]);
      setForm({ transaction_type: "BUY", quantity: "", price_per_share: "", brokerage_fee: "0", notes: "" });
    } catch (caught) { setError(caught instanceof Error ? caught.message : "Unable to save transaction."); }
  }

  return <section className="dashboard-panel activity-panel"><div className="panel-header"><div><p className="section-label">ACTIVITY</p><h2>Transactions</h2></div></div>
    {investments.length ? <><label className="picker-label">Holding<select value={selected} onChange={(event) => setSelected(event.target.value)}>{investments.map((row) => <option key={row.id} value={row.id}>{row.symbol} — {row.company_name}</option>)}</select></label>
    <form className="inline-form" onSubmit={submit}><select value={form.transaction_type} onChange={(event) => setForm((current) => ({ ...current, transaction_type: event.target.value as "BUY" | "SELL" }))}><option value="BUY">Buy</option><option value="SELL">Sell</option></select><input type="number" min="0.0001" step="any" placeholder="Quantity" value={form.quantity} onChange={(event) => setForm((current) => ({ ...current, quantity: event.target.value }))} required /><input type="number" min="0" step="any" placeholder="Price / share" value={form.price_per_share} onChange={(event) => setForm((current) => ({ ...current, price_per_share: event.target.value }))} required /><input placeholder="Note (optional)" value={form.notes} onChange={(event) => setForm((current) => ({ ...current, notes: event.target.value }))} /><button className="primary-button">Record</button></form></> : <p className="empty-state">Add an investment before recording a transaction.</p>}
    {error && <p className="form-error">{error}</p>}
    <div className="simple-list">{transactions.map((item) => <div className="simple-list-row" key={item.id}><div><strong>{item.transaction_type} · {item.quantity} shares</strong><span>{new Date(item.transaction_date).toLocaleDateString()} · {item.notes || "No note"}</span></div><strong>{money(item.quantity * item.price_per_share)}</strong></div>)}</div>
  </section>;
}
