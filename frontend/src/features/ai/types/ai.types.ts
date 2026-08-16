export interface AIAnalysis {
  symbol: string;
  recommendation?: string;
  prediction?: string;
  confidence: number;
  summary: string;

  price?: number;
  currency?: string;

  strengths: string[];
  risks: string[];

  lstm_probability?: number;
  market_probability?: number;

  news_sentiment?: string;
  news_sentiment_score?: number;
  news_sentiment_probability?: number;
  news_count?: number;

  final_probability?: number;
  ensemble_probability?: number;

  model_weight?: number;
  sentiment_weight?: number;

  model?: {
    lstm_probability: number;
  };

  sentiment?: {
    label: string;
    score: number;
    article_count: number;
    probability: number;
  };

  technical?: {
    rsi: number;
    sma50: number;
    macd: number;
    signal: number;
    volume_ratio: number;
  };
}