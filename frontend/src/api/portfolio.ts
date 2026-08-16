import { apiFetch } from "./client";

export interface Portfolio {
  id: string;
  portfolio_name: string;
  total_invested: number;
  current_value: number;
  total_profit_loss: number;
  created_at: string;
}

export async function getPortfolio(): Promise<Portfolio> {
  const response = await apiFetch("/portfolio");

  if (response.status === 404) {
    return createPortfolio();
  }

  if (!response.ok) {
    throw new Error(
      `Portfolio request failed: ${response.status}`
    );
  }

  return response.json();
}

export async function createPortfolio(): Promise<Portfolio> {
  const response = await apiFetch("/portfolio", { method: "POST" });

  if (!response.ok) {
    throw new Error(`Portfolio request failed: ${response.status}`);
  }

  return response.json();
}
