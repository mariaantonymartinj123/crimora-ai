import "../styles/settings.css";

import {
  Bot,
  Database,
  Globe2,
  LockKeyhole,
  RefreshCw,
  Server,
  ShieldCheck,
  UserRound,
} from "lucide-react";

import {
  useEffect,
  useState,
} from "react";

import {
  getSystemHealth,
} from "../services/api";

import {
  useAuth,
} from "../context/AuthContext";


type HealthState = {
  status?: string;
  database?: string;
  ai_service?: string;
  analytics_service?: string;
  hotspot_service?: string;
  network_service?: string;
  forecast_service?: string;
};


export default function SettingsPage() {
  const {
    officerName,
  } = useAuth();

  const [health, setHealth] =
    useState<HealthState | null>(null);

  const [language, setLanguage] =
    useState(
      localStorage.getItem(
        "crimora-language",
      ) || "English",
    );

  const [compactMode, setCompactMode] =
    useState(
      localStorage.getItem(
        "crimora-compact-mode",
      ) === "true",
    );

  const [voiceEnabled, setVoiceEnabled] =
    useState(
      localStorage.getItem(
        "crimora-voice-enabled",
      ) !== "false",
    );

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [saved, setSaved] =
    useState(false);


  useEffect(() => {
    void loadHealth();
  }, []);


  async function loadHealth() {
    setLoading(true);
    setError("");

    try {
      const result =
        await getSystemHealth();

      setHealth(result);

    } catch (requestError: unknown) {
      setHealth(null);

      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to load system health.",
      );

    } finally {
      setLoading(false);
    }
  }


  function savePreferences() {
    localStorage.setItem(
      "crimora-language",
      language,
    );

    localStorage.setItem(
      "crimora-compact-mode",
      String(compactMode),
    );

    localStorage.setItem(
      "crimora-voice-enabled",
      String(voiceEnabled),
    );

    setSaved(true);

    setTimeout(() => {
      setSaved(false);
    }, 1800);
  }


  return (
    <section className="settings-page">

      <div className="settings-header">

        <div>
          <span>
            System administration
          </span>

          <h2>
            Settings and System Health
          </h2>

          <p>
            Review officer access, connected
            services, AI availability and local
            interface preferences.
          </p>
        </div>


        <button
          type="button"
          onClick={() =>
            void loadHealth()
          }
          disabled={loading}
        >
          <RefreshCw size={17} />
          Refresh Status
        </button>

      </div>


      {error && (
        <div className="settings-error">
          {error}
        </div>
      )}


      <div className="settings-main-grid">

        <section className="settings-column">

          <article className="settings-card">

            <div className="settings-card-header">

              <div className="settings-card-icon">
                <UserRound size={20} />
              </div>

              <div>
                <span>
                  Authorized account
                </span>

                <h3>
                  Officer Profile
                </h3>
              </div>

            </div>


            <div className="settings-profile">

              <div className="settings-profile-avatar">
                <UserRound size={28} />
              </div>

              <div>
                <strong>
                  {officerName}
                </strong>

                <span>
                  KSP Intelligence Unit
                </span>

                <small>
                  Role: Administrator
                </small>
              </div>

            </div>


            <div className="settings-info-grid">

              <InfoRow
                label="Access Level"
                value="Full Command Access"
              />

              <InfoRow
                label="Session"
                value="Secure Local Session"
              />

              <InfoRow
                label="Authentication"
                value="Password Protected"
              />

              <InfoRow
                label="Audit Status"
                value="Enabled"
              />

            </div>

          </article>


          <article className="settings-card">

            <div className="settings-card-header">

              <div className="settings-card-icon">
                <Globe2 size={20} />
              </div>

              <div>
                <span>
                  Local interface
                </span>

                <h3>
                  Preferences
                </h3>
              </div>

            </div>


            <label className="settings-field">

              <span>
                Default Language
              </span>

              <select
                value={language}
                onChange={(event) =>
                  setLanguage(
                    event.target.value,
                  )
                }
              >
                <option value="English">
                  English
                </option>

                <option value="Kannada">
                  Kannada
                </option>
              </select>

            </label>


            <ToggleRow
              label="Compact dashboard mode"
              description="Reduce card spacing for smaller screens."
              checked={compactMode}
              onChange={setCompactMode}
            />


            <ToggleRow
              label="Voice interaction"
              description="Enable browser voice input in the AI Assistant."
              checked={voiceEnabled}
              onChange={setVoiceEnabled}
            />


            <button
              type="button"
              className="settings-save-button"
              onClick={savePreferences}
            >
              {saved
                ? "Preferences Saved"
                : "Save Preferences"}
            </button>

          </article>

        </section>


        <section className="settings-column">

          <article className="settings-card">

            <div className="settings-card-header">

              <div className="settings-card-icon">
                <Server size={20} />
              </div>

              <div>
                <span>
                  Connected infrastructure
                </span>

                <h3>
                  System Health
                </h3>
              </div>

            </div>


            <div className="settings-health-list">

              <HealthRow
                icon={<Server size={18} />}
                label="FastAPI Backend"
                value={
                  health?.status
                  || "Unavailable"
                }
              />

              <HealthRow
                icon={<Database size={18} />}
                label="Database"
                value={
                  health?.database
                  || "Unknown"
                }
              />

              <HealthRow
                icon={<Bot size={18} />}
                label="AI Service"
                value={
                  health?.ai_service
                  || "Unknown"
                }
              />

              <HealthRow
                icon={<ShieldCheck size={18} />}
                label="Analytics Service"
                value={
                  health?.analytics_service
                  || "Unknown"
                }
              />

              <HealthRow
                icon={<ShieldCheck size={18} />}
                label="Network Service"
                value={
                  health?.network_service
                  || "Unknown"
                }
              />

              <HealthRow
                icon={<ShieldCheck size={18} />}
                label="Forecast Service"
                value={
                  health?.forecast_service
                  || "Unknown"
                }
              />

            </div>

          </article>


          <article className="settings-card">

            <div className="settings-card-header">

              <div className="settings-card-icon">
                <LockKeyhole size={20} />
              </div>

              <div>
                <span>
                  Security controls
                </span>

                <h3>
                  Platform Security
                </h3>
              </div>

            </div>


            <div className="settings-security-list">

              <SecurityRow
                title="Protected routes"
                description="All operational pages require authenticated access."
              />

              <SecurityRow
                title="Local session storage"
                description="The active FIR and interface preferences stay on this device."
              />

              <SecurityRow
                title="Authorized use only"
                description="Current deployment supports one administrator account."
              />

              <SecurityRow
                title="Backend validation"
                description="Operational data is retrieved from approved FastAPI endpoints."
              />

            </div>

          </article>

        </section>

      </div>

    </section>
  );
}


function InfoRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="settings-info-row">

      <span>
        {label}
      </span>

      <strong>
        {value}
      </strong>

    </div>
  );
}


function ToggleRow({
  label,
  description,
  checked,
  onChange,
}: {
  label: string;
  description: string;
  checked: boolean;
  onChange: (
    value: boolean,
  ) => void;
}) {
  return (
    <div className="settings-toggle-row">

      <div>
        <strong>
          {label}
        </strong>

        <span>
          {description}
        </span>
      </div>


      <button
        type="button"
        className={
          checked
            ? "settings-toggle active"
            : "settings-toggle"
        }
        onClick={() =>
          onChange(!checked)
        }
      >
        <span />
      </button>

    </div>
  );
}


function HealthRow({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
}) {
  const normalized =
    value.toLowerCase();

  const online =
    normalized.includes("healthy")
    || normalized.includes("connected")
    || normalized.includes("available")
    || normalized.includes("configured")
    || normalized.includes("success");

  return (
    <div className="settings-health-row">

      <div className="settings-health-icon">
        {icon}
      </div>

      <div>
        <strong>
          {label}
        </strong>

        <span>
          {value}
        </span>
      </div>


      <div
        className={
          online
            ? "settings-health-dot online"
            : "settings-health-dot offline"
        }
      />

    </div>
  );
}


function SecurityRow({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="settings-security-row">

      <ShieldCheck size={18} />

      <div>
        <strong>
          {title}
        </strong>

        <span>
          {description}
        </span>
      </div>

    </div>
  );
}