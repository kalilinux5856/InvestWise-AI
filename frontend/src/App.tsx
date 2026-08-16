import { useEffect, useState } from "react";
import { getAccessToken, logout } from "./api/auth";
import { AIDashboardCard } from "./features/ai";
import { Login } from "./features/auth/Login";
import { Register } from "./features/auth/Register";
import { InvestmentList, PortfolioOverview } from "./features/portfolio";
import { TransactionsPanel } from "./features/activity/TransactionsPanel";
import { SipsPanel } from "./features/activity/SipsPanel";
import { MarketExplorer } from "./features/market/MarketExplorer";
import { ReturnCalculators } from "./features/calculators/ReturnCalculators";
import { WatchlistPanel } from "./features/watchlist/WatchlistPanel";
import { DashboardHome } from "./features/dashboard/DashboardHome";
import { SecuritySettings } from "./features/settings/SecuritySettings";
import "./App.css";

type Page = "Dashboard" | "Portfolio" | "Transactions" | "SIPs" | "Market" | "AI Analysis" | "Watchlist" | "Calculators" | "Settings";

const navigation: { name: Page; icon: string }[] = [
  { name: "Dashboard", icon: "⌂" },
  { name: "Portfolio", icon: "◈" },
  { name: "Transactions", icon: "↔" },
  { name: "SIPs", icon: "◌" },
  { name: "Market", icon: "⌁" },
  { name: "AI Analysis", icon: "✦" },
  { name: "Watchlist", icon: "☆" },
  { name: "Calculators", icon: "∑" },
  { name: "Settings", icon: "⚙" },
];

function App() {
  const [activePage, setActivePage] = useState<Page>("Dashboard");
  const [isAuthenticated, setIsAuthenticated] = useState(() => Boolean(getAccessToken()));
  const [showRegistration, setShowRegistration] = useState(false);
  const [symbol, setSymbol] = useState("AAPL");

  useEffect(() => {
    const returnToLogin = () => setIsAuthenticated(false);
    window.addEventListener("auth:unauthorized", returnToLogin);
    return () => window.removeEventListener("auth:unauthorized", returnToLogin);
  }, []);

  if (!isAuthenticated) {
    return showRegistration
      ? <Register onRegistered={() => setShowRegistration(false)} onLogin={() => setShowRegistration(false)} />
      : <Login onLogin={() => setIsAuthenticated(true)} onRegister={() => setShowRegistration(true)} />;
  }

  const renderPage = () => {
    switch (activePage) {
      case "Dashboard":
        return <DashboardHome onNavigate={(page) => setActivePage(page)} />;
      case "Portfolio":
        return <section className="dashboard"><PortfolioOverview /><InvestmentList /></section>;
      case "Transactions":
        return <section className="dashboard"><TransactionsPanel /></section>;
      case "SIPs":
        return <section className="dashboard"><SipsPanel /></section>;
      case "Market":
        return <MarketExplorer onAnalyze={(ticker) => { setSymbol(ticker); setActivePage("AI Analysis"); }} />;
      case "AI Analysis":
        return <section className="dashboard"><div className="symbol-search"><label htmlFor="ai-symbol">Stock symbol</label><form onSubmit={(event) => { event.preventDefault(); setSymbol((current) => current.trim().toUpperCase()); }}><input id="ai-symbol" value={symbol} onChange={(event) => setSymbol(event.target.value)} placeholder="AAPL" required /><button className="primary-button">Analyze</button></form></div><AIDashboardCard symbol={symbol.trim().toUpperCase() || "AAPL"} /></section>;
      case "Watchlist":
        return <section className="dashboard"><WatchlistPanel /></section>;
      case "Calculators":
        return <ReturnCalculators />;
      case "Settings":
        return <SecuritySettings onLogout={() => { logout(); setIsAuthenticated(false); }} />;
    }
  };

  return <div className="app-shell">
    <aside className="sidebar"><div className="brand"><div className="brand-mark">I</div><div><h2>InvestWise</h2><span>AI Investment Platform</span></div></div>
      <nav className="sidebar-nav"><p className="nav-label">MENU</p>{navigation.map((item) => <button key={item.name} className={`nav-item ${activePage === item.name ? "active" : ""}`} onClick={() => setActivePage(item.name)}><span className="nav-icon">{item.icon}</span><span>{item.name}</span></button>)}</nav>
      <div className="sidebar-bottom"><button className="user-card" onClick={() => setActivePage("Settings")}><div className="avatar">P</div><div><strong>Investor</strong><span>Personal account</span></div></button></div>
    </aside>
    <main className="main-content"><header className="topbar"><div><p className="topbar-label">INVESTWISE</p><h1>{activePage}</h1></div><div className="profile"><div className="avatar small">P</div><div><strong>Investor</strong><span>Personal account</span></div></div></header>{renderPage()}</main>
  </div>;
}

export default App;
