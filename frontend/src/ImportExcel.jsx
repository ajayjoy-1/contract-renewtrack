import { useState } from "react";
import { api } from "./api";

export default function ImportExcel() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function upload(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setBusy(true);
    const body = new FormData();
    body.append("file", file);
    try {
      setResult(await api("/import/", { method: "POST", body }));
    } catch (err) {
      setError(err.message);
    }
    setBusy(false);
  }

  return (
    <>
      <h2>Import contracts</h2>
      <p>Columns: name, phone, appliance, start_date, expiry_date, amount</p>
      <form onSubmit={upload}>
        <input type="file" accept=".xlsx" onChange={(e) => setFile(e.target.files[0])} required />
        <button disabled={busy}>{busy ? "Importing..." : "Import"}</button>
      </form>
      {error && <p className="lapsed">{error}</p>}
      {result && (
        <>
          <p>{result.imported} imported, {result.errors.length} rejected</p>
          <ul>
            {result.errors.map((r) => (
              <li key={r.row}>Row {r.row}: {r.problem}</li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}