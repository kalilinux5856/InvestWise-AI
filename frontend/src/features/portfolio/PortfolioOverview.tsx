import { useEffect, useState } from "react";
import { getPortfolio } from "../../api/portfolio";
import type { Portfolio } from "../../api/portfolio";
import { PortfolioChart } from "./PortfolioChart";
import { formatMoney } from "../../utils/currency";

export function PortfolioOverview() {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadPortfolio = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getPortfolio();
      setPortfolio(data);
    } catch (err) {
      console.error(err);

      setError(
        err instanceof Error
          ? err.message
          : "Failed to load portfolio."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void Promise.resolve().then(loadPortfolio);
  }, []);

  if (loading) {
    return (
      <div className="portfolio-loading">
        <div className="loading-spinner" />
        <p>Loading your portfolio...</p>
      </div>
    );
  }

  if (error || !portfolio) {
    return (
      <div className="portfolio-error">
        <h2>Unable to load portfolio</h2>
        <p>{error || "No portfolio available."}</p>

        <button onClick={loadPortfolio}>
          Retry
        </button>
      </div>
    );
  }

  const returnPercentage =
    portfolio.total_invested > 0
      ? (portfolio.total_profit_loss /
          portfolio.total_invested) *
        100
      : 0;

  const formatCurrency = formatMoney;

  return (
    <section className="portfolio-overview">
      <div className="portfolio-heading">
        <div>
          <p className="label">INVESTWISE</p>

          <h1>Investment Dashboard</h1>

          <p className="portfolio-subtitle">
            Track, analyze and manage your investments.
          </p>
        </div>

        <div className="portfolio-name">
          {portfolio.portfolio_name}
        </div>
      </div>

      <div className="portfolio-stats">

        <div className="portfolio-stat">
          <p className="label">TOTAL INVESTED</p>

          <h2>
            {formatCurrency(
              portfolio.total_invested
            )}
          </h2>

          <span>
            Capital invested
          </span>
        </div>

        <div className="portfolio-stat">
          <p className="label">CURRENT VALUE</p>

          <h2>
            {formatCurrency(
              portfolio.current_value
            )}
          </h2>

          <span>
            Current portfolio value
          </span>
        </div>

        <PortfolioChart
          totalInvested={portfolio.total_invested}
          currentValue={portfolio.current_value}
        />

        <div className="portfolio-stat profit">
          <p className="label">TOTAL RETURN</p>

          <h2>
            {formatCurrency(
              portfolio.total_profit_loss
            )}
          </h2>

          <span>
            +{returnPercentage.toFixed(2)}% overall return
          </span>
        </div>

      </div>
    </section>
  );
}
