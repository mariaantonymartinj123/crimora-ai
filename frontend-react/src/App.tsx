import {
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";

import {
  AuthProvider,
  useAuth,
} from "./context/AuthContext";

import DashboardPage from "./pages/DashboardPage";
import InvestigationPage from "./pages/InvestigationPage";
import LoginPage from "./pages/LoginPage";
import AssistantPage from "./pages/AssistantPage";
import AnalyticsPage from "./pages/AnalyticsPage";
import NetworkPage from "./pages/NetworkPage";
import ForecastPage from "./pages/ForecastPage";
import ReportsPage from "./pages/ReportsPage";
import AlertsPage from "./pages/AlertsPage";
import SettingsPage from "./pages/SettingsPage";

function ProtectedApp() {
  const {
    isAuthenticated,
  } = useAuth();

  if (!isAuthenticated) {
    return (
      <Navigate
        to="/login"
        replace
      />
    );
  }

  return (
    <AppLayout>
      <Routes>

        <Route
          path="/"
          element={
            <DashboardPage />
          }
        />

        <Route
          path="/investigation"
          element={
            <InvestigationPage />
          }
        />

        <Route
           path="/assistant"
           element={<AssistantPage />}
        />

        <Route
           path="/analytics"
           element={
             <AnalyticsPage />
            }
        />

        <Route
           path="/network"
           element={
            <NetworkPage />
          }
        />

        <Route
           path="/forecast"
           element={
            <ForecastPage />
           }
        />

        <Route
           path="/reports"
           element={
             <ReportsPage />
            }
        />

        <Route
           path="/alerts"
           element={
             <AlertsPage />
          }
        />

        <Route
           path="/settings"
           element={
            <SettingsPage />
          }
        />

        <Route
          path="*"
          element={
            <Navigate
              to="/"
              replace
            />
          }
        />

      </Routes>
    </AppLayout>
  );
}


export default function App() {
  return (
    <AuthProvider>
      <Routes>

        <Route
          path="/login"
          element={
            <LoginPage />
          }
        />

        <Route
          path="/*"
          element={
            <ProtectedApp />
          }
        />

      </Routes>
    </AuthProvider>
  );
}
