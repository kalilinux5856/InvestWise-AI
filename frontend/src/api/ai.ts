import type { AIAnalysis } from "../features/ai/types/ai.types";

export async function analyzeStock(
  symbol: string
): Promise<AIAnalysis> {
  const response = await fetch(
    `/api/ai/analyze/${encodeURIComponent(symbol)}`
  );

  if (!response.ok) {
    throw new Error(
      `AI analysis failed: ${response.status}`
    );
  }

  return response.json();
}