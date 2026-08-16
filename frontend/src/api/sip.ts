import { apiFetch } from "./client";

export interface SIP {
  id: string;
  investment_id: string;
  amount: number;
  frequency: "DAILY" | "WEEKLY" | "MONTHLY";
  next_execution_date: string;
  is_active: boolean;
}

export async function getSips(investmentId: string): Promise<SIP[]> {
  const response = await apiFetch(`/sip/${investmentId}`);
  if (!response.ok) throw new Error(`SIP request failed: ${response.status}`);
  return response.json();
}

export async function createSip(investmentId: string, data: Pick<SIP, "amount" | "frequency" | "next_execution_date">): Promise<SIP> {
  const response = await apiFetch(`/sip/${investmentId}`, { method: "POST", body: JSON.stringify(data) });
  if (!response.ok) { const error = await response.json().catch(() => null); throw new Error(error?.detail || `Unable to create SIP: ${response.status}`); }
  return response.json();
}

export async function deleteSip(id: string): Promise<void> {
  const response = await apiFetch(`/sip/${id}`, { method: "DELETE" });
  if (!response.ok) throw new Error(`Unable to delete SIP: ${response.status}`);
}
