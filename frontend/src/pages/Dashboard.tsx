import { AIDashboardCard } from "../features/ai";
import {
  PortfolioOverview,
  InvestmentList,
} from "../features/portfolio";

function Dashboard() {
  return (
    <main className="app">

      <div className="dashboard-container">

        <PortfolioOverview />

        <InvestmentList />

        <AIDashboardCard symbol="AAPL" />

      </div>

    </main>
  );
}

export default Dashboard;