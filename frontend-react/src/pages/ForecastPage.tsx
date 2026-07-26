import "../styles/forecast.css";

import {
  AlertTriangle,
  CalendarDays,
  RefreshCw,
  Sparkles,
  TrendingUp,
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
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import {
  getDistrictForecast,
  getForecastDistricts,
} from "../services/api";


type DistrictOption = {
  state: string;
  district: string;
};


export default function ForecastPage() {
  const [stateName, setStateName] =
    useState("Karnataka");

  const [districtName, setDistrictName] =
    useState("Bengaluru Urban");

  const [targetYear, setTargetYear] =
    useState(
      new Date().getFullYear() + 1,
    );

  const [districts, setDistricts] =
    useState<DistrictOption[]>([]);

  const [forecast, setForecast] =
    useState<any>(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");


  useEffect(() => {
    void loadDistricts();
  }, []);


  async function loadDistricts() {
    setError("");

    try {
      const result =
        await getForecastDistricts(
          stateName,
        );

      const normalized =
        normalizeDistricts(result);

      setDistricts(normalized);

      if (normalized.length) {
        setDistrictName(
          normalized[0].district,
        );
      }

    } catch (requestError: unknown) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to load districts.",
      );
    }
  }


  async function runForecast() {
    if (!stateName || !districtName) {
      setError(
        "Select a state and district.",
      );
      return;
    }

    setLoading(true);
    setError("");

    try {
      const result =
        await getDistrictForecast(
          stateName,
          districtName,
          targetYear,
        );

      setForecast(result);

    } catch (requestError: unknown) {
      setForecast(null);

      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to generate forecast.",
      );

    } finally {
      setLoading(false);
    }
  }


  const historicalTrend = useMemo(
    () =>
      normalizeTrend(
        forecast?.historical_trend
        || forecast?.history
        || forecast?.trend,
      ),
    [forecast],
  );


  const predictedCategories = useMemo(
    () =>
      normalizeCategories(
        forecast?.predicted_categories
        || forecast?.crime_categories
        || forecast?.category_forecast,
      ),
    [forecast],
  );


  const riskLevel =
    forecast?.risk_level
    || forecast?.prediction?.risk_level
    || "Not available";

  const predictedCases =
    Number(
      forecast?.predicted_cases
      || forecast?.forecast_cases
      || forecast?.prediction?.predicted_cases
      || 0,
    );

  const confidence =
    Number(
      forecast?.confidence
      || forecast?.confidence_score
      || forecast?.prediction?.confidence
      || 0,
    );


  return (
    <section className="forecast-page">

      <div className="forecast-header">

        <div>
          <span>
            Machine-learning crime forecasting
          </span>

          <h2>
            District Crime Forecasting
          </h2>

          <p>
            Analyse historical patterns and estimate
            future crime volume, risk and category
            distribution for a selected district.
          </p>
        </div>

      </div>


      <div className="forecast-filter-card">

        <div>
          <label>
            State
          </label>

          <input
            value={stateName}
            onChange={(event) =>
              setStateName(
                event.target.value,
              )
            }
          />
        </div>


        <div>
          <label>
            District
          </label>

          <select
            value={districtName}
            onChange={(event) =>
              setDistrictName(
                event.target.value,
              )
            }
          >
            {districts.length ? (
              districts.map((item) => (
                <option
                  key={`${item.state}-${item.district}`}
                  value={item.district}
                >
                  {item.district}
                </option>
              ))
            ) : (
              <option value={districtName}>
                {districtName}
              </option>
            )}
          </select>
        </div>


        <div>
          <label>
            Forecast Year
          </label>

          <input
            type="number"
            min="2000"
            max="2100"
            value={targetYear}
            onChange={(event) =>
              setTargetYear(
                Number(
                  event.target.value,
                ),
              )
            }
          />
        </div>


        <button
          type="button"
          onClick={() =>
            void runForecast()
          }
          disabled={loading}
        >
          {loading
            ? "Forecasting..."
            : "Generate Forecast"}
        </button>


        <button
          type="button"
          className="forecast-refresh"
          onClick={() =>
            void loadDistricts()
          }
        >
          <RefreshCw size={17} />
          Reload Districts
        </button>

      </div>


      {error && (
        <div className="forecast-error">
          {error}
        </div>
      )}


      <section className="forecast-kpi-grid">

        <ForecastCard
          icon={<CalendarDays size={21} />}
          label="Forecast Year"
          value={String(targetYear)}
          hint="Prediction period"
        />

        <ForecastCard
          icon={<TrendingUp size={21} />}
          label="Predicted Cases"
          value={
            predictedCases
              ? predictedCases.toLocaleString()
              : "—"
          }
          hint="Estimated crime volume"
        />

        <ForecastCard
          icon={<AlertTriangle size={21} />}
          label="Risk Level"
          value={String(riskLevel)}
          hint="District risk classification"
        />

        <ForecastCard
          icon={<Sparkles size={21} />}
          label="Model Confidence"
          value={
            confidence
              ? `${confidence.toFixed(1)}%`
              : "—"
          }
          hint="Forecast confidence"
        />

      </section>


      <section className="forecast-main-grid">

        <article className="forecast-card">

          <div className="forecast-card-header">
            <div>
              <span>
                Historical behaviour
              </span>

              <h3>
                Crime Trend
              </h3>
            </div>
          </div>


          <div className="forecast-chart">

            {historicalTrend.length ? (
              <ResponsiveContainer
                width="100%"
                height="100%"
              >
                <LineChart
                  data={historicalTrend}
                  margin={{
                    top: 10,
                    right: 20,
                    left: 10,
                    bottom: 10,
                  }}
                >
                  <CartesianGrid
                    strokeDasharray="3 3"
                    stroke="#20364f"
                  />

                  <XAxis
                    dataKey="year"
                    stroke="#7890a8"
                    tick={{
                      fontSize: 11,
                    }}
                  />

                  <YAxis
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

                  <Line
                    type="monotone"
                    dataKey="cases"
                    stroke="#7448ff"
                    strokeWidth={3}
                    dot={{
                      r: 3,
                    }}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <div className="forecast-empty">
                Run a forecast to view the historical trend.
              </div>
            )}

          </div>

        </article>


        <article className="forecast-card">

          <div className="forecast-card-header">
            <div>
              <span>
                Predicted distribution
              </span>

              <h3>
                Crime Categories
              </h3>
            </div>
          </div>


          <div className="forecast-chart">

            {predictedCategories.length ? (
              <ResponsiveContainer
                width="100%"
                height="100%"
              >
                <BarChart
                  data={predictedCategories}
                  layout="vertical"
                  margin={{
                    top: 10,
                    right: 20,
                    left: 35,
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
                    width={110}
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
                    fill="#397ed4"
                    radius={[0, 8, 8, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="forecast-empty">
                Run a forecast to view category predictions.
              </div>
            )}

          </div>

        </article>

      </section>


      <section className="forecast-card forecast-summary-card">

        <div className="forecast-card-header">
          <div>
            <span>
              AI interpretation
            </span>

            <h3>
              Forecast Summary
            </h3>
          </div>
        </div>


        <div className="forecast-summary-content">

          <div>
            <span>
              Selected District
            </span>

            <strong>
              {districtName}, {stateName}
            </strong>
          </div>

          <div>
            <span>
              Predicted Cases
            </span>

            <strong>
              {predictedCases
                ? predictedCases.toLocaleString()
                : "Not available"}
            </strong>
          </div>

          <div>
            <span>
              Risk Assessment
            </span>

            <strong>
              {String(riskLevel)}
            </strong>
          </div>

          <div>
            <span>
              Recommendation
            </span>

            <strong>
              {forecast?.recommendation
                || forecast?.summary
                || "Generate a forecast to receive a recommendation."}
            </strong>
          </div>

        </div>

      </section>

    </section>
  );
}


function ForecastCard({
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
    <article className="forecast-kpi-card">

      <div className="forecast-kpi-icon">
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


function normalizeDistricts(
  raw: any,
): DistrictOption[] {
  const items =
    raw?.districts
    || raw?.data
    || raw
    || [];

  if (!Array.isArray(items)) {
    return [];
  }

  return items.map(
    (
      item: any,
    ) => ({
      state:
        item?.state
        || item?.state_name
        || "Karnataka",
      district:
        item?.district
        || item?.district_name
        || String(item),
    }),
  );
}


function normalizeTrend(
  raw: any,
) {
  if (!Array.isArray(raw)) {
    return [];
  }

  return raw.map(
    (
      item: any,
      index: number,
    ) => ({
      year:
        item?.year
        || item?.label
        || index + 1,
      cases: Number(
        item?.cases
        || item?.count
        || item?.value
        || 0,
      ),
    }),
  );
}


function normalizeCategories(
  raw: any,
) {
  if (!Array.isArray(raw)) {
    return [];
  }

  return raw
    .map(
      (
        item: any,
      ) => ({
        name:
          item?.name
          || item?.crime_type
          || item?.category
          || "Unknown",
        count: Number(
          item?.count
          || item?.cases
          || item?.value
          || 0,
        ),
      }),
    )
    .filter(
      (
        item: any,
      ) => item.count > 0,
    )
    .slice(0, 10);
}