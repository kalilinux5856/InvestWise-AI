import { Bell, Search } from "lucide-react";

interface TopbarProps {
  title: string;
}

export function Topbar({ title }: TopbarProps) {
  return (
    <header className="topbar">
      <div>
        <p className="topbar-section">INVESTWISE</p>
        <h1>{title}</h1>
      </div>

      <div className="topbar-actions">
        <div className="search-box">
          <Search size={17} />
          <input
            type="text"
            placeholder="Search stocks..."
          />
        </div>

        <button className="icon-button">
          <Bell size={19} />
        </button>

        <div className="profile">
          <div className="profile-avatar">P</div>

          <div className="profile-info">
            <strong>Investor</strong>
            <span>Personal Account</span>
          </div>
        </div>
      </div>
    </header>
  );
}