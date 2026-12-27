import { useEffect, useState } from "react";
import { api } from "./api";

export default function Contracts({ onOpen }) {
  const [text, setText] = useState("");
  const [query, setQuery] = useState({ search: "", status: "", page: 1 });
  const [list, setList] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
      api(`/contracts/?search=${encodeURIComponent(query.search)}&status=${query.status}&page=${query.page}`)
      .then(setList)
      .catch((e) => setError(e.message));
  }, [query]);

  function search(e) {
    e.preventDefault();
    setQuery({ ...query, search: text, page: 1 });
  }

  if (error) return <p>{error}</p>;
  if (!list) return <p>Loading...</p>;

  return (
    <>
      <h2>All contracts ({list.count})</h2>
        <select value={query.status} onChange={(e) => setQuery({ ...query, status: e.target.value, page: 1 })}>
        <option value="">All</option>
        <option value="active">Active</option>
        <option value="lapsed">Lapsed</option>
        <option value="renewed">Renewed</option>
        <option value="lost">Lost</option>
      </select>
      <form onSubmit={search}>
        <input placeholder="Name or phone" value={text} onChange={(e) => setText(e.target.value)} />
        <button>Search</button>
      </form>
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
              <td>{c.is_lapsed ? "lapsed" : c.status}</td>
              <td><button onClick={() => onOpen(c.id)}>Open</button></td>
            </tr>
          ))}
        </tbody>
      </table>
      <button disabled={!list.previous} onClick={() => setQuery({ ...query, page: query.page - 1 })}>Previous</button>
      <button disabled={!list.next} onClick={() => setQuery({ ...query, page: query.page + 1 })}>Next</button>
    </>
  );
}