import { useEffect, useState } from "react";

function ModelPerformance({ apiUrl }) {

  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {

    fetch(`${apiUrl}/model/performance`)
      .then((response) => {

        if (!response.ok) {
          throw new Error("Unable to load model performance");
        }

        return response.json();

      })
      .then(setData)
      .catch((err) => setError(err.message));

  }, [apiUrl]);

  const percent = (value) =>
    `${(value * 100).toFixed(2)}%`;

  const test = data?.test_metrics;
  const matrix = data?.confusion_matrix;

  return (
    <section id="performance" className="panel">

      <h2>Machine Learning Performance</h2>

      <p className="muted">
        Historical delivery-delay classification
        and independent model evaluation.
      </p>

      {error && (
        <p className="danger">{error}</p>
      )}

      {!data && !error && (
        <p>Loading model performance...</p>
      )}

      {data && (
        <>

          <p>
            <strong>Selected Model:</strong>{" "}
            {data.selected_model}
          </p>

          <p>
            <strong>Independent Test Records:</strong>{" "}
            {test.test_records.toLocaleString("en-US")}
          </p>

          <div className="kpi-grid">

            <div className="kpi-card">
              <p>Test Accuracy</p>
              <h2>{percent(test.accuracy)}</h2>
            </div>

            <div className="kpi-card">
              <p>Precision</p>
              <h2>{percent(test.precision)}</h2>
            </div>

            <div className="kpi-card">
              <p>Recall</p>
              <h2>{percent(test.recall)}</h2>
            </div>

            <div className="kpi-card">
              <p>F1 Score</p>
              <h2>{percent(test.f1)}</h2>
            </div>

            <div className="kpi-card">
              <p>ROC-AUC</p>
              <h2>{test.roc_auc.toFixed(4)}</h2>
            </div>

            <div className="kpi-card">
              <p>Balanced Accuracy</p>
              <h2>{percent(test.balanced_accuracy)}</h2>
            </div>

          </div>

          <h3>Validation Model Comparison</h3>

          <div className="table-scroll">

            <table>
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Accuracy</th>
                  <th>Precision</th>
                  <th>Recall</th>
                  <th>F1 Score</th>
                  <th>ROC-AUC</th>
                </tr>
              </thead>

              <tbody>
                {data.validation_metrics.map((model) => (
                  <tr key={model.model}>
                    <td>{model.model}</td>
                    <td>{percent(model.accuracy)}</td>
                    <td>{percent(model.precision)}</td>
                    <td>{percent(model.recall)}</td>
                    <td>{percent(model.f1)}</td>
                    <td>{model.roc_auc.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>

          </div>

          <h3>Independent Test Confusion Matrix</h3>

          <div className="table-scroll">

            <table>
              <thead>
                <tr>
                  <th>Actual Outcome</th>
                  <th>Predicted Non-Late</th>
                  <th>Predicted Late</th>
                </tr>
              </thead>

              <tbody>
                <tr>
                  <th>Non-Late</th>
                  <td className="matrix-correct">
                    {matrix.true_negative}
                  </td>
                  <td className="matrix-incorrect">
                    {matrix.false_positive}
                  </td>
                </tr>

                <tr>
                  <th>Late</th>
                  <td className="matrix-incorrect">
                    {matrix.false_negative}
                  </td>
                  <td className="matrix-correct">
                    {matrix.true_positive}
                  </td>
                </tr>
              </tbody>
            </table>

          </div>

          <p>
            <strong>Baseline Accuracy:</strong>{" "}
            {percent(data.baseline_accuracy)}
          </p>

          <p className="muted">
            The model supports historical delivery-risk
            assessment. Its predictions remain imperfect,
            and the evaluation does not establish live
            operational performance.
          </p>

        </>
      )}

    </section>
  );
}

export default ModelPerformance;