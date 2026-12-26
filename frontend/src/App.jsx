import { useEffect, useState } from "react";
import DataExplorer from "./DataExplorer";
import IncidentInvestigation from "./IncidentInvestigation";
import ModelPerformance from "./ModelPerformance";
import {
  ResponsiveContainer,
  PieChart,
  Pie,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from "recharts";

const API_URL = "http://127.0.0.1:8000";

const sourceNames = {
  primary_logistics: "Dynamic Supply Chain",
  dataco_order_items: "DataCo Supply Chain",
  truck_mobility: "DT-CARGO",
  cold_chain_readings: "Cold Chain",
  dpf_observations: "DPF Operational Data",
};

function App() {
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/summary`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to retrieve dashboard data");
        }
        return response.json();
      })
      .then(setSummary)
      .catch((err) => setError(err.message));
  }, []);

  const highRisk = summary?.risk_distribution.find(
    (item) => item.risk_classification === "High Risk"
  )?.records ?? 0;

  const lateDeliveries = summary?.delivery_distribution.find(
    (item) => item.late_delivery_risk === 1
  )?.records ?? 0;

  const formatNumber = (number) =>
    number.toLocaleString("en-US");
const riskColors = {
  "High Risk": "#dc2626",
  "Moderate Risk": "#d97706",
  "Low Risk": "#16a34a",
};

const riskChartData = (summary?.risk_distribution ?? []).map(
  (item) => ({
    name: item.risk_classification,
    value: item.records,
    fill: riskColors[item.risk_classification] ?? "#64748b",
  })
);

const deliveryChartData = (summary?.delivery_distribution ?? []).map(
  (item) => ({
    name: item.late_delivery_risk === 1 ? "Late" : "Non-late",
    records: item.records,
    fill: item.late_delivery_risk === 1 ? "#dc2626" : "#16a34a",
  })
);
  return (
    <div className="app-layout">

      {/* Sidebar navigation */}
      <aside className="sidebar">

        <div className="brand">
          <h2>Logistics Risk</h2>
          <p>Monitoring System</p>
        </div>

       <nav>
  <a href="#overview">Overview</a>
  <a href="#charts">Risk Analytics</a>
  <a href="#sources">Data Sources</a>
  <a href="#quality">Data Quality</a>
  <a href="#explorer">Dataset Explorer</a>
  <a href="#investigation">Incident Investigation</a>
  <a href="#performance">Model Performance</a>
</nav>

        <div className="sidebar-footer">
          Historical Decision Support
        </div>

      </aside>

      {/* Main dashboard */}
      <main className="main-content">

        <header className="topbar">
          <div>
            <h1>Risk Monitoring Dashboard</h1>
            <p>Historical logistics analysis and incident investigation</p>
          </div>

          <span className={`status ${summary ? "online" : error ? "offline" : ""}`}>
            {summary
              ? "Backend connected"
              : error
                ? "Connection unavailable"
                : "Connecting"}
          </span>
        </header>

        {error && (
          <div className="error-message">
            <p>{error}</p>
            <button onClick={() => window.location.reload()}>
              Retry
            </button>
          </div>
        )}

        {!summary && !error && (
          <p>Loading logistics data...</p>
        )}

        {summary && (
          <>

            {/* Summary statistics */}
            <section id="overview" className="kpi-grid">

              <div className="kpi-card">
                <p>Total Observations</p>
                <h2>{formatNumber(summary.total_records)}</h2>
                <span>Across all independent sources</span>
              </div>

              <div className="kpi-card">
                <p>Data Sources</p>
                <h2>{summary.total_sources}</h2>
                <span>Integrated datasets</span>
              </div>

              <div className="kpi-card">
                <p>Historical High Risk</p>
                <h2 className="danger">
                  {formatNumber(highRisk)}
                </h2>
                <span>Primary logistics records</span>
              </div>

              <div className="kpi-card">
                <p>Historical Late Deliveries</p>
                <h2 className="warning">
                  {formatNumber(lateDeliveries)}
                </h2>
                <span>DataCo order items</span>
              </div>

            </section>
{/* Interactive charts */}
<section id="charts" className="charts-grid">

  <div className="panel">

    <h2>Logistics Risk Distribution</h2>

    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie
          data={riskChartData}
          dataKey="value"
          nameKey="name"
          innerRadius={55}
          outerRadius={90}
          paddingAngle={3}
        />
        <Tooltip />
        <Legend />
      </PieChart>
    </ResponsiveContainer>

  </div>

  <div className="panel">

    <h2>Historical Delivery Outcomes</h2>

    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={deliveryChartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="name" />
        <YAxis
          tickFormatter={(value) => `${value / 1000}k`}
        />
        <Tooltip />
        <Bar
          dataKey="records"
          name="Order items"
          radius={[6, 6, 0, 0]}
        />
      </BarChart>
    </ResponsiveContainer>

  </div>

</section>
            {/* Dataset information */}
            <section id="sources" className="panel">

              <h2>Integrated Data Sources</h2>

              <table>
                <thead>
                  <tr>
                    <th>Dataset</th>
                    <th>Total Records</th>
                  </tr>
                </thead>

                <tbody>
                  {Object.entries(summary.source_counts).map(
                    ([source, count]) => (
                      <tr key={source}>
                        <td>{sourceNames[source] ?? source}</td>
                        <td>{formatNumber(count)}</td>
                      </tr>
                    )
                  )}
                </tbody>

              </table>

            </section>
<DataExplorer
  apiUrl={API_URL}
  datacoTotal={
    summary.delivery_distribution.reduce(
      (total, item) => total + item.records,
      0
    )
  }
/>
<IncidentInvestigation apiUrl={API_URL} />
<ModelPerformance apiUrl={API_URL} />
            {/* Data quality */}
            <section id="quality" className="panel">

              <h2>Data Quality Summary</h2>

              <div className="quality-grid">

                <div>
                  <p>Validated Truck Tracks</p>
                  <h2>
                    {formatNumber(summary.valid_truck_tracks)}
                  </h2>
                </div>

                <div>
                  <p>Eligible Delivery Records</p>
                  <h2>
                    {formatNumber(
                      summary.delivery_distribution.reduce(
                        (total, item) => total + item.records,
                        0
                      )
                    )}
                  </h2>
                </div>

              </div>

              <p className="muted">
                Historical datasets are analyzed independently.
                Cross-source vehicle and shipment identities
                are not assumed.
              </p>

            </section>

          </>
        )}

      </main>
    </div>
  );
}

export default App;