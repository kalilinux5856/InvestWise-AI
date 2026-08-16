import { useEffect, useState } from "react";
import { getInvestments, type Investment } from "../../api/investment";
import { getPortfolio, type Portfolio } from "../../api/portfolio";
import { formatMoney } from "../../utils/currency";

interface DashboardHomeProps {
  onNavigate: (page: "Portfolio" | "Market" | "AI Analysis" | "SIPs") => void;
}

export function DashboardHome({ onNavigate }: DashboardHomeProps) {
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [holdings, setHoldings] = useState<Investment[]>([]);

  useEffect(() => {
    void Promise.resolve().then(async () => {
      const [portfolioResult, holdingsResult] = await Promise.allSettled([getPortfolio(), getInvestments()]);
      if (portfolioResult.status === "fulfilled") setPortfolio(portfolioResult.value);
      if (holdingsResult.status === "fulfilled") setHoldings(holdingsResult.value);
    });
  }, []);

  const invested = portfolio?.total_invested ?? 0;
  const value = portfolio?.current_value ?? 0;
  const profit = portfolio?.total_profit_loss ?? 0;
  const returnPercent = invested > 0 ? (profit / invested) * 100 : 0;

  return <section className="dashboard dashboard-home">
    <div className="welcome"><div><p className="section-label">OVERVIEW</p><h2>Good to see you.</h2><p>Use the workspace below to research, plan, and act on your investments.</p></div><button className="primary-button" onClick={() => onNavigate("Market")}>Explore market</button></div>
    <div className="overview-grid">
      <div className="overview-stat"><span>Portfolio value</span><strong>{formatMoney(value)}</strong><small>{holdings.length} active holding{holdings.length === 1 ? "" : "s"}</small></div>
      <div className="overview-stat"><span>Total gain / loss</span><strong className={profit >= 0 ? "positive" : "negative"}>{profit >= 0 ? "+" : ""}{formatMoney(profit)}</strong><small className={profit >= 0 ? "positive" : "negative"}>{returnPercent >= 0 ? "+" : ""}{returnPercent.toFixed(2)}% overall</small></div>
      <div className="overview-stat"><span>Capital invested</span><strong>{formatMoney(invested)}</strong><small>Across your tracked positions</small></div>
    </div>
    <div className="workspace-grid">
      <button className="workspace-card" onClick={() => onNavigate("Market")}><span>⌁</span><div><h3>Market explorer</h3><p>Look up price, trend and technical signals for any ticker.</p></div><b>Research →</b></button>
      <button className="workspace-card" onClick={() => onNavigate("AI Analysis")}><span>✦</span><div><h3>InvestWise AI</h3><p>Run an LSTM, sentiment and technical analysis.</p></div><b>Analyze →</b></button>
      <button className="workspace-card" onClick={() => onNavigate("SIPs")}><span>◌</span><div><h3>Recurring plans</h3><p>Set up and review scheduled investment plans.</p></div><b>Manage →</b></button>
      <button className="workspace-card" onClick={() => onNavigate("Portfolio")}><span>◈</span><div><h3>Portfolio</h3><p>Review holdings, transactions and allocation in detail.</p></div><b>Open →</b></button>
    </div>
  </section>;
}
