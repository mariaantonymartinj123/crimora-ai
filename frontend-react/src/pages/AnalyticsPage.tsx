import "../styles/analytics.css";

import {
  BarChart3,
  CheckCircle2,
  FileSearch,
  FolderOpen,
  RefreshCw,
  ShieldAlert,
} from "lucide-react";

import {
  useEffect,
  useMemo,
  useState,
} from "react";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type {
  AnalyticsSummary,
} from "../services/api";

import {
  getAnalyticsSummary,
} from "../services/api";


type NamedCount = {
  name: string;
  count: number;
};


export default function AnalyticsPage() {
  const [summary, setSummary] =
    useState<AnalyticsSummary | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");


  useEffect(() => {
    void loadAnalytics();
  }, []);


  async function loadAnalytics() {
    setLoading(true);
    setError("");

    try {
      const result =
        await getAnalyticsSummary();

      setSummary(result);

    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to load analytics.",
      );

    } finally {
      setLoading(false);
    }
  }


  const topCrimeTypes = useMemo(
    () =>
      normalizeItems(
        summary?.top_crime_types,
      ),
    [summary],
  );

  const topDistricts = useMemo(
    () =>
      normalizeItems(
        summary?.top_districts,
      ),
    [summary],
  );

  const statusData = useMemo(
    () => [
      {
        name: "Open",
        value: summary?.open_cases || 0,
      },
      {
        name: "Closed",
        value: summary?.closed_cases || 0,
      },
    ],
    [summary],
  );


  return (
    <section className="analytics-page">

      <div className="analytics-header">

        <div>
          <span>
            Crime intelligence analytics
          </span>

          <h2>
            Operational Crime Analytics
          </h2>

          <p>
            Review live crime volume, case status,
            leading crime categories and district
            concentration from the Crimora backend.
          </p>
        </div>


        <button
          type="button"
          onClick={() =>
            void loadAnalytics()
          }
          disabled={loading}
        >
          <RefreshCw size={17} />
          Refresh
        </button>

      </div>


      {error && (
        <div className="analytics-error">
          {error}
        </div>
      )}


      <section className="analytics-kpi-grid">

        <KpiCard
          icon={<FileSearch size={22} />}
          label="Total Crime Records"
          value={
            loading
              ? "..."
              : formatNumber(
                  summary?.total_crimes,
                )
          }
          hint="Records available"
        />

        <KpiCard
          icon={<FolderOpen size={22} />}
          label="Open Cases"
          value={
            loading
              ? "..."
              : formatNumber(
                  summary?.open_cases,
                )
          }
          hint="Under investigation"
        />

        <KpiCard
          icon={<CheckCircle2 size={22} />}
          label="Closed Cases"
          value={
            loading
              ? "..."
              : formatNumber(
                  summary?.closed_cases,
                )
          }
          hint="Completed cases"
        />

        <KpiCard
          icon={<ShieldAlert size={22} />}
          label="Closure Rate"
          value={
            loading
              ? "..."
              : `${Number(
                  summary?.closure_rate || 0,
                ).toFixed(1)}%`
          }
          hint="Case disposal efficiency"
        />

      </section>


      <section className="analytics-main-grid">

        <article className="analytics-card">

          <div className="analytics-card-header">

            <div>
              <span>
                Crime categories
              </span>

              <h3>
                Top Crime Types
              </h3>
            </div>

            <BarChart3 size={20} />

          </div>


          <div className="analytics-chart">
            <ResponsiveContainer
              width="100%"
              height="100%"
            >
              <BarChart
                data={topCrimeTypes}
                layout="vertical"
                margin={{
                  top: 10,
                  right: 18,
                  left: 28,
                  bottom: 10,
                }}
              >
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#20364f"
                />

                <XAxis
                  type="number"
                  stroke="#7890a8"
                  tick={{
                    fontSize: 11,
                  }}
                />

                <YAxis
                  type="category"
                  dataKey="name"
                  width={120}
                  stroke="#7890a8"
                  tick={{
                    fontSize: 11,
                  }}
                />

                <Tooltip
                  contentStyle={{
                    background: "#0b1a2b",
                    border: "1px solid #294866",
                    borderRadius: 10,
                  }}
                />

                <Bar
                  dataKey="count"
                  radius={[0, 8, 8, 0]}
                />

              </BarChart>
            </ResponsiveContainer>
          </div>

        </article>


        <article className="analytics-card">

          <div className="analytics-card-header">

            <div>
              <span>
                Case progress
              </span>

              <h3>
                Investigation Status
              </h3>
            </div>

          </div>


          <div className="analytics-pie-layout">

            <div className="analytics-pie-chart">

              <ResponsiveContainer
                width="100%"
                height="100%"
              >
                <PieChart>

                  <Pie
                    data={statusData}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={68}
                    outerRadius={98}
                    paddingAngle={4}
                  >
                    {statusData.map(
                      (
                        entry,
                        index,
                      ) => (
                        <Cell
                          key={entry.name}
                          fill={
                            index === 0
                              ? "#7448ff"
                              : "#21c58c"
                          }
                        />
                      ),
                    )}
                  </Pie>

                  <Tooltip
                    contentStyle={{
                      background: "#0b1a2b",
                      border: "1px solid #294866",
                      borderRadius: 10,
                    }}
                  />

                </PieChart>
              </ResponsiveContainer>

            </div>


            <div className="analytics-legend">

              <div>
                <span className="analytics-dot open" />

                <div>
                  <strong>
                    {formatNumber(
                      summary?.open_cases,
                    )}
                  </strong>

                  <small>
                    Open Cases
                  </small>
                </div>
              </div>


              <div>
                <span className="analytics-dot closed" />

                <div>
                  <strong>
                    {formatNumber(
                      summary?.closed_cases,
                    )}
                  </strong>

                  <small>
                    Closed Cases
                  </small>
                </div>
              </div>

            </div>

          </div>

        </article>

      </section>


      <section className="analytics-card">

        <div className="analytics-card-header">

          <div>
            <span>
              Geographic concentration
            </span>

            <h3>
              Top Districts
            </h3>
          </div>

        </div>


        <div className="analytics-district-grid">

          {topDistricts.length ? (
            topDistricts.map(
              (
                item,
                index,
              ) => (
                <article
                  key={item.name}
                  className="analytics-district-card"
                >

                  <span>
                    #{index + 1}
                  </span>

                  <div>
                    <strong>
                      {item.name}
                    </strong>

                    <small>
                      {item.count.toLocaleString()}
                      {" "}
                      records
                    </small>
                  </div>

                </article>
              ),
            )
          ) : (
            <div className="analytics-empty">
              No district data available.
            </div>
          )}

        </div>

      </section>

    </section>
  );
}


function KpiCard({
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
    <article className="analytics-kpi-card">

      <div className="analytics-kpi-icon">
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


function normalizeItems(
  items: unknown,
): NamedCount[] {
  if (!Array.isArray(items)) {
    return [];
  }

  return items
    .map((item: any) => ({
      name:
        item?.name
        || item?.crime_type
        || item?.district
        || item?.city
        || "Unknown",
      count: Number(
        item?.count
        || item?.total
        || item?.value
        || 0,
      ),
    }))
    .filter((item) => item.count > 0)
    .slice(0, 10);
}


function formatNumber(
  value: number | undefined,
) {
  return Number(
    value || 0,
  ).toLocaleString();
}