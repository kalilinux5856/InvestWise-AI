export interface MarketQuote {
  symbol: string;
  company_name: string;
  current_price: number;
  previous_close: number;
  change: number;
  change_percent: number;
  currency: string;
}

export interface TechnicalAnalysis extends MarketQuote {
  sma: number;
  ema: number;
  rsi: number;
  macd: number;
  signal: number;
  volume_ratio: number;
  recommendation: string;
}

async function marketRequest<T>(path: string): Promise<T> {
  const response = await fetch(`/api${path}`);
  if (!response.ok) throw new Error(`Market request failed: ${response.status}`);
  return response.json();
}

export const getQuote = (symbol: string) => marketRequest<MarketQuote>(`/market/quote/${encodeURIComponent(symbol)}`);
export const getTechnicalAnalysis = (symbol: string) => marketRequest<TechnicalAnalysis>(`/technical/analyze/${encodeURIComponent(symbol)}`);
