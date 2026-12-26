import { useEffect, useState } from "react";

const sources = {
  primary: {
    name: "Dynamic Supply Chain",
    endpoint: "/records/source/primary",
    description: "Historical logistics risk observations.",
  },
  dataco: {
    name: "DataCo Supply Chain",
    endpoint: "/records/dataco",
    description: "Eligible non-canceled delivery records.",
  },
  truck: {
    name: "DT-CARGO",
    endpoint: "/records/source/truck",
    description: "Truck mobility records, including quality flags.",
  },
  "cold-chain": {
    name: "Cold Chain",
    endpoint: "/records/source/cold-chain",
    description: "Historical research refrigerator measurements.",
  },
  dpf: {
    name: "DPF Operational Data",
    endpoint: "/records/source/dpf",
    description: "Independent operational research observations.",
  },
};

const PAGE_SIZE = 10;

function DataExplorer({ apiUrl, datacoTotal }) {

  const [source, setSource] = useState("primary");
  const [offset, setOffset] = useState(0);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  // Retrieve selected dataset records
  useEffect(() => {

    const controller = new AbortController();

    const endpoint = sources[source].endpoint;

    fetch(
      `${apiUrl}${endpoint}?limit=${PAGE_SIZE}&offset=${offset}`,
      { signal: controller.signal }
    )
      .then((response) => {
        if (!response.ok) {
          throw new Error("Unable to retrieve dataset records");
        }

        return response.json();
      })
      .then(setData)
      .catch((err) => {
        if (err.name !== "AbortError") {
          setError(err.message);
        }
      });

    return () => controller.abort();

  }, [source, offset, apiUrl]);

  // Change selected dataset
  function changeSource(event) {

    setSource(event.target.value);
    setOffset(0);
    setData(null);
    setError("");

  }

  // Change record page
  function changePage(newOffset) {

    setOffset(newOffset);
    setData(null);
    setError("");

  }

  const records = data?.records ?? [];

  const columns =
    data?.columns ??
    Object.keys(records[0] ?? {});

  const totalRecords =
    data?.total_records ??
    (source === "dataco" ? datacoTotal : 0);

  return (
    <section id="explorer" className="panel">

      <h2>Dataset Explorer</h2>

      <div className="explorer-controls">

        <label htmlFor="dataset-select">
          Select dataset
        </label>

        <select
          id="dataset-select"
          value={source}
          onChange={changeSource}
        >
          {Object.entries(sources).map(
            ([key, config]) => (
              <option key={key} value={key}>
                {config.name}
              </option>
            )
          )}
        </select>

      </div>

      <p className="muted">
        {sources[source].description}
      </p>

      {error && (
        <p className="danger">{error}</p>
      )}

      {!data && !error && (
        <p>Loading records...</p>
      )}

      {data && (
        <>

          <p>
            Records available:{" "}
            <strong>
              {totalRecords.toLocaleString("en-US")}
            </strong>
          </p>

          <div className="table-scroll">

            <table className="records-table">

              <thead>
                <tr>
                  {columns.map((column) => (
                    <th key={column}>
                      {column.replaceAll("_", " ")}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>

                {records.map((record, index) => (
                  <tr key={offset + index}>

                    {columns.map((column) => (
                      <td key={column}>
                        {record[column] == null
                          ? "Missing"
                          : String(record[column])}
                      </td>
                    ))}

                  </tr>
                ))}

              </tbody>

            </table>

          </div>

          {records.length === 0 && (
            <p>No records available on this page.</p>
          )}

          <div className="pagination">

            <button
              disabled={offset === 0}
              onClick={() =>
                changePage(
                  Math.max(0, offset - PAGE_SIZE)
                )
              }
            >
              Previous
            </button>

            <span>
              Page {Math.floor(offset / PAGE_SIZE) + 1}
            </span>

            <button
              disabled={
                records.length < PAGE_SIZE ||
                offset + PAGE_SIZE >= totalRecords
              }
              onClick={() =>
                changePage(offset + PAGE_SIZE)
              }
            >
              Next
            </button>

          </div>

        </>
      )}

    </section>
  );
}

export default DataExplorer;