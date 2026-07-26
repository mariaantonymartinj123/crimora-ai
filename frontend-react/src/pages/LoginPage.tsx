import {
  BadgeCheck,
  Eye,
  EyeOff,
  Fingerprint,
  LockKeyhole,
  Network,
  Radar,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

import {
  type FormEvent,
  useState,
} from "react";

import {
  Navigate,
  useNavigate,
} from "react-router-dom";

import {
  useAuth,
} from "../context/AuthContext";

export default function LoginPage() {
  const { isAuthenticated, login } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("Crimora@2026");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  if (isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setLoading(true);

    window.setTimeout(() => {
      const valid = login(username, password);
      setLoading(false);

      if (!valid) {
        setError("Invalid officer credentials. Use the authorized demo login shown below.");
        return;
      }

      navigate("/");
    }, 520);
  }

  return (
    <main className="login-screen live-login-screen">
      <section className="login-showcase live-login-showcase">
        <div className="login-overlay" />
        <div className="login-scan-line" />

        <div className="login-brand">
          <img src="/crimora-mark.svg" alt="Crimora AI" className="login-logo" />
          <div>
            <span>Karnataka State Police</span>
            <h1>CRIMORA AI</h1>
            <p>Crime Intelligence Platform</p>
          </div>
        </div>

        <div className="login-showcase-content">
          <span className="login-kicker"><Sparkles size={14} /> AI-POWERED PUBLIC SAFETY</span>
          <h2>
            Intelligence that turns
            <br />
            evidence into action.
          </h2>
          <p>
            Search FIR records, uncover hidden criminal relationships, monitor hotspots,
            analyse risk and support investigations from one secure operational workspace.
          </p>

          <div className="login-live-metrics">
            <article>
              <strong>31</strong>
              <span>District intelligence feeds</span>
            </article>
            <article>
              <strong>24/7</strong>
              <span>Operational monitoring</span>
            </article>
            <article>
              <strong>AI + ML</strong>
              <span>Grounded decision support</span>
            </article>
          </div>

          <div className="login-features">
            <div><Radar size={19} /><span><strong>Hotspot intelligence</strong>Live geographic risk signals</span></div>
            <div><Network size={19} /><span><strong>Relationship discovery</strong>Suspects, FIRs and evidence links</span></div>
            <div><ShieldCheck size={19} /><span><strong>Secure access</strong>Authorized officers and audit trails</span></div>
          </div>
        </div>

        <div className="login-network-status">
          <span><i /> SECURE GOVERNMENT NETWORK</span>
          <span>256-BIT ENCRYPTED SESSION</span>
        </div>
      </section>

      <section className="login-form-section live-login-form-section">
        <form className="login-form-card live-login-card" onSubmit={handleSubmit}>
          <div className="login-mobile-brand">
            <img src="/crimora-mark.svg" alt="" />
            <strong>CRIMORA AI</strong>
          </div>

          <div className="login-lock-icon"><Fingerprint size={26} /></div>
          <span className="form-kicker">AUTHORIZED PERSONNEL</span>
          <h2>Secure officer sign in</h2>
          <p>Enter your approved credentials to open the Crimora command center.</p>

          <label>
            Officer username
            <div className="login-input">
              <Fingerprint size={18} />
              <input
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                placeholder="Enter officer username"
                autoComplete="username"
                required
              />
            </div>
          </label>

          <label>
            Secure password
            <div className="login-input">
              <LockKeyhole size={18} />
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter password"
                autoComplete="current-password"
                required
              />
              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword((value) => !value)}
                aria-label="Toggle password visibility"
              >
                {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
              </button>
            </div>
          </label>

          {error && <div className="login-error">{error}</div>}

          <button className="login-submit-button" type="submit" disabled={loading}>
            {loading ? "Authenticating secure session..." : "Enter Command Center"}
          </button>

          <div className="login-demo-access">
            <BadgeCheck size={17} />
            <div>
              <strong>Demo access ready</strong>
              <span>Username: admin&nbsp;&nbsp;•&nbsp;&nbsp;Password: Crimora@2026</span>
            </div>
          </div>

          <div className="login-security-message">
            <ShieldCheck size={17} />
            <span>
              Access is monitored and logged. Unauthorized use may result in disciplinary
              and legal action.
            </span>
          </div>
        </form>
      </section>
    </main>
  );
}
