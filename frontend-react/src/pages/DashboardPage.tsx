import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  FileSearch,
  FolderOpen,
  RefreshCw,
  Search,
  ShieldCheck,
} from "lucide-react";

import {
  useEffect,
  useState,
} from "react";

import {
  useNavigate,
} from "react-router-dom";

import type {
  AnalyticsSummary,
} from "../services/api";

import {
  getAnalyticsSummary,
  getSystemHealth,
} from "../services/api";


type RecentCase = {
  fir: string;
  crime: string;
  status: string;
};


const recentCases: RecentCase[] = [
  {
    fir: "IND-CRIME-0000103",
    crime: "Theft",
    status: "Under Investigation",
  },
  {
    fir: "IND-CRIME-0000102",
    crime: "Assault",
    status: "Under Investigation",
  },
  {
    fir: "IND-CRIME-0000101",
    crime: "Cyber Crime",
    status: "New Case",
  },
];


export default function DashboardPage() {
  const navigate = useNavigate();

  const [firNumber, setFirNumber] =
    useState("IND-CRIME-0000103");

  const [summary, setSummary] =
    useState<AnalyticsSummary | null>(null);

  const [backendOnline, setBackendOnline] =
    useState(false);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");


  useEffect(() => {
    void loadDashboard();
  }, []);


  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [
        analyticsResult,
        healthResult,
      ] = await Promise.all([
        getAnalyticsSummary(),
        getSystemHealth(),
      ]);

      setSummary(analyticsResult);

      setBackendOnline(
        healthResult?.status === "healthy"
        || healthResult?.status === "success",
      );
    } catch (requestError: unknown) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : "Unable to load dashboard.";

      setError(message);
      setBackendOnline(false);
    } finally {
      setLoading(false);
    }
  }


  function openInvestigation(
    selectedFir?: string,
  ) {
    const normalizedFir = (
      selectedFir || firNumber
    )
      .trim()
      .toUpperCase();

    if (!normalizedFir) {
      setError(
        "Enter a valid FIR number.",
      );

      return;
    }

    sessionStorage.setItem(
      "selected-fir",
      normalizedFir,
    );

    navigate("/investigation");
  }


  return (
    <div className="dashboard-page">

      <section className="dashboard-hero">

        <div className="dashboard-hero-content">

          <span className="dashboard-kicker">
            Welcome back, officer
          </span>

          <h2>
            Crimora AI Command Center
          </h2>

          <p>
            Search, analyse and uncover actionable
            intelligence from linked crime data
            across Karnataka.
          </p>


          <div className="hero-search">

            <Search size={19} />

            <input
              value={firNumber}
              onChange={(event) =>
                setFirNumber(
                  event.target.value,
                )
              }
              onKeyDown={(event) => {
                if (event.key === "Enter") {
                  openInvestigation();
                }
              }}
              placeholder="Enter FIR number"
            />

            <button
              type="button"
              onClick={() =>
                openInvestigation()
              }
            >
              Open Investigation
            </button>

          </div>

        </div>


        <div className="dashboard-hero-visual">

          <div className="hero-shield">
            <ShieldCheck size={58} />
          </div>

          <span>
            Intelligent Crime Investigation
          </span>

          <small
            className={
              backendOnline
                ? "backend-status online"
                : "backend-status offline"
            }
          >
            {backendOnline
              ? "Backend connected"
              : "Backend unavailable"}
          </small>

        </div>

      </section>


      {error && (
        <div className="dashboard-error">

          <span>
            {error}
          </span>

          <button
            type="button"
            onClick={() =>
              void loadDashboard()
            }
          >
            <RefreshCw size={15} />
            Retry
          </button>

        </div>
      )}


      <section className="dashboard-stat-grid">

        <StatCard
          icon={<FileSearch size={23} />}
          label="Total FIRs"
          value={
            loading
              ? "..."
              : summary
                ?.total_crimes
                ?.toLocaleString()
                || "0"
          }
          hint="Registered cases"
        />

        <StatCard
          icon={<FolderOpen size={23} />}
          label="Open Cases"
          value={
            loading
              ? "..."
              : summary
                ?.open_cases
                ?.toLocaleString()
                || "0"
          }
          hint="Under investigation"
        />

        <StatCard
          icon={<CheckCircle2 size={23} />}
          label="Closed Cases"
          value={
            loading
              ? "..."
              : summary
                ?.closed_cases
                ?.toLocaleString()
                || "0"
          }
          hint="Completed cases"
        />

        <StatCard
          icon={<AlertTriangle size={23} />}
          label="System Status"
          value={
            backendOnline
              ? "Operational"
              : "Offline"
          }
          hint={
            summary
              ? `${Number(
                  summary.closure_rate,
                ).toFixed(1)}% closure rate`
              : "Checking backend"
          }
        />

      </section>


      <section className="dashboard-main-grid">

        <article className="dashboard-card">

          <div className="dashboard-card-header">

            <div>
              <span>
                Active investigations
              </span>

              <h3>
                Recent Cases
              </h3>
            </div>

            <button
              type="button"
              onClick={() =>
                navigate("/investigation")
              }
            >
              View All
            </button>

          </div>


          <div className="recent-case-list">

            {recentCases.map((item) => (
              <button
                key={item.fir}
                type="button"
                className="recent-case-row"
                onClick={() =>
                  openInvestigation(
                    item.fir,
                  )
                }
              >

                <div>
                  <strong>
                    {item.fir}
                  </strong>

                  <span>
                    {item.crime}
                  </span>
                </div>

                <span className="case-status">
                  {item.status}
                </span>

              </button>
            ))}

          </div>

        </article>


        <article className="dashboard-card">

          <div className="dashboard-card-header">

            <div>
              <span>
                Fast access
              </span>

              <h3>
                Quick Actions
              </h3>
            </div>

          </div>


          <div className="quick-action-grid">

            <button
              type="button"
              onClick={() =>
                openInvestigation()
              }
            >
              <Search size={21} />
              Search FIR
            </button>

            <button
              type="button"
              onClick={() =>
                navigate("/assistant")
              }
            >
              <Bot size={21} />
              Ask Crimora AI
            </button>

            <button
              type="button"
              onClick={() =>
                navigate("/network")
              }
            >
              <ShieldCheck size={21} />
              Network Analysis
            </button>

            <button
              type="button"
              onClick={() =>
                navigate("/reports")
              }
            >
              <FileSearch size={21} />
              Generate Report
            </button>

          </div>

        </article>

      </section>

    </div>
  );
}


function StatCard({
  icon,
  label,
  value,
  hint,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  hint: string;
}) {
  return (
    <article className="dashboard-stat-card">

      <div className="dashboard-stat-icon">
        {icon}
      </div>

      <div>
        <span>
          {label}
        </span>

        <strong>
          {value}
        </strong>

        <small>
          {hint}
        </small>
      </div>

    </article>
  );
}