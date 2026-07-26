import axios from "axios";


const configuredApiBaseUrl = String(
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
).trim().replace(/\/+$/, "");

export const API_BASE_URL = configuredApiBaseUrl;

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
  headers: {
    "Content-Type": "application/json",
  },
});


api.interceptors.response.use(
  (response) => response,
  (error) => {
    const networkUnavailable =
      !error?.response
      || error?.code === "ERR_NETWORK"
      || error?.code === "ECONNABORTED";

    const status = error?.response?.status;
    const proxyUnavailable = status === 502 || status === 503 || status === 504;

    const message = networkUnavailable || proxyUnavailable
      ? "Crimora backend is offline. Start FastAPI on http://127.0.0.1:8000, confirm /health opens, and retry."
      : error?.response?.data?.detail
        || error?.response?.data?.message
        || `Backend request failed with status ${status ?? "unknown"}.`;

    return Promise.reject(
      new Error(message),
    );
  },
);


/* =========================================================
   TYPES
========================================================= */

export type AnalyticsItem = {
  name: string;
  count: number;
};


export type AnalyticsSummary = {
  total_crimes: number;
  open_cases: number;
  closed_cases: number;
  closure_rate: number;
  top_crime_types?: AnalyticsItem[];
  top_districts?: AnalyticsItem[];
};


export type ChatPayload = {
  question: string;
  language: "en" | "kn";
  session_id: string;
};


/* =========================================================
   SYSTEM
========================================================= */

export async function getSystemHealth() {
  const response = await api.get(
    "/health",
  );

  return response.data;
}


/* =========================================================
   CRIME RECORDS
========================================================= */

export async function getAllCrimes(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/crimes/",
    {
      params,
    },
  );

  return response.data;
}


export async function getCrime(
  crimeId: number | string,
) {
  const response = await api.get(
    `/api/crimes/${encodeURIComponent(
      String(crimeId),
    )}`,
  );

  return response.data;
}


/* =========================================================
   CHAT
========================================================= */

export async function askCrimora(
  payload: ChatPayload,
) {
  const response = await api.post(
    "/api/chat/ask",
    payload,
  );

  return response.data;
}


export async function getChatHistory(
  sessionId: string,
) {
  const response = await api.get(
    `/api/chat/history/${encodeURIComponent(
      sessionId,
    )}`,
  );

  return response.data;
}


export async function clearChatHistory(
  sessionId: string,
) {
  const response = await api.delete(
    `/api/chat/history/${encodeURIComponent(
      sessionId,
    )}`,
  );

  return response.data;
}


export async function getChatHealth() {
  const response = await api.get(
    "/api/chat/health",
  );

  return response.data;
}


/* =========================================================
   ANALYTICS
========================================================= */

export async function getAnalyticsSummary() {
  const response =
    await api.get<AnalyticsSummary>(
      "/api/analytics/summary",
    );

  return response.data;
}


export async function getCrimeTypeStatistics() {
  const response = await api.get(
    "/api/analytics/crime-types",
  );

  return response.data;
}


export async function getDistrictStatistics() {
  const response = await api.get(
    "/api/analytics/districts",
  );

  return response.data;
}


export async function getStatusStatistics() {
  const response = await api.get(
    "/api/analytics/status",
  );

  return response.data;
}


/* =========================================================
   HOTSPOTS
========================================================= */

export async function getHotspots(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/hotspots/",
    {
      params,
    },
  );

  return response.data;
}


/* =========================================================
   NETWORKS
========================================================= */

export async function getGlobalNetwork(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/network/",
    {
      params,
    },
  );

  return response.data;
}


export async function getNetwork(
  firNumber: string,
) {
  const response = await api.get(
    `/api/network/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


/* =========================================================
   FORECASTING
========================================================= */

export async function getForecastSummary(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/forecast/summary",
    {
      params,
    },
  );

  return response.data;
}


export async function getForecastFilters() {
  const response = await api.get(
    "/api/forecast/filters",
  );

  return response.data;
}


export async function getForecastDistricts(
  state?: string,
) {
  const response = await api.get(
    "/api/forecast/districts",
    {
      params: state
        ? {
            state,
          }
        : undefined,
    },
  );

  return response.data;
}


export async function getDistrictForecast(
  state: string,
  district: string,
  targetYear: number,
) {
  const response = await api.get(
    "/api/forecast/district",
    {
      params: {
        state,
        district,
        target_year: targetYear,
      },
    },
  );

  return response.data;
}


/* =========================================================
   REPORTS
========================================================= */

export function getCaseReportUrl(
  crimeId: number | string,
) {
  return `/api/reports/case/${encodeURIComponent(
    String(crimeId),
  )}`;
}


export function getAnalyticsReportUrl() {
  return "/api/reports/analytics";
}


export function getForecastReportUrl(
  params?: Record<string, string | number>,
) {
  const query = params
    ? new URLSearchParams(
        Object.entries(params).map(
          ([key, value]) => [
            key,
            String(value),
          ],
        ),
      ).toString()
    : "";

  return query
    ? `/api/reports/forecast?${query}`
    : "/api/reports/forecast";
}


export function getInvestigationReportUrl(
  firNumber: string,
) {
  return `/api/reports/investigation/${encodeURIComponent(
    firNumber,
  )}`;
}


/* =========================================================
   CRIMINAL HISTORY
========================================================= */

export async function searchCriminalHistory(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/criminal-history/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getCriminalHistorySummary() {
  const response = await api.get(
    "/api/criminal-history/summary",
  );

  return response.data;
}


export async function getRepeatOffenders(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/criminal-history/repeat-offenders",
    {
      params,
    },
  );

  return response.data;
}


export async function getOffenderProfile(
  criminalId: string,
) {
  const response = await api.get(
    `/api/criminal-history/offender/${encodeURIComponent(
      criminalId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   VICTIMS
========================================================= */

export async function getVictimSummary() {
  const response = await api.get(
    "/api/victims/summary",
  );

  return response.data;
}


export async function searchVictims(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/victims/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getRepeatVictims(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/victims/repeat-victims",
    {
      params,
    },
  );

  return response.data;
}


export async function getVictimsByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/victims/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getVictimProfile(
  victimId: string,
) {
  const response = await api.get(
    `/api/victims/${encodeURIComponent(
      victimId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   TIMELINE
========================================================= */

export async function getTimelineSummary() {
  const response = await api.get(
    "/api/timeline/summary",
  );

  return response.data;
}


export async function searchTimeline(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/timeline/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getPendingCases(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/timeline/pending-cases",
    {
      params,
    },
  );

  return response.data;
}


export async function getTimelineByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/timeline/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getTimelineEvent(
  timelineId: string,
) {
  const response = await api.get(
    `/api/timeline/event/${encodeURIComponent(
      timelineId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   VEHICLES
========================================================= */

export async function getVehicleSummary() {
  const response = await api.get(
    "/api/vehicles/summary",
  );

  return response.data;
}


export async function searchVehicles(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/vehicles/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getVehiclesByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/vehicles/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getVehicleByRegistration(
  registrationNumber: string,
) {
  const response = await api.get(
    `/api/vehicles/registration/${encodeURIComponent(
      registrationNumber,
    )}`,
  );

  return response.data;
}


export async function getVehicleProfile(
  vehicleId: string,
) {
  const response = await api.get(
    `/api/vehicles/${encodeURIComponent(
      vehicleId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   CCTV
========================================================= */

export async function getCctvSummary() {
  const response = await api.get(
    "/api/cctv/summary",
  );

  return response.data;
}


export async function getCctvByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/cctv/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function searchCctv(
  keyword: string,
) {
  const response = await api.get(
    `/api/cctv/search/${encodeURIComponent(
      keyword,
    )}`,
  );

  return response.data;
}


export async function getCctvById(
  cctvId: string,
) {
  const response = await api.get(
    `/api/cctv/${encodeURIComponent(
      cctvId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   TRANSACTIONS
========================================================= */

export async function getTransactionSummary() {
  const response = await api.get(
    "/api/transactions/summary",
  );

  return response.data;
}


export async function searchTransactions(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/transactions/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getSuspiciousTransactions(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/transactions/suspicious",
    {
      params,
    },
  );

  return response.data;
}


export async function getTransactionsByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/transactions/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getTransactionProfile(
  transactionId: string,
) {
  const response = await api.get(
    `/api/transactions/${encodeURIComponent(
      transactionId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   CDR
========================================================= */

export async function getCdrSummary() {
  const response = await api.get(
    "/api/cdr/summary",
  );

  return response.data;
}


export async function searchCdr(
  params: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/cdr/search",
    {
      params,
    },
  );

  return response.data;
}


export async function getSuspiciousCalls(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/cdr/suspicious",
    {
      params,
    },
  );

  return response.data;
}


export async function getFrequentContactLinks(
  params?: Record<string, unknown>,
) {
  const response = await api.get(
    "/api/cdr/frequent-links",
    {
      params,
    },
  );

  return response.data;
}


export async function getCdrByFir(
  firNumber: string,
) {
  const response = await api.get(
    `/api/cdr/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getCdrProfile(
  callId: string,
) {
  const response = await api.get(
    `/api/cdr/${encodeURIComponent(
      callId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   UNIFIED INVESTIGATION
========================================================= */

export async function getInvestigation(
  firNumber: string,
) {
  const response = await api.get(
    `/api/investigation/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


/* =========================================================
   BEHAVIORAL PROFILE
========================================================= */

export async function getBehavioralProfile(
  criminalId: string,
) {
  const response = await api.get(
    `/api/behavioral-profile/${encodeURIComponent(
      criminalId,
    )}`,
  );

  return response.data;
}


/* =========================================================
   RISK ALERTS
========================================================= */

export async function getRiskAlert(
  firNumber: string,
) {
  const response = await api.get(
    `/api/risk-alerts/fir/${encodeURIComponent(
      firNumber,
    )}`,
  );

  return response.data;
}


export async function getRiskAlerts(
  firNumber = "IND-CRIME-0000103",
) {
  const response = await getRiskAlert(
    firNumber,
  );

  return {
    alerts: [
      response,
    ],
  };
}