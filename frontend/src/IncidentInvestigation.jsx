import { useState } from "react";

function IncidentInvestigation({ apiUrl }) {

  const [orderItemId, setOrderItemId] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Request an investigation from FastAPI
  async function investigate(event) {

    event.preventDefault();

    setError("");
    setResult(null);

    const id = Number(orderItemId);

    if (!Number.isSafeInteger(id) || id < 1) {
      setError("Enter a valid positive order-item ID.");
      return;
    }

    setLoading(true);

    try {

      const response = await fetch(
        `${apiUrl}/investigate/dataco/${id}`
      );

      if (!response.ok) {

        if (response.status === 404) {
          throw new Error("Eligible order item not found.");
        }

        throw new Error("Investigation request failed.");
      }

      const data = await response.json();

      setResult(data);

    } catch (err) {

      setError(err.message);

    } finally {

      setLoading(false);

    }

  }

  const record = result?.observed_record;
  const prediction = result?.model_prediction;

  return (
    <section id="investigation" className="panel">

      <h2>Incident Investigation</h2>

      <p className="muted">
        Investigate historical DataCo delivery records
        using database evidence and ML predictions.
      </p>

      <form
        className="investigation-form"
        onSubmit={investigate}
      >

        <label htmlFor="order-item-id">
          Order Item ID
        </label>

        <input
          id="order-item-id"
          type="number"
          min="1"
          step="1"
          required
          placeholder="Enter order-item ID"
          value={orderItemId}
          onChange={(event) =>
            setOrderItemId(event.target.value)
          }
        />

        <button
          type="submit"
          disabled={loading}
        >
          {loading ? "Investigating..." : "Investigate"}
        </button>

      </form>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {result && (
        <div className="investigation-result">

          <div className="evidence-card">

            <h3>Observed Evidence</h3>

            <p><strong>Source:</strong> {result.source}</p>

            <p><strong>Order ID:</strong> {record.order_id}</p>

            <p>
              <strong>Order Item ID:</strong>{" "}
              {record.order_item_id}
            </p>

            <p>
              <strong>Order Date:</strong>{" "}
              {record.order_datetime}
            </p>

            <p>
              <strong>Country:</strong>{" "}
              {record.order_country}
            </p>

            <p>
              <strong>Shipping Mode:</strong>{" "}
              {record.shipping_mode}
            </p>

            <p>
              <strong>Scheduled Shipping:</strong>{" "}
              {record.days_for_shipment_scheduled} days
            </p>

            <p>
              <strong>Actual Shipping:</strong>{" "}
              {record.days_for_shipping_real} days
            </p>

            <p>
              <strong>Delivery Status:</strong>{" "}
              {record.delivery_status}
            </p>

            <p>
              <strong>Shipping Deviation:</strong>{" "}
              {result.shipping_deviation_days} days
            </p>

          </div>

          <div className="evidence-card">

            <h3>Machine Learning Assessment</h3>

            <p><strong>Model:</strong> {prediction.model}</p>

            <p>Estimated Delay Probability</p>

            <h2>
              {(prediction.predicted_delay_probability * 100)
                .toFixed(1)}%
            </h2>

            <progress
              value={prediction.predicted_delay_probability}
              max="1"
            />

            <p>
              <strong>Threshold:</strong>{" "}
              {prediction.threshold}
            </p>

            <p>
              <strong>Prediction:</strong>{" "}
              {prediction.prediction_label}
            </p>

            <p>
              <strong>Assessment:</strong>{" "}
              {result.prediction_assessment}
            </p>

            <p>
              <strong>Independent test record:</strong>{" "}
              {prediction.held_out_test_record ? "Yes" : "No"}
            </p>

            <p className="muted">
              Model probabilities are estimates,
              not guaranteed delivery outcomes.
            </p>

          </div>

          <div className="conclusion-card">

            <h3>Investigation Conclusion</h3>

            <p>{result.observation}</p>

            <p>{result.conclusion}</p>

            <h3>Recommended Checks</h3>

            <ul>
              {result.recommended_checks.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>

            <h3>Limitations</h3>

            <ul>
              {result.limitations.map((item, index) => (
                <li key={index}>{item}</li>
              ))}
            </ul>

          </div>

        </div>
      )}

    </section>
  );
}

export default IncidentInvestigation;