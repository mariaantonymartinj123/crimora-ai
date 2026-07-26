import "../styles/alerts.css";

import {
  AlertTriangle,
  Bell,
  CheckCircle2,
  Clock3,
  RefreshCw,
  ShieldAlert,
} from "lucide-react";

import {
  useEffect,
  useMemo,
  useState,
} from "react";

import {
  getRiskAlerts,
} from "../services/api";


type AlertRecord = {
  id: string;
  fir_number: string;
  alert_level: string;
  risk_score: number;
  title: string;
  description: string;
  created_at?: string;
  status?: string;
};


export default function AlertsPage() {
  const [alerts, setAlerts] =
    useState<AlertRecord[]>([]);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [filter, setFilter] =
    useState("all");


  useEffect(() => {
    void loadAlerts();
  }, []);


  async function loadAlerts() {
    setLoading(true);
    setError("");

    try {
      const result =
        await getRiskAlerts();

      setAlerts(
        normalizeAlerts(result),
      );

    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to load alerts.",
      );

    } finally {
      setLoading(false);
    }
  }


  const filteredAlerts = useMemo(
    () => {
      if (filter === "all") {
        return alerts;
      }

      return alerts.filter(
        (alert) =>
          alert.alert_level
            .toLowerCase()
            === filter,
      );
    },
    [alerts, filter],
  );


  const totals = useMemo(
    () => ({
      total: alerts.length,
      critical: alerts.filter(
        (item) =>
          item.alert_level
            .toLowerCase()
            === "critical",
      ).length,
      high: alerts.filter(
        (item) =>
          item.alert_level
            .toLowerCase()
            === "high",
      ).length,
      open: alerts.filter(
        (item) =>
          String(
            item.status || "open",
          ).toLowerCase()
            !== "resolved",
      ).length,
    }),
    [alerts],
  );


  return (
    <section className="alerts-page">

      <div className="alerts-header">

        <div>
          <span>
            Preventive intelligence
          </span>

          <h2>
            Risk Alerts Center
          </h2>

          <p>
            Review active FIR alerts, high-risk
            investigations and preventive actions
            generated from linked intelligence.
          </p>
        </div>


        <button
          type="button"
          onClick={() =>
            void loadAlerts()
          }
          disabled={loading}
        >
          <RefreshCw size={17} />
          Refresh
        </button>

      </div>


      {error && (
        <div className="alerts-error">
          {error}
        </div>
      )}


      <section className="alerts-kpi-grid">

        <AlertKpi
          icon={<Bell size={21} />}
          label="Total Alerts"
          value={totals.total}
        />

        <AlertKpi
          icon={<ShieldAlert size={21} />}
          label="Critical"
          value={totals.critical}
        />

        <AlertKpi
          icon={<AlertTriangle size={21} />}
          label="High Risk"
          value={totals.high}
        />

        <AlertKpi
          icon={<Clock3 size={21} />}
          label="Open Alerts"
          value={totals.open}
        />

      </section>


      <div className="alerts-filter-bar">

        {[
          "all",
          "critical",
          "high",
          "medium",
          "low",
        ].map((item) => (
          <button
            key={item}
            type="button"
            className={
              filter === item
                ? "active"
                : ""
            }
            onClick={() =>
              setFilter(item)
            }
          >
            {item}
          </button>
        ))}

      </div>


      <div className="alerts-list">

        {loading && (
          <div className="alerts-empty">
            Loading alerts...
          </div>
        )}


        {!loading
          && !filteredAlerts.length && (
            <div className="alerts-empty">

              <CheckCircle2 size={42} />

              <h3>
                No alerts found
              </h3>

              <p>
                No alerts match the selected filter.
              </p>

            </div>
          )}


        {!loading
          && filteredAlerts.map(
            (alert) => (
              <article
                key={alert.id}
                className={
                  `alert-card ${alert.alert_level.toLowerCase()}`
                }
              >

                <div className="alert-card-icon">
                  <ShieldAlert size={21} />
                </div>


                <div className="alert-card-content">

                  <div className="alert-card-top">

                    <div>
                      <span>
                        {alert.alert_level}
                        {" "}
                        priority
                      </span>

                      <h3>
                        {alert.title}
                      </h3>
                    </div>


                    <div className="alert-score">
                      {alert.risk_score}
                      /100
                    </div>

                  </div>


                  <p>
                    {alert.description}
                  </p>


                  <div className="alert-meta">

                    <span>
                      FIR:
                      {" "}
                      {alert.fir_number}
                    </span>

                    <span>
                      Status:
                      {" "}
                      {alert.status || "Open"}
                    </span>

                    <span>
                      {alert.created_at
                        || "Recently generated"}
                    </span>

                  </div>

                </div>

              </article>
            ),
          )}

      </div>

    </section>
  );
}


function AlertKpi({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
}) {
  return (
    <article className="alerts-kpi-card">

      <div className="alerts-kpi-icon">
        {icon}
      </div>

      <div>
        <span>
          {label}
        </span>

        <strong>
          {value}
        </strong>
      </div>

    </article>
  );
}


function normalizeAlerts(
  raw: any,
): AlertRecord[] {
  const items =
    raw?.alerts
    || raw?.data
    || (
      raw
        ? [raw]
        : []
    );

  if (!Array.isArray(items)) {
    return [];
  }

  return items.map(
    (
      item: any,
      index: number,
    ) => {
      const reasons =
        Array.isArray(
          item?.alert_reasons,
        )
          ? item.alert_reasons
              .join(" ")
          : "";

      return {
        id: String(
          item?.id
          || item?.alert_id
          || item?.fir_number
          || `alert-${index}`,
        ),

        fir_number: String(
          item?.fir_number
          || item?.fir
          || "Unknown FIR",
        ),

        alert_level: String(
          item?.alert_level
          || item?.risk_level
          || "Low",
        ),

        risk_score: Number(
          item?.risk_score
          || item?.score
          || 0,
        ),

        title: String(
          item?.title
          || `${
            item?.alert_level
            || "Risk"
          } Investigation Alert`,
        ),

        description: String(
          item?.description
          || item?.message
          || item?.summary
          || reasons
          || "Risk intelligence requires officer review.",
        ),

        created_at:
          item?.created_at
          || item?.generated_at
          || item?.timestamp
          || "Recently generated",

        status:
          item?.status
          || "Open",
      };
    },
  );
}