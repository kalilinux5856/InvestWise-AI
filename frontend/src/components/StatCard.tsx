import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  label: string;
  value: string;
  change?: string;
  positive?: boolean;
  icon: LucideIcon;
}

export function StatCard({
  label,
  value,
  change,
  positive,
  icon: Icon,
}: StatCardProps) {
  return (
    <div className="stat-card">
      <div className="stat-card-top">
        <span>{label}</span>

        <div className="stat-icon">
          <Icon size={18} />
        </div>
      </div>

      <h3>{value}</h3>

      {change && (
        <p className={positive ? "positive" : "negative"}>
          {change}
        </p>
      )}
    </div>
  );
}
