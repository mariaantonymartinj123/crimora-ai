import {
  Activity,
  BarChart3,
  Bell,
  Bot,
  ChevronLeft,
  ChevronRight,
  FileText,
  GitBranch,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  Radar,
  Search,
  Settings,
  ShieldAlert,
  ShieldCheck,
  Sun,
  UserRound,
  Wifi,
  WifiOff,
  X,
} from "lucide-react";

import {
  type ReactNode,
  useEffect,
  useMemo,
  useState,
} from "react";

import {
  NavLink,
  useNavigate,
} from "react-router-dom";

import {
  useAuth,
} from "../../context/AuthContext";

import {
  getSystemHealth,
} from "../../services/api";

const navigationItems = [
  { to: "/", label: "Command Center", icon: LayoutDashboard },
  { to: "/investigation", label: "Investigations", icon: Search },
  { to: "/assistant", label: "AI Assistant", icon: Bot },
  { to: "/analytics", label: "Crime Analytics", icon: BarChart3 },
  { to: "/network", label: "Network Analysis", icon: GitBranch },
  { to: "/forecast", label: "Crime Forecasting", icon: Radar },
  { to: "/reports", label: "Reports", icon: FileText },
  { to: "/alerts", label: "Live Alerts", icon: ShieldAlert },
  { to: "/settings", label: "Settings", icon: Settings },
];

export default function AppLayout({ children }: { children: ReactNode }) {
  const { officerName, logout } = useAuth();
  const navigate = useNavigate();

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchValue, setSearchValue] = useState("");
  const [backendOnline, setBackendOnline] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">(
    (localStorage.getItem("crimora-theme") as "dark" | "light") || "dark",
  );
  const [now, setNow] = useState(new Date());

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("crimora-theme", theme);
  }, [theme]);

  useEffect(() => {
    const clock = window.setInterval(() => setNow(new Date()), 1000);
    return () => window.clearInterval(clock);
  }, []);

  useEffect(() => {
    let active = true;

    async function checkHealth() {
      try {
        const result = await getSystemHealth();
        const online = result?.status === "healthy" || result?.status === "success";
        if (active) setBackendOnline(online);
      } catch {
        if (active) setBackendOnline(false);
      }
    }

    void checkHealth();
    const timer = window.setInterval(() => void checkHealth(), 15000);

    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, []);

  const initials = useMemo(() => {
    const parts = officerName.trim().split(/\s+/).filter(Boolean);
    return parts.slice(0, 2).map((part) => part[0]?.toUpperCase()).join("") || "AO";
  }, [officerName]);

  function handleLogout() {
    logout();
    navigate("/login");
  }

  function submitGlobalSearch() {
    const value = searchValue.trim().toUpperCase();
    if (!value) return;

    sessionStorage.setItem("selected-fir", value);
    setMobileOpen(false);
    navigate("/investigation");
  }

  return (
    <div className={`command-shell ${sidebarCollapsed ? "sidebar-is-collapsed" : ""}`}>
      {mobileOpen && (
        <button
          className="mobile-sidebar-backdrop"
          aria-label="Close navigation"
          onClick={() => setMobileOpen(false)}
        />
      )}

      <aside className={`command-sidebar ${mobileOpen ? "mobile-open" : ""}`}>
        <div className="sidebar-brand">
          <img src="/crimora-mark.svg" alt="Crimora AI" className="sidebar-logo" />

          {!sidebarCollapsed && (
            <div className="sidebar-brand-copy">
              <span>Karnataka State Police</span>
              <h1>CRIMORA AI</h1>
              <p>Crime Intelligence Platform</p>
            </div>
          )}

          <button
            className="mobile-sidebar-close"
            aria-label="Close navigation"
            onClick={() => setMobileOpen(false)}
          >
            <X size={19} />
          </button>
        </div>

        <div className="sidebar-section-label">
          {sidebarCollapsed ? "•" : "OPERATIONS"}
        </div>

        <nav className="sidebar-navigation">
          {navigationItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/"}
              onClick={() => setMobileOpen(false)}
              title={sidebarCollapsed ? label : undefined}
              className={({ isActive }) => `sidebar-link ${isActive ? "active" : ""}`}
            >
              <Icon size={19} />
              {!sidebarCollapsed && <span>{label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-spacer" />

        {!sidebarCollapsed ? (
          <div className="sidebar-security-card">
            <div className="sidebar-security-icon"><ShieldCheck size={18} /></div>
            <div>
              <strong>Secure intelligence session</strong>
              <span>Encrypted • Audit logging active</span>
            </div>
          </div>
        ) : (
          <div className="sidebar-security-mini" title="Secure session">
            <ShieldCheck size={18} />
          </div>
        )}

        <div className="sidebar-officer-card">
          <div className="officer-avatar">{initials}</div>
          {!sidebarCollapsed && (
            <div>
              <strong>{officerName}</strong>
              <span>KSP Intelligence Unit</span>
            </div>
          )}
        </div>

        <button className="sidebar-logout" onClick={handleLogout} title="Sign out">
          <LogOut size={18} />
          {!sidebarCollapsed && "Sign out"}
        </button>

        <button
          className="sidebar-collapse-button"
          aria-label="Toggle sidebar"
          onClick={() => setSidebarCollapsed((value) => !value)}
        >
          {sidebarCollapsed ? <ChevronRight size={17} /> : <ChevronLeft size={17} />}
        </button>
      </aside>

      <main className="command-main">
        <header className="command-topbar">
          <div className="topbar-left">
            <button
              className="topbar-menu-button"
              aria-label="Open navigation"
              onClick={() => setMobileOpen(true)}
            >
              <Menu size={20} />
            </button>

            <div className="global-search">
              <Search size={18} />
              <input
                value={searchValue}
                onChange={(event) => setSearchValue(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter") submitGlobalSearch();
                }}
                placeholder="Search FIR number and open investigation..."
              />
              <span className="search-shortcut">ENTER</span>
            </div>
          </div>

          <div className="topbar-actions">
            <div className={`backend-status-pill ${backendOnline ? "online" : "offline"}`}>
              {backendOnline ? <Wifi size={14} /> : <WifiOff size={14} />}
              <span>{backendOnline ? "Live backend" : "Demo / offline"}</span>
            </div>

            <div className="topbar-clock">
              <strong>{now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</strong>
              <span>{now.toLocaleDateString([], { day: "2-digit", month: "short", year: "numeric" })}</span>
            </div>

            <button
              className="topbar-icon-button"
              title="Toggle theme"
              onClick={() => setTheme((value) => value === "dark" ? "light" : "dark")}
            >
              {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
            </button>

            <button className="topbar-icon-button" title="System activity">
              <Activity size={18} />
            </button>

            <button className="topbar-icon-button" title="Alerts" onClick={() => navigate("/alerts")}>
              <Bell size={18} />
              <span className="notification-dot">3</span>
            </button>

            <div className="topbar-profile">
              <span className="online-indicator" />
              <div className="topbar-profile-avatar">{initials}</div>
              <div className="topbar-profile-copy">
                <strong>{officerName}</strong>
                <span>Authorized Officer</span>
              </div>
              <UserRound size={16} className="topbar-profile-icon" />
            </div>
          </div>
        </header>

        <section className="command-content">{children}</section>
      </main>
    </div>
  );
}
