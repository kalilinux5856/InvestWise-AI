import { apiFetch } from "./client";

export interface Transaction {
  id: string;
  investment_id: string;
  transaction_type: "BUY" | "SELL";
  quantity: number;
  price_per_share: number;
  brokerage_fee: number;
  notes: string | null;
  transaction_date: string;
  realized_profit: number;
}

export async function getTransactions(investmentId: string): Promise<Transaction[]> {
  const response = await apiFetch(`/transactions/${investmentId}`);
  if (!response.ok) throw new Error(`Transaction request failed: ${response.status}`);
  return response.json();
}

export async function createTransaction(investmentId: string, data: Omit<Transaction, "id" | "investment_id" | "transaction_date" | "realized_profit">): Promise<Transaction> {
  const response = await apiFetch(`/transactions/${investmentId}`, { method: "POST", body: JSON.stringify(data) });
  if (!response.ok) { const error = await response.json().catch(() => null); throw new Error(error?.detail || `Unable to save transaction: ${response.status}`); }
  return response.json();
}
