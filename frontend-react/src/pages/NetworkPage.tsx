import "../styles/network.css";

import {
  GitBranch,
  RefreshCw,
  Search,
  ShieldAlert,
  UsersRound,
} from "lucide-react";

import {
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import ForceGraph2D from "react-force-graph-2d";

import {
  getNetwork,
} from "../services/api";


type GraphNode = {
  id: string;
  label: string;
  type: string;
  risk?: string;
  raw?: any;
};

type GraphLink = {
  source: string;
  target: string;
  relationship?: string;
  raw?: any;
};


export default function NetworkPage() {
  const defaultFir =
    sessionStorage.getItem("selected-fir")
    || "IND-CRIME-0000103";

  const [firNumber, setFirNumber] =
    useState(defaultFir);

  const [network, setNetwork] =
    useState<any>(null);

  const [selectedNode, setSelectedNode] =
    useState<GraphNode | null>(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  const graphRef = useRef<any>(null);


  useEffect(() => {
    void loadNetwork();
  }, []);


  async function loadNetwork() {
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
    setSelectedNode(null);

    try {
      const result =
        await getNetwork(
          normalizedFir,
        );

      setNetwork(result);

      setFirNumber(
        normalizedFir,
      );

      sessionStorage.setItem(
        "selected-fir",
        normalizedFir,
      );

      setTimeout(() => {
        graphRef.current?.zoomToFit(
          500,
          60,
        );
      }, 300);

    } catch (requestError: unknown) {
      setNetwork(null);

      setError(
        requestError instanceof Error
          ? requestError.message
          : "Unable to load criminal network.",
      );

    } finally {
      setLoading(false);
    }
  }


  const graphData = useMemo(
    () => normalizeNetwork(network),
    [network],
  );


  const summary = useMemo(
    () => {
      const offenders =
        graphData.nodes.filter(
          (node) =>
            node.type === "offender"
            || node.type === "accused",
        );

      const highRisk =
        offenders.filter(
          (node) =>
            String(node.risk)
              .toLowerCase()
              .includes("high")
            || String(node.risk)
              .toLowerCase()
              .includes("critical"),
        );

      return {
        nodes: graphData.nodes.length,
        links: graphData.links.length,
        offenders: offenders.length,
        highRisk: highRisk.length,
      };
    },
    [graphData],
  );


  return (
    <section className="network-page">

      <div className="network-header">

        <div>
          <span>
            Relationship intelligence
          </span>

          <h2>
            Criminal Network Analysis
          </h2>

          <p>
            Explore connections between FIRs,
            accused persons, victims, vehicles,
            locations, phone records and evidence.
          </p>
        </div>

      </div>


      <div className="network-toolbar">

        <div className="network-search">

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
                void loadNetwork();
              }
            }}
            placeholder="Enter FIR number"
          />

        </div>


        <button
          type="button"
          onClick={() =>
            void loadNetwork()
          }
          disabled={loading}
        >
          {loading
            ? "Loading..."
            : "Load Network"}
        </button>


        <button
          type="button"
          className="network-refresh"
          onClick={() =>
            graphRef.current?.zoomToFit(
              500,
              60,
            )
          }
          disabled={
            !graphData.nodes.length
          }
        >
          <RefreshCw size={17} />
          Fit Graph
        </button>

      </div>


      {error && (
        <div className="network-error">
          {error}
        </div>
      )}


      <section className="network-summary-grid">

        <SummaryCard
          icon={<GitBranch size={20} />}
          label="Total Nodes"
          value={summary.nodes}
        />

        <SummaryCard
          icon={<GitBranch size={20} />}
          label="Total Links"
          value={summary.links}
        />

        <SummaryCard
          icon={<UsersRound size={20} />}
          label="Linked Offenders"
          value={summary.offenders}
        />

        <SummaryCard
          icon={<ShieldAlert size={20} />}
          label="High-Risk Nodes"
          value={summary.highRisk}
        />

      </section>


      <div className="network-workspace">

        <article className="network-graph-card">

          <div className="network-card-header">

            <div>
              <span>
                FIR relationship graph
              </span>

              <h3>
                {firNumber}
              </h3>
            </div>


            <div className="network-legend">

              <Legend
                label="FIR"
                className="fir"
              />

              <Legend
                label="Offender"
                className="offender"
              />

              <Legend
                label="Victim"
                className="victim"
              />

              <Legend
                label="Evidence"
                className="evidence"
              />

            </div>

          </div>


          <div className="network-graph-canvas">

            {graphData.nodes.length ? (
              <ForceGraph2D
                ref={graphRef}
                graphData={graphData}
                backgroundColor="#081522"
                nodeLabel={(node: any) =>
                  `${node.label} (${node.type})`
                }
                nodeRelSize={6}
                linkColor={() =>
                  "#3a5573"
                }
                linkWidth={1.2}
                linkDirectionalParticles={2}
                linkDirectionalParticleWidth={2}
                cooldownTicks={120}
                onEngineStop={() =>
                  graphRef.current?.zoomToFit(
                    500,
                    60,
                  )
                }
                onNodeClick={(node: any) =>
                  setSelectedNode(
                    node as GraphNode,
                  )
                }
                nodeCanvasObject={(
                  node: any,
                  context,
                  globalScale,
                ) => {
                  drawNode(
                    node,
                    context,
                    globalScale,
                  );
                }}
              />
            ) : (
              <div className="network-empty">

                <GitBranch size={42} />

                <h3>
                  No network loaded
                </h3>

                <p>
                  Enter a linked FIR number to
                  explore its relationship graph.
                </p>

              </div>
            )}

          </div>

        </article>


        <aside className="network-detail-panel">

          <div className="network-detail-header">

            <div className="network-detail-icon">
              <GitBranch size={20} />
            </div>

            <div>
              <strong>
                Node Intelligence
              </strong>

              <span>
                Select a node from the graph
              </span>
            </div>

          </div>


          {selectedNode ? (
            <div className="network-node-details">

              <div className="network-node-badge">
                {selectedNode.type}
              </div>

              <h3>
                {selectedNode.label}
              </h3>

              <DetailRow
                label="Node ID"
                value={selectedNode.id}
              />

              <DetailRow
                label="Type"
                value={selectedNode.type}
              />

              <DetailRow
                label="Risk"
                value={
                  selectedNode.risk
                  || "Not available"
                }
              />


              {selectedNode.raw
                && Object.entries(
                  selectedNode.raw,
                )
                  .filter(
                    ([key]) =>
                      ![
                        "id",
                        "label",
                        "type",
                        "risk",
                      ].includes(key),
                  )
                  .slice(0, 8)
                  .map(
                    (
                      [key, value],
                    ) => (
                      <DetailRow
                        key={key}
                        label={formatLabel(key)}
                        value={formatValue(value)}
                      />
                    ),
                  )}

            </div>
          ) : (
            <div className="network-detail-empty">

              <GitBranch size={34} />

              <p>
                Click any node to inspect its
                linked intelligence.
              </p>

            </div>
          )}

        </aside>

      </div>

    </section>
  );
}


function SummaryCard({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode;
  label: string;
  value: number;
}) {
  return (
    <article className="network-summary-card">

      <div>
        {icon}
      </div>

      <span>
        {label}
      </span>

      <strong>
        {value}
      </strong>

    </article>
  );
}


function Legend({
  label,
  className,
}: {
  label: string;
  className: string;
}) {
  return (
    <div>
      <span
        className={
          `network-legend-dot ${className}`
        }
      />

      {label}
    </div>
  );
}


function DetailRow({
  label,
  value,
}: {
  label: string;
  value: string;
}) {
  return (
    <div className="network-detail-row">

      <span>
        {label}
      </span>

      <strong>
        {value}
      </strong>

    </div>
  );
}


function normalizeNetwork(
  raw: any,
): {
  nodes: GraphNode[];
  links: GraphLink[];
} {
  if (!raw) {
    return {
      nodes: [],
      links: [],
    };
  }

  const rawNodes =
    raw.nodes
    || raw.network?.nodes
    || raw.graph?.nodes
    || [];

  const rawLinks =
    raw.links
    || raw.edges
    || raw.network?.links
    || raw.network?.edges
    || raw.graph?.links
    || raw.graph?.edges
    || [];

  const nodes: GraphNode[] =
    Array.isArray(rawNodes)
      ? rawNodes.map(
          (
            node: any,
            index: number,
          ) => ({
            id: String(
              node.id
              || node.node_id
              || node.name
              || `node-${index}`,
            ),
            label: String(
              node.label
              || node.name
              || node.title
              || node.id
              || `Node ${index + 1}`,
            ),
            type: normalizeType(
              node.type
              || node.category
              || node.group
              || "other",
            ),
            risk:
              node.risk
              || node.risk_level
              || node.alert_level,
            raw: node,
          }),
        )
      : [];

  const links: GraphLink[] =
    Array.isArray(rawLinks)
      ? rawLinks
          .map(
            (
              link: any,
            ) => ({
              source: String(
                link.source
                || link.from
                || link.source_id
                || "",
              ),
              target: String(
                link.target
                || link.to
                || link.target_id
                || "",
              ),
              relationship:
                link.relationship
                || link.type
                || link.label,
              raw: link,
            }),
          )
          .filter(
            (link) =>
              link.source
              && link.target,
          )
      : [];

  return {
    nodes,
    links,
  };
}


function normalizeType(
  value: unknown,
) {
  const text =
    String(value || "other")
      .toLowerCase();

  if (
    text.includes("fir")
    || text.includes("case")
  ) {
    return "fir";
  }

  if (
    text.includes("offender")
    || text.includes("accused")
    || text.includes("suspect")
  ) {
    return "offender";
  }

  if (
    text.includes("victim")
  ) {
    return "victim";
  }

  if (
    text.includes("evidence")
    || text.includes("cctv")
    || text.includes("vehicle")
    || text.includes("phone")
    || text.includes("transaction")
  ) {
    return "evidence";
  }

  return text;
}


function drawNode(
  node: any,
  context: CanvasRenderingContext2D,
  globalScale: number,
) {
  const label =
    node.label || node.id;

  const fontSize =
    12 / globalScale;

  const radius =
    node.type === "fir"
      ? 8
      : 6;

  context.beginPath();

  context.arc(
    node.x,
    node.y,
    radius,
    0,
    2 * Math.PI,
  );

  context.fillStyle =
    nodeColor(node.type);

  context.fill();

  context.strokeStyle =
    "rgba(255,255,255,0.55)";

  context.lineWidth =
    1 / globalScale;

  context.stroke();

  context.font =
    `${fontSize}px Inter`;

  context.textAlign = "center";
  context.textBaseline = "top";

  context.fillStyle = "#dce6f0";

  context.fillText(
    label,
    node.x,
    node.y + radius + 3,
  );
}


function nodeColor(
  type: string,
) {
  switch (type) {
    case "fir":
      return "#397ed4";
    case "offender":
      return "#f05d69";
    case "victim":
      return "#e4b53d";
    case "evidence":
      return "#21c58c";
    default:
      return "#9d7bff";
  }
}


function formatLabel(
  value: string,
) {
  return value
    .replace(/_/g, " ")
    .replace(
      /\b\w/g,
      (character) =>
        character.toUpperCase(),
    );
}


function formatValue(
  value: unknown,
) {
  if (
    value === null
    || value === undefined
    || value === ""
  ) {
    return "Not available";
  }

  if (
    typeof value === "object"
  ) {
    return JSON.stringify(value);
  }

  return String(value);
}