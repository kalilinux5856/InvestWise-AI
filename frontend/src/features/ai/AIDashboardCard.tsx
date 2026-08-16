import { useEffect, useState } from "react";
import { analyzeStock } from "../../api/ai";
import type { AIAnalysis } from "./types/ai.types"

interface Props {
  symbol?: string;
}

export function AIDashboardCard({ symbol = "AAPL" }: Props) {
  const [data, setData] = useState<AIAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadAnalysis = async (ticker: string) => {
    try {
      setLoading(true);
      setError("");

      const result = await analyzeStock(ticker);
      setData(result);
    } catch (err) {
      console.error(err);
      setError("Failed to fetch AI analysis.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void Promise.resolve().then(() => loadAnalysis(symbol));
  }, [symbol]);

  if (loading) {
    return (
      <div className="ai-dashboard">
        <div className="ai-loading">
          <div className="loading-spinner" />
          <h2>Analyzing {symbol}</h2>
          <p>
            Running LSTM, sentiment and technical analysis...
          </p>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="ai-dashboard">
        <div className="ai-error">
          <h2>InvestWise AI</h2>
          <p>{error || "No analysis available."}</p>
          <button onClick={() => loadAnalysis(symbol)}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  const recommendationClass =
    data.prediction?.toLowerCase() ||
    data.recommendation?.toLowerCase() ||
    "hold";

  const finalProbability =
    data.final_probability ?? data.ensemble_probability ?? 0;

  const confidence = data.confidence ?? 0;

  return (
    <div className="ai-dashboard">

      {/* HEADER */}
      <div className="ai-header">
        <div>
          <p className="ai-eyebrow">INVESTWISE</p>
          <h1>AI Investment Dashboard</h1>
          <p className="ai-subtitle">
            AI-powered investment analysis
          </p>
        </div>

        <div className="ai-symbol">
          <span>{data.symbol}</span>
        </div>
      </div>

      {/* STOCK OVERVIEW */}
      <section className="ai-overview">

        <div className="stock-info">
          <p className="label">ANALYZING</p>
          <h2>{data.symbol}</h2>

          {data.price !== undefined && (
            <div className="stock-price">
              {data.price.toFixed(2)}
              <span>{data.currency}</span>
            </div>
          )}
        </div>

        <div className={`prediction ${recommendationClass}`}>
          <p className="label">AI PREDICTION</p>

          <div className="prediction-value">
            {data.prediction || data.recommendation}
          </div>

          <p className="confidence">
            AI Confidence{" "}
            <strong>{confidence.toFixed(2)}%</strong>
          </p>
        </div>

      </section>

      {/* SUMMARY */}
      <section className="ai-summary">
        <p>{data.summary}</p>
      </section>

      {/* MODEL BREAKDOWN */}
      <section className="ai-grid">

        <div className="ai-panel">
          <div className="panel-heading">
            <div>
              <p className="label">MARKET MODEL</p>
              <h3>LSTM</h3>
            </div>

            <span className="panel-value">
              {(
                (data.model?.lstm_probability ??
                  data.lstm_probability ??
                  0) * 100
              ).toFixed(2)}
              %
            </span>
          </div>

          <div className="progress-track">
            <div
              className="progress-fill"
              style={{
                width: `${
                  (data.model?.lstm_probability ??
                    data.lstm_probability ??
                    0) * 100
                }%`,
              }}
            />
          </div>

          <p className="panel-description">
            Model probability
          </p>
        </div>

        <div className="ai-panel">
          <div className="panel-heading">
            <div>
              <p className="label">NEWS SENTIMENT</p>
              <h3>
                {data.sentiment?.label ??
                  data.news_sentiment ??
                  "neutral"}
              </h3>
            </div>

            <span className="panel-value">
              {(
                (data.sentiment?.probability ??
                  data.news_sentiment_probability ??
                  0) * 100
              ).toFixed(0)}
              %
            </span>
          </div>

          <div className="progress-track">
            <div
              className="progress-fill sentiment"
              style={{
                width: `${
                  (data.sentiment?.probability ??
                    data.news_sentiment_probability ??
                    0) * 100
                }%`,
              }}
            />
          </div>

          <p className="panel-description">
            {data.sentiment?.article_count ??
              data.news_count ??
              0}{" "}
            recent articles
          </p>
        </div>

      </section>

      {/* FINAL PROBABILITY */}
      <section className="probability-panel">

        <div>
          <p className="label">FINAL AI PROBABILITY</p>
          <h2>{(finalProbability * 100).toFixed(2)}%</h2>
        </div>

        <div className="probability-bar">
          <div
            className="probability-fill"
            style={{
              width: `${finalProbability * 100}%`,
            }}
          />
        </div>

      </section>

      {/* TECHNICAL ANALYSIS */}
      {data.technical && (
        <section className="technical-section">

          <div className="section-title">
            <p className="label">TECHNICAL ANALYSIS</p>
            <h2>Market Indicators</h2>
          </div>

          <div className="technical-grid">

            <div className="metric">
              <span>RSI</span>
              <strong>
                {data.technical.rsi.toFixed(2)}
              </strong>
            </div>

            <div className="metric">
              <span>SMA 50</span>
              <strong>
                ${data.technical.sma50.toFixed(2)}
              </strong>
            </div>

            <div className="metric">
              <span>MACD</span>
              <strong>
                {data.technical.macd.toFixed(2)}
              </strong>
            </div>

            <div className="metric">
              <span>Signal</span>
              <strong>
                {data.technical.signal.toFixed(2)}
              </strong>
            </div>

            <div className="metric">
              <span>Volume Ratio</span>
              <strong>
                {data.technical.volume_ratio.toFixed(2)}x
              </strong>
            </div>

          </div>
        </section>
      )}

      {/* STRENGTHS + RISKS */}
      <section className="signals-grid">

        <div className="signals-panel strengths">
          <p className="label">POSITIVE SIGNALS</p>
          <h2>Strengths</h2>

          {data.strengths.map((item, index) => (
            <div className="signal" key={index}>
              <span className="signal-icon">✓</span>
              <span>{item}</span>
            </div>
          ))}
        </div>

        <div className="signals-panel risks">
          <p className="label">NEGATIVE SIGNALS</p>
          <h2>Risks</h2>

          {data.risks.map((item, index) => (
            <div className="signal" key={index}>
              <span className="signal-icon">!</span>
              <span>{item}</span>
            </div>
          ))}
        </div>

      </section>

    </div>
  );
}
