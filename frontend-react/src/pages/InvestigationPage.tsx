import "../styles/investigation-v2.css";

import {
  AlertTriangle,
  Bot,
  Car,
  Clock3,
  Download,
  Eye,
  FileText,
  Phone,
  Search,
  ShieldAlert,
  UserRound,
  WalletCards,
} from "lucide-react";

import {
  useEffect,
  useMemo,
  useState,
} from "react";

import {
  askCrimora,
  getInvestigation,
  getInvestigationReportUrl,
  getRiskAlert,
} from "../services/api";


type TabName =
  | "overview"
  | "victims"
  | "vehicles"
  | "cctv"
  | "transactions"
  | "cdr"
  | "timeline";


const tabItems: Array<{
  id: TabName;
  label: string;
}> = [
  { id: "overview", label: "Overview" },
  { id: "victims", label: "Victims" },
  { id: "vehicles", label: "Vehicles" },
  { id: "cctv", label: "CCTV" },
  { id: "transactions", label: "Transactions" },
  { id: "cdr", label: "CDR" },
  { id: "timeline", label: "Timeline" },
];


export default function InvestigationPage() {
  const defaultFir =
    sessionStorage.getItem("selected-fir")
    || "IND-CRIME-0000103";

  const sessionId = useMemo(
    () => `investigation-${Date.now()}`,
    [],
  );

  const [firNumber, setFirNumber] =
    useState(defaultFir);

  const [investigation, setInvestigation] =
    useState<any>(null);

  const [riskAlert, setRiskAlert] =
    useState<any>(null);

  const [activeTab, setActiveTab] =
    useState<TabName>("overview");

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const [aiQuestion, setAiQuestion] =
    useState("");

  const [aiAnswer, setAiAnswer] =
    useState("");

  const [aiLoading, setAiLoading] =
    useState(false);


  const summary =
    investigation?.summary || {};


  useEffect(() => {
    void loadCase();
  }, []);


  async function loadCase() {
    const normalizedFir =
      firNumber.trim().toUpperCase();

    if (!normalizedFir) {
      setError(
        "Enter a valid FIR number.",
      );
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [
        investigationResult,
        riskResult,
      ] = await Promise.all([
        getInvestigation(normalizedFir),
        getRiskAlert(normalizedFir)
          .catch(() => null),
      ]);

      setInvestigation(
        investigationResult,
      );

      setRiskAlert(
        riskResult,
      );

      setFirNumber(
        normalizedFir,
      );

      sessionStorage.setItem(
        "selected-fir",
        normalizedFir,
      );

      setActiveTab("overview");

    } catch (requestError: unknown) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : "Unable to load investigation.";

      setInvestigation(null);
      setRiskAlert(null);
      setError(message);

    } finally {
      setLoading(false);
    }
  }


  async function askCaseAssistant(
    questionOverride?: string,
  ) {
    const question = (
      questionOverride || aiQuestion
    ).trim();

    if (!question || aiLoading) {
      return;
    }

    setAiLoading(true);
    setAiAnswer("");

    try {
      const response = await askCrimora({
        question:
          `${question}\nFIR: ${firNumber}`,
        language: "en",
        session_id: sessionId,
      });

      setAiAnswer(
        response?.answer
        || "No answer was returned.",
      );

      setAiQuestion("");

    } catch (requestError: unknown) {
      setAiAnswer(
        requestError instanceof Error
          ? requestError.message
          : "Unable to connect to Crimora AI.",
      );

    } finally {
      setAiLoading(false);
    }
  }


  function downloadReport() {
    window.open(
      getInvestigationReportUrl(
        firNumber.trim().toUpperCase(),
      ),
      "_blank",
      "noopener,noreferrer",
    );
  }


  return (
    <section className="investigation-v2-page">

      <div className="investigation-v2-heading">
        <div>
          <span>
            Unified investigation workspace
          </span>

          <h2>
            FIR Intelligence Command View
          </h2>

          <p>
            Review linked case records, evidence,
            risk intelligence and AI recommendations
            from one operational workspace.
          </p>
        </div>
      </div>


      <div className="investigation-v2-toolbar">

        <div className="investigation-v2-search">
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
                void loadCase();
              }
            }}
            placeholder="Enter FIR number"
          />
        </div>

        <button
          type="button"
          className="investigation-v2-load"
          onClick={() =>
            void loadCase()
          }
          disabled={loading}
        >
          {loading
            ? "Loading..."
            : "Load Case"}
        </button>

        <button
          type="button"
          className="investigation-v2-report"
          onClick={downloadReport}
          disabled={!investigation}
        >
          <Download size={18} />
          Download PDF
        </button>

      </div>


      {error && (
        <div className="investigation-v2-error">
          {error}
        </div>
      )}


      {investigation && (
        <>

          <section className="investigation-v2-hero">

            <div>
              <span>
                Active Investigation
              </span>

              <h3>
                {investigation.fir_number
                  || firNumber}
              </h3>

              <p>
                Complete linked intelligence retrieved
                from the Crimora operational database.
              </p>
            </div>

            <div
              className={`investigation-v2-risk ${
                String(
                  riskAlert?.alert_level
                  || "low",
                ).toLowerCase()
              }`}
            >
              <ShieldAlert size={22} />

              <div>
                <span>Risk Level</span>
                <strong>
                  {riskAlert?.alert_level
                    || "Low"}
                </strong>
              </div>

              <div>
                <span>Risk Score</span>
                <strong>
                  {riskAlert?.risk_score
                    ?? 0}
                  /100
                </strong>
              </div>
            </div>

          </section>


          <section className="investigation-v2-summary">

            <SummaryCard
              icon={<UserRound size={18} />}
              label="Victims"
              value={summary.victims}
            />

            <SummaryCard
              icon={<Clock3 size={18} />}
              label="Timeline Events"
              value={summary.timeline_events}
            />

            <SummaryCard
              icon={<Car size={18} />}
              label="Vehicles"
              value={summary.vehicles}
            />

            <SummaryCard
              icon={<Eye size={18} />}
              label="CCTV Records"
              value={summary.cctv_records}
            />

            <SummaryCard
              icon={<WalletCards size={18} />}
              label="Transactions"
              value={summary.transactions}
            />

            <SummaryCard
              icon={<Phone size={18} />}
              label="Call Records"
              value={summary.call_records}
            />

          </section>


          <div className="investigation-v2-layout">

            <aside className="investigation-v2-left">

              <div className="investigation-v2-tabs">
                {tabItems.map((tab) => (
                  <button
                    key={tab.id}
                    type="button"
                    className={
                      activeTab === tab.id
                        ? "active"
                        : ""
                    }
                    onClick={() =>
                      setActiveTab(tab.id)
                    }
                  >
                    {tab.label}
                  </button>
                ))}
              </div>


              <div className="investigation-v2-content">

                {activeTab === "overview" && (
                  <OverviewPanel
                    investigation={investigation}
                    riskAlert={riskAlert}
                  />
                )}

                {activeTab === "victims" && (
                  <CardGrid
                    records={
                      investigation.victims || []
                    }
                    emptyMessage="No victim records found."
                    renderRecord={(victim) => (
                      <EntityCard
                        key={victim.victim_id}
                        icon={<UserRound size={19} />}
                        title={
                          victim.identity_protected
                            ? "Protected Identity"
                            : victim.victim_name
                        }
                        rows={[
                          ["Victim ID", victim.victim_id],
                          ["Age", victim.age],
                          ["Gender", victim.gender],
                          ["Injury", victim.injury_level],
                          ["Status", victim.victim_status],
                        ]}
                      />
                    )}
                  />
                )}

                {activeTab === "vehicles" && (
                  <CardGrid
                    records={
                      investigation.vehicles || []
                    }
                    emptyMessage="No vehicle records found."
                    renderRecord={(vehicle) => (
                      <EntityCard
                        key={vehicle.vehicle_id}
                        icon={<Car size={19} />}
                        title={
                          vehicle.registration_number
                        }
                        rows={[
                          ["Vehicle", `${value(vehicle.manufacturer)} ${value(vehicle.model)}`],
                          ["Owner", vehicle.owner_name],
                          ["Colour", vehicle.color],
                          ["Status", vehicle.vehicle_status],
                          ["Involvement", vehicle.involvement_type],
                        ]}
                      />
                    )}
                  />
                )}

                {activeTab === "cctv" && (
                  <CardGrid
                    records={
                      investigation.cctv || []
                    }
                    emptyMessage="No CCTV records found."
                    renderRecord={(record) => (
                      <EntityCard
                        key={record.cctv_id}
                        icon={<Eye size={19} />}
                        title={record.cctv_id}
                        rows={[
                          ["Location", record.camera_location],
                          ["Captured", record.captured_at],
                          ["Detection", record.detection_type],
                          ["Confidence", record.confidence_score],
                          ["Status", record.evidence_status],
                        ]}
                      />
                    )}
                  />
                )}

                {activeTab === "transactions" && (
                  <SimpleTable
                    records={
                      investigation.transactions || []
                    }
                    columns={[
                      ["transaction_id", "Transaction ID"],
                      ["transaction_time", "Time"],
                      ["sender_name", "Sender"],
                      ["receiver_name", "Receiver"],
                      ["amount", "Amount"],
                      ["risk_level", "Risk"],
                      ["is_suspicious", "Suspicious"],
                    ]}
                    emptyMessage="No transactions found."
                  />
                )}

                {activeTab === "cdr" && (
                  <SimpleTable
                    records={
                      investigation
                        .call_detail_records
                      || []
                    }
                    columns={[
                      ["call_id", "Call ID"],
                      ["call_time", "Time"],
                      ["caller_number", "Caller"],
                      ["receiver_number", "Receiver"],
                      ["duration_seconds", "Duration"],
                      ["tower_location", "Tower"],
                      ["risk_level", "Risk"],
                    ]}
                    emptyMessage="No CDR records found."
                  />
                )}

                {activeTab === "timeline" && (
                  <Timeline
                    records={
                      investigation.timeline || []
                    }
                  />
                )}

              </div>

            </aside>


            <aside className="investigation-v2-ai">

              <div className="investigation-v2-ai-header">

                <div className="investigation-v2-ai-icon">
                  <Bot size={20} />
                </div>

                <div>
                  <strong>
                    Crimora Case Assistant
                  </strong>

                  <span>
                    FIR-aware investigation support
                  </span>
                </div>
              </div>


              <div className="investigation-v2-ai-actions">

                {[
                  "Summarize this FIR",
                  "List the strongest evidence",
                  "Explain the risk score",
                  "Suggest next investigation steps",
                ].map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() =>
                      void askCaseAssistant(prompt)
                    }
                  >
                    {prompt}
                  </button>
                ))}

              </div>


              <div className="investigation-v2-ai-answer">

                {aiLoading
                  ? "Analysing this investigation..."
                  : aiAnswer
                    || "Select a suggested action or ask a case-specific question."}

              </div>


              <div className="investigation-v2-ai-composer">

                <textarea
                  value={aiQuestion}
                  onChange={(event) =>
                    setAiQuestion(
                      event.target.value,
                    )
                  }
                  placeholder="Ask about this FIR..."
                  disabled={aiLoading}
                />

                <button
                  type="button"
                  onClick={() =>
                    void askCaseAssistant()
                  }
                  disabled={aiLoading}
                >
                  Ask AI
                </button>

              </div>

            </aside>

          </div>

        </>
      )}


      {!investigation && !loading && (
        <div className="investigation-v2-empty">

          <FileText size={42} />

          <h3>
            No investigation loaded
          </h3>

          <p>
            Enter a valid FIR number to begin.
          </p>

        </div>
      )}

    </section>
  );
}


function SummaryCard({
  icon,
  label,
  value: count,
}: {
  icon: React.ReactNode;
  label: string;
  value: number | undefined;
}) {
  return (
    <article className="investigation-v2-summary-card">

      <div>
        {icon}
      </div>

      <span>
        {label}
      </span>

      <strong>
        {count ?? 0}
      </strong>

    </article>
  );
}


function OverviewPanel({
  investigation,
  riskAlert,
}: {
  investigation: any;
  riskAlert: any;
}) {
  return (
    <div className="investigation-v2-overview">

      <article className="investigation-v2-panel">

        <div className="investigation-v2-panel-heading">
          <span>
            Preventive intelligence
          </span>

          <h3>
            Risk Indicators
          </h3>
        </div>


        <div
          className={`investigation-v2-risk-box ${
            String(
              riskAlert?.alert_level
              || "low",
            ).toLowerCase()
          }`}
        >

          <strong>
            {riskAlert?.alert_level
              || "Low"}
            {" "}
            Alert
          </strong>

          <p>
            Risk score:
            {" "}
            {riskAlert?.risk_score
              ?? 0}
            /100
          </p>

          <ul>
            {(
              riskAlert?.alert_reasons
              || ["No risk reasons available."]
            ).map(
              (
                item: string,
              ) => (
                <li key={item}>
                  {item}
                </li>
              ),
            )}
          </ul>

        </div>

      </article>


      <article className="investigation-v2-panel">

        <div className="investigation-v2-panel-heading">
          <span>
            Recommended response
          </span>

          <h3>
            Preventive Actions
          </h3>
        </div>


        <div className="investigation-v2-actions">

          {(
            riskAlert?.recommended_actions
            || ["Continue standard monitoring."]
          ).map(
            (
              action: string,
            ) => (
              <div key={action}>
                <AlertTriangle size={16} />
                {action}
              </div>
            ),
          )}

        </div>

      </article>


      <article className="investigation-v2-panel investigation-v2-panel-wide">

        <div className="investigation-v2-panel-heading">
          <span>
            Case progression
          </span>

          <h3>
            Latest Timeline
          </h3>
        </div>

        <Timeline
          records={
            (
              investigation.timeline || []
            ).slice(0, 6)
          }
        />

      </article>

    </div>
  );
}


function CardGrid({
  records,
  renderRecord,
  emptyMessage,
}: {
  records: any[];
  renderRecord: (record: any) => React.ReactNode;
  emptyMessage: string;
}) {
  if (!records.length) {
    return (
      <div className="investigation-v2-no-data">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="investigation-v2-card-grid">
      {records.map(renderRecord)}
    </div>
  );
}


function EntityCard({
  icon,
  title,
  rows,
}: {
  icon: React.ReactNode;
  title: string;
  rows: Array<[string, unknown]>;
}) {
  return (
    <article className="investigation-v2-entity-card">

      <div className="investigation-v2-entity-icon">
        {icon}
      </div>

      <h3>
        {value(title)}
      </h3>

      {rows.map(([label, item]) => (
        <p key={label}>
          <span>
            {label}
          </span>

          <strong>
            {value(item)}
          </strong>
        </p>
      ))}

    </article>
  );
}


function Timeline({
  records,
}: {
  records: any[];
}) {
  if (!records.length) {
    return (
      <div className="investigation-v2-no-data">
        No timeline records found.
      </div>
    );
  }

  return (
    <div className="investigation-v2-timeline">

      {records.map((item) => (
        <div
          key={
            item.timeline_id
            || `${item.event_name}-${item.sequence_number}`
          }
          className="investigation-v2-timeline-item"
        >

          <div>
            <span />
          </div>

          <section>
            <h4>
              {value(item.event_name)}
            </h4>

            <p>
              {value(item.event_date)}
              {" · "}
              {value(item.event_status)}
            </p>

            <small>
              Officer:
              {" "}
              {value(item.assigned_officer)}
            </small>
          </section>

        </div>
      ))}

    </div>
  );
}


function SimpleTable({
  records,
  columns,
  emptyMessage,
}: {
  records: any[];
  columns: Array<[string, string]>;
  emptyMessage: string;
}) {
  if (!records.length) {
    return (
      <div className="investigation-v2-no-data">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="investigation-v2-table-wrap">

      <table className="investigation-v2-table">

        <thead>
          <tr>
            {columns.map(
              (
                [key, label],
              ) => (
                <th key={key}>
                  {label}
                </th>
              ),
            )}
          </tr>
        </thead>

        <tbody>
          {records.map(
            (
              record,
              index,
            ) => (
              <tr
                key={
                  record.id
                  || record.transaction_id
                  || record.call_id
                  || index
                }
              >
                {columns.map(
                  (
                    [key],
                  ) => (
                    <td key={key}>
                      {value(record[key])}
                    </td>
                  ),
                )}
              </tr>
            ),
          )}
        </tbody>

      </table>

    </div>
  );
}


function value(
  item: unknown,
) {
  if (
    item === null
    || item === undefined
    || item === ""
  ) {
    return "Not available";
  }

  if (typeof item === "boolean") {
    return item
      ? "Yes"
      : "No";
  }

  return String(item);
}