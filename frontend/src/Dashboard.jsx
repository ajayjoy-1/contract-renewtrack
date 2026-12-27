import { useEffect, useState } from "react";
import { api } from "./api";

function dueText(days) {
  if (days < 0) return `Lapsed ${-days} day(s) ago`;
  if (days === 0) return "Expires today";
  return `${days} day(s) left`;
}


export default function Dashboard({ onOpen }) {
  const [summary, setSummary] = useState(null);
  const [list, setList] = useState(null);
  const [page, setPage] = useState(1);
  const [error, setError] = useState("");

  useEffect(() => {
    api("/dashboard/").then(setSummary).catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    api(`/call-list/?page=${page}`).then(setList).catch((e) => setError(e.message));
  }, [page]);

  if (error) return <p>{error}</p>;
  if (!summary || !list) return <p>Loading...</p>;


const cards = [
    ["Expiring in 7 days", summary.expiring_7],
    ["In 15 days", summary.expiring_15],
    ["In 30 days", summary.expiring_30],
    ["Lapsed", summary.lapsed],
    ["Renewal rate", summary.renewal_rate === null ? "-" : `${summary.renewal_rate}%`],
  ];


  return (
    <>
      <div className="cards">
        {cards.map(([label, value]) => (
          <div className="card" key={label}>
            <span>{label}</span>
            <strong>{value}</strong>
          </div>
        ))}
      </div>

      <h2>Call list ({list.count})</h2>
      {list.count === 0 ? (
        <p>No calls due today.</p>
      ) : (
        <table>
          <thead>
            <tr><th>Customer</th><th>Phone</th><th>Appliance</th><th>Expiry</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {list.results.map((c) => (
              <tr key={c.id}>
                <td>{c.customer.name}</td>
                <td>{c.customer.phone}</td>
                <td>{c.appliance}</td>
                <td>{c.expiry_date}</td>
                <td className={c.is_lapsed ? "lapsed" : ""}>{dueText(c.days_left)}</td>
                <td><button onClick={() => onOpen(c.id)}>Open</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <button disabled={!list.previous} onClick={() => setPage(page - 1)}>Previous</button>
      <button disabled={!list.next} onClick={() => setPage(page + 1)}>Next</button>

      {summary.loss_reasons.length > 0 && (
        <>
          <h2>Why customers left</h2>
          <ul>
            {summary.loss_reasons.map((r) => (
              <li key={r.lost_reason}>{r.lost_reason}: {r.total}</li>
            ))}
          </ul>
        </>
      )}
    </>
  );
}  