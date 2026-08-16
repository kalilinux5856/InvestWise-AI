import { useEffect, useState } from "react";
import {
  createInvestment,
  getInvestments,
  type Investment,
} from "../../api/investment";
import { formatMoney } from "../../utils/currency";

export function InvestmentList() {
  const [investments, setInvestments] = useState<Investment[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const [form, setForm] = useState({
    symbol: "",
    company_name: "",
    quantity: "",
    average_buy_price: "",
    current_price: "",
    sector: "",
  });

  const loadInvestments = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getInvestments();
      setInvestments(data);
    } catch (err) {
      console.error(err);

      setError(
        err instanceof Error
          ? err.message
          : "Failed to load investments."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void Promise.resolve().then(loadInvestments);
  }, []);

  const formatCurrency = formatMoney;

  const handleChange = (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();

    try {
      setSubmitting(true);
      setError("");

      await createInvestment({
        symbol: form.symbol.trim().toUpperCase(),
        company_name: form.company_name,
        quantity: Number(form.quantity),
        average_buy_price: Number(form.average_buy_price),
        current_price: Number(form.current_price),
        sector: form.sector || undefined,
      });

      // The backend merges purchases of an existing symbol and recalculates
      // the weighted average. Reload the canonical rows instead of appending
      // the returned row, which previously made one holding appear twice.
      await loadInvestments();

      setForm({
        symbol: "",
        company_name: "",
        quantity: "",
        average_buy_price: "",
        current_price: "",
        sector: "",
      });

      setShowForm(false);
    } catch (err) {
      console.error(err);

      setError(
        err instanceof Error
          ? err.message
          : "Failed to create investment."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <section className="investments-section">
        <p>Loading investments...</p>
      </section>
    );
  }

  return (
    <section className="investments-section">

      <div className="investment-header">
        <div className="section-title">
          <p className="label">PORTFOLIO HOLDINGS</p>
          <h2>Your Investments</h2>
        </div>

        <button
          className="primary-button"
          onClick={() => setShowForm((value) => !value)}
        >
          {showForm ? "Cancel" : "+ Add Investment"}
        </button>
      </div>

      {error && (
        <div className="investment-message" style={{ color: "#ef4444" }}>
          <p>{error}</p>
          <button className="secondary-button" onClick={loadInvestments}>
            Retry
          </button>
        </div>
      )}

      {showForm && (
        <form
          className="investment-form"
          onSubmit={handleSubmit}
          style={{ marginBottom: "24px", display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: "16px" }}
        >
          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Symbol</label>
            <input
              name="symbol"
              placeholder="AAPL"
              value={form.symbol}
              onChange={handleChange}
              required
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Company Name</label>
            <input
              name="company_name"
              placeholder="Apple Inc."
              value={form.company_name}
              onChange={handleChange}
              required
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Quantity</label>
            <input
              name="quantity"
              type="number"
              min="0.01"
              step="any"
              placeholder="10"
              value={form.quantity}
              onChange={handleChange}
              required
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Average Buy Price</label>
            <input
              name="average_buy_price"
              type="number"
              min="0"
              step="any"
              placeholder="150"
              value={form.average_buy_price}
              onChange={handleChange}
              required
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Current Price</label>
            <input
              name="current_price"
              type="number"
              min="0"
              step="any"
              placeholder="180"
              value={form.current_price}
              onChange={handleChange}
              required
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div className="form-field" style={{ gridColumn: "span 1" }}>
            <label style={{ display: "block", marginBottom: "6px", fontSize: "12px", opacity: 0.7 }}>Sector</label>
            <input
              name="sector"
              placeholder="Technology"
              value={form.sector}
              onChange={handleChange}
              style={{ width: "100%", padding: "10px", borderRadius: "8px", border: "1px solid rgba(255,255,255,0.1)", background: "rgba(255,255,255,0.03)", color: "inherit" }}
            />
          </div>

          <div style={{ gridColumn: "span 2" }}>
            <button
              className="primary-button"
              type="submit"
              disabled={submitting}
              style={{ width: "100%" }}
            >
              {submitting ? "Adding..." : "Add Investment"}
            </button>
          </div>
        </form>
      )}

      {investments.length === 0 ? (
        <div className="investment-message">
          <p>No investments found.</p>
        </div>
      ) : (
        <div className="investment-list">

          {investments.map((investment) => {
            const invested =
              investment.quantity *
              investment.average_buy_price;

            const currentValue =
              investment.quantity *
              investment.current_price;

            const profitLoss =
              currentValue - invested;

            const returnPercentage =
              invested > 0
                ? (profitLoss / invested) * 100
                : 0;

            return (
              <div
                className="investment-row"
                key={investment.id}
              >

                <div className="investment-company">
                  <div className="investment-symbol">
                    {investment.symbol}
                  </div>

                  <div>
                    <h3>
                      {investment.company_name}
                    </h3>

                    <span>
                      {investment.sector || "—"}
                    </span>
                  </div>
                </div>

                <div className="investment-metric">
                  <span>QUANTITY</span>
                  <strong>
                    {investment.quantity}
                  </strong>
                </div>

                <div className="investment-metric">
                  <span>AVG. BUY</span>
                  <strong>
                    {formatCurrency(
                      investment.average_buy_price
                    )}
                  </strong>
                </div>

                <div className="investment-metric">
                  <span>CURRENT PRICE</span>
                  <strong>
                    {formatCurrency(
                      investment.current_price
                    )}
                  </strong>
                </div>

                <div className="investment-metric">
                  <span>VALUE</span>
                  <strong>
                    {formatCurrency(currentValue)}
                  </strong>
                </div>

                <div
                  className={`investment-return ${
                    profitLoss >= 0
                      ? "positive"
                      : "negative"
                  }`}
                >
                  <span>RETURN</span>

                  <strong>
                    {profitLoss >= 0 ? "+" : ""}
                    {formatCurrency(profitLoss)}
                  </strong>

                  <small>
                    {returnPercentage >= 0 ? "+" : ""}
                    {returnPercentage.toFixed(2)}%
                  </small>
                </div>

              </div>
            );
          })}

        </div>
      )}

    </section>
  );
}
