import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    Tooltip,
    CartesianGrid,
  } from "recharts";
import { formatMoney } from "../../utils/currency";

  interface PortfolioChartProps {
    totalInvested: number;
    currentValue: number;
  }

  export function PortfolioChart({
    totalInvested,
    currentValue,
  }: PortfolioChartProps) {
    const data = [
      {
        name: "Invested",
        value: totalInvested,
      },
      {
        name: "Current",
        value: currentValue,
      },
    ];

    const formatCurrency = (value: number) => formatMoney(value);

    return (
      <section className="portfolio-chart-section">
        <div className="section-title">
          <p className="label">PORTFOLIO PERFORMANCE</p>
          <h2>Investment Value</h2>
        </div>

        <div className="portfolio-chart">
          <ResponsiveContainer width="100%" height={320}>
            <LineChart
              data={data}
              margin={{
                top: 20,
                right: 20,
                left: 10,
                bottom: 10,
              }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                stroke="rgba(255,255,255,0.08)"
              />

              <XAxis
                dataKey="name"
                tick={{ fill: "currentColor" }}
                axisLine={false}
                tickLine={false}
              />

              <YAxis
                tickFormatter={formatCurrency}
                tick={{ fill: "currentColor" }}
                axisLine={false}
                tickLine={false}
              />

              <Tooltip
                formatter={(value) =>
                  formatCurrency(Number(value))
                }
                contentStyle={{
                  background: "#151515",
                  border: "1px solid rgba(255,255,255,0.1)",
                  borderRadius: "10px",
                }}
              />

              <Line
                dataKey="value"
                type="monotone"
                stroke="#d4a017"
                strokeWidth={3}
                dot={{ r: 5, fill: "#d4a017" }}
                activeDot={{ r: 7 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>
    );
  }
