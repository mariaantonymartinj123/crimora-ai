import "../styles/reports.css";

import {
  Download,
  FileText,
  RefreshCw,
  Search,
  ShieldCheck,
} from "lucide-react";

import {
  useMemo,
  useState,
} from "react";

import {
  getInvestigationReportUrl,
} from "../services/api";


type ReportType =
  | "investigation"
  | "fir-summary"
  | "court-ready"
  | "officer-brief";


const reportOptions: Array<{
  id: ReportType;
  title: string;
  description: string;
}> = [
  {
    id: "investigation",
    title: "Investigation Report",
    description:
      "Complete linked FIR intelligence with victims, evidence, timeline, vehicles, transactions and risk alerts.",
  },
  {
    id: "fir-summary",
    title: "FIR Summary",
    description:
      "Concise operational summary for quick review and briefing.",
  },
  {
    id: "court-ready",
    title: "Court-Ready Report",
    description:
      "Structured evidence-focused report for legal and prosecution review.",
  },
  {
    id: "officer-brief",
    title: "Officer Brief",
    description:
      "Short field briefing with risk indicators and recommended next actions.",
  },
];


export default function ReportsPage() {
  const defaultFir =
    sessionStorage.getItem("selected-fir")
    || "IND-CRIME-0000103";

  const [firNumber, setFirNumber] =
    useState(defaultFir);

  const [reportType, setReportType] =
    useState<ReportType>("investigation");

  const [status, setStatus] =
    useState("Ready");

  const [error, setError] =
    useState("");


  const selectedReport = useMemo(
    () =>
      reportOptions.find(
        (item) =>
          item.id === reportType,
      ) || reportOptions[0],
    [reportType],
  );


  function downloadReport() {
    const normalizedFir =
      firNumber.trim().toUpperCase();

    if (!normalizedFir) {
      setError(
        "Enter a valid FIR number.",
      );
      return;
    }

    setError("");
    setStatus("Generating...");

    sessionStorage.setItem(
      "selected-fir",
      normalizedFir,
    );

    window.open(
      getInvestigationReportUrl(
        normalizedFir,
      ),
      "_blank",
      "noopener,noreferrer",
    );

    setTimeout(() => {
      setStatus("Ready");
    }, 800);
  }


  function clearReport() {
    setFirNumber(
      "IND-CRIME-0000103",
    );
    setReportType("investigation");
    setError("");
    setStatus("Ready");
  }


  return (
    <section className="reports-page">

      <div className="reports-header">

        <div>
          <span>
            AI-assisted report generation
          </span>

          <h2>
            Investigation Reports
          </h2>

          <p>
            Generate professional FIR and
            investigation reports directly from
            linked Crimora intelligence records.
          </p>
        </div>


        <button
          type="button"
          onClick={clearReport}
        >
          <RefreshCw size={17} />
          Reset
        </button>

      </div>


      <div className="reports-toolbar">

        <div className="reports-search">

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
                downloadReport();
              }
            }}
            placeholder="Enter FIR number"
          />

        </div>


        <button
          type="button"
          onClick={downloadReport}
        >
          <Download size={18} />
          Generate PDF
        </button>

      </div>


      {error && (
        <div className="reports-error">
          {error}
        </div>
      )}


      <div className="reports-workspace">

        <aside className="reports-type-panel">

          <div className="reports-panel-header">

            <span>
              Report format
            </span>

            <h3>
              Select Report Type
            </h3>

          </div>


          <div className="reports-type-list">

            {reportOptions.map((option) => (
              <button
                key={option.id}
                type="button"
                className={
                  reportType === option.id
                    ? "active"
                    : ""
                }
                onClick={() =>
                  setReportType(option.id)
                }
              >

                <FileText size={19} />

                <div>
                  <strong>
                    {option.title}
                  </strong>

                  <span>
                    {option.description}
                  </span>
                </div>

              </button>
            ))}

          </div>

        </aside>


        <article className="reports-preview-card">

          <div className="reports-preview-topbar">

            <div>
              <span>
                Live preview
              </span>

              <h3>
                {selectedReport.title}
              </h3>
            </div>


            <div className="reports-status">

              <span />

              {status}

            </div>

          </div>


          <div className="reports-document-preview">

            <div className="reports-document-header">

              <div className="reports-emblem">
                KSP
              </div>

              <div>
                <span>
                  Karnataka State Police
                </span>

                <h2>
                  Crimora AI
                </h2>

                <p>
                  Crime Intelligence Platform
                </p>
              </div>

            </div>


            <div className="reports-document-title">

              <span>
                Official Intelligence Report
              </span>

              <h1>
                {selectedReport.title}
              </h1>

              <p>
                FIR:
                {" "}
                {firNumber.trim().toUpperCase()}
              </p>

            </div>


            <div className="reports-document-grid">

              <ReportBlock
                title="Case Summary"
                text={
                  "Linked FIR intelligence will be retrieved from the Crimora backend and formatted into the generated PDF."
                }
              />

              <ReportBlock
                title="Risk Intelligence"
                text={
                  "The report includes alert level, risk score, suspicious transactions, CCTV verification and preventive actions."
                }
              />

              <ReportBlock
                title="Evidence and Timeline"
                text={
                  "Victims, vehicles, CCTV records, call records, financial transactions and investigation events are included."
                }
              />

              <ReportBlock
                title="Officer Recommendations"
                text={
                  "AI-assisted recommendations and next investigation steps are added where available."
                }
              />

            </div>


            <div className="reports-document-footer">

              <ShieldCheck size={17} />

              Generated from authorized
              Crimora operational records.

            </div>

          </div>


          <div className="reports-preview-actions">

            <div>
              <span>
                Selected FIR
              </span>

              <strong>
                {firNumber.trim().toUpperCase()}
              </strong>
            </div>


            <button
              type="button"
              onClick={downloadReport}
            >
              <Download size={18} />
              Download PDF
            </button>

          </div>

        </article>

      </div>

    </section>
  );
}


function ReportBlock({
  title,
  text,
}: {
  title: string;
  text: string;
}) {
  return (
    <section className="reports-document-block">

      <h3>
        {title}
      </h3>

      <p>
        {text}
      </p>

    </section>
  );
}