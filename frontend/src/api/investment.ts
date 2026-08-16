import { apiFetch } from "./client";
import { createPortfolio } from "./portfolio";

export interface Investment {
  id: string;
  portfolio_id: string;
  symbol: string;
  company_name: string;
  quantity: number;
  average_buy_price: number;
  current_price: number;
  sector?: string;
  created_at: string;
}

export async function getInvestments(): Promise<Investment[]> {
  const response = await apiFetch("/investments");

  if (!response.ok) {
    throw new Error(
      `Investment request failed: ${response.status}`
    );
  }

  return response.json();
}

export interface CreateInvestmentRequest {
  symbol: string;
  company_name: string;
  quantity: number;
  average_buy_price: number;
  current_price: number;
  sector?: string;
}

export async function createInvestment(
  data: CreateInvestmentRequest
): Promise<Investment> {
  const request = () => apiFetch("/investments", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(data),
  });

  let response = await request();

  // A new account has no portfolio until its first holding is added.
  if (response.status === 404) {
    await createPortfolio();
    response = await request();
  }

  if (!response.ok) {
    if (response.status === 401) {
      throw new Error("Session expired. Please login again.");
    }

    const error = await response.json().catch(() => null);

    throw new Error(
      error?.detail || `Failed to create investment: ${response.status}`
    );
  }

  return response.json();
}
