import { useEffect, useState } from "react";
import { api } from "./api";

function whatsappLink(c) {
  let phone = c.customer.phone.replace(/\D/g, "");
  if (phone.length === 11 && phone.startsWith("0")) phone = phone.slice(1);
  if (phone.length === 10) phone = "91" + phone;
  const text = `Hello ${c.customer.name}, your ${c.appliance} service contract expiry date is ${c.expiry_date}. Would you like to renew it?`;
  return `https://wa.me/${phone}?text=${encodeURIComponent(text)}`;
}

export default function FollowUp({ id, onBack }) {
  const [contract, setContract] = useState(null);
  const [outcome, setOutcome] = useState("call_later");
  const [note, setNote] = useState("");
  const [nextDate, setNextDate] = useState("");
  const [amount, setAmount] = useState("");
  const [reason, setReason] = useState("Price too high");
  const [error, setError] = useState("");

  function load() {
    api(`/contracts/${id}/`).then(setContract).catch((e) => setError(e.message));
  }

  useEffect(() => {
    load();
  }, [id]);


  async function send(action, body, after) {
    setError("");
    try {
      const data = await api(`/contracts/${id}/${action}/`, { method: "POST", body });
      after(data);
    } catch (e) {
      setError(e.message);
    }
  }
  
  
  function saveFollowUp(e) {
    e.preventDefault();
    if (nextDate && !contract.is_lapsed && nextDate > contract.expiry_date) {
      if (!window.confirm(`This date is after the contract expires on ${contract.expiry_date}. Save anyway?`)) return;
    }
    const body = { outcome, note };
    if (nextDate) body.next_call_date = nextDate;
    send("followups", body, () => {
      setNote("");
      setNextDate("");
      load();
    });
  }

  function renew(e) {
    e.preventDefault();
    if (window.confirm(`Renew for ₹${amount}?`)) {
      send("renew", { amount }, (saved) => {
        window.alert(`Renewed from ${saved.start_date} to ${saved.expiry_date}`);
        onBack();
      });
    }
  }

  function markLost(e) {
    e.preventDefault();
    if (window.confirm("Mark this customer as lost?")) send("lost", { reason }, onBack);
  }
  
  
  if (!contract) return <p>{error || "Loading..."}</p>;
  const today = new Date().toLocaleDateString("en-CA");

  return (
    <>
      <button onClick={onBack}>Back</button>
      <h2>{contract.customer.name}</h2>
      <p>{contract.customer.phone} · {contract.appliance} · {contract.start_date} to {contract.expiry_date} · {contract.status}</p>
      {contract.status === "lost" && <p>Lost reason: {contract.lost_reason}</p>}
      {error && <p className="lapsed">{error}</p>}

      {contract.status === "active" && (
        <>
          <a href={whatsappLink(contract)} target="_blank" rel="noreferrer">Send WhatsApp reminder</a>

          <form onSubmit={saveFollowUp}>
            <h3>Log a call</h3>
            <select value={outcome} onChange={(e) => setOutcome(e.target.value)}>
              <option value="call_later">Call later</option>
              <option value="no_answer">No answer</option>
              <option value="interested">Interested</option>
            </select>
            <input placeholder="Note" value={note} onChange={(e) => setNote(e.target.value)} />
            <label>Next call date
              <input type="date" min={today} value={nextDate} required={outcome === "call_later"} onChange={(e) => setNextDate(e.target.value)} />
            </label>
            <button>Save follow-up</button>
          </form>

          <form onSubmit={renew}>
            <h3>Renew</h3>
            <input type="number" min="1" placeholder="Amount" value={amount} onChange={(e) => setAmount(e.target.value)} required />
            <button>Renew</button>
          </form>

          <form onSubmit={markLost}>
            <h3>Lost</h3>
            <select value={reason} onChange={(e) => setReason(e.target.value)}>
              <option>Price too high</option>
              <option>Went to a competitor</option>
              <option>Unhappy with service</option>
              <option>Appliance no longer used</option>
            </select>
            <button>Mark lost</button>
          </form>
        </>
      )}

      <h3>History</h3>
      <ul>
        {contract.followups.map((f) => (
          <li key={f.id}>
            {new Date(f.created_at).toLocaleDateString("en-IN")}: {f.outcome.replace("_", " ")} {f.note}
          </li>
        ))}
      </ul>
    </>
  );
}  
