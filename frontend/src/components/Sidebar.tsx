import {
  LayoutDashboard,
  BriefcaseBusiness,
  ArrowLeftRight,
  Repeat,
  BrainCircuit,
  Star,
  Settings,
} from "lucide-react";

interface SidebarProps {
  activePage: string;
  onNavigate: (page: string) => void;
}

const navigation = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "portfolio", label: "Portfolio", icon: BriefcaseBusiness },
  { id: "transactions", label: "Transactions", icon: ArrowLeftRight },
  { id: "sips", label: "SIPs", icon: Repeat },
  { id: "ai", label: "AI Analysis", icon: BrainCircuit },
  { id: "watchlist", label: "Watchlist", icon: Star },
];

export function Sidebar({ activePage, onNavigate }: SidebarProps) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="brand-mark">I</div>

        <div>
          <h2>InvestWise</h2>
          <span>AI INVESTING</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        <p className="nav-section-title">MENU</p>

        {navigation.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.id}
              className={`nav-item ${
                activePage === item.id ? "active" : ""
              }`}
              onClick={() => onNavigate(item.id)}
            >
              <Icon size={19} />
              <span>{item.label}</span>
            </button>
          );
        })}

        <p className="nav-section-title settings-title">ACCOUNT</p>

        <button
          className={`nav-item ${
            activePage === "settings" ? "active" : ""
          }`}
          onClick={() => onNavigate("settings")}
        >
          <Settings size={19} />
          <span>Settings</span>
        </button>
      </nav>

      <div className="sidebar-footer">
        <div className="ai-status-dot" />

        <div>
          <strong>AI Engine</strong>
          <span>Online</span>
        </div>
      </div>
    </aside>
  );
}
