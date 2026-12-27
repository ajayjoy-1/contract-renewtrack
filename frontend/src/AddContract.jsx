import { useEffect, useState } from "react";
import { api } from "./api";

const EMPTY = { name: "", phone: "", address: "", appliance: "", start_date: "", amount: "" };

export default function AddContract() {
  const [form, setForm] = useState(EMPTY);
  const [appliances, setAppliances] = useState([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api("/appliances/").then(setAppliances).catch((e) => setMessage(e.message));
  }, []);

  function change(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function save(e) {
    e.preventDefault();
    try {
      const saved = await api("/contracts/add/", { method: "POST", body: form });
      setMessage(`Saved for ${saved.customer.name}: ${saved.start_date} to ${saved.expiry_date}`);
      setForm(EMPTY);
    } catch (err) {
      setMessage(err.message);
    }
  }

  return (
    <form onSubmit={save}>
      <h2>Add contract</h2>
      <input name="name" placeholder="Customer name" value={form.name} onChange={change} required />
      <input name="phone" placeholder="Phone" value={form.phone} onChange={change} required />
      <input name="address" placeholder="Address (optional)" value={form.address} onChange={change} />
      <select name="appliance" value={form.appliance} onChange={change} required>
        <option value="">Choose appliance</option>
        {appliances.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
      </select>
      <label>Start date
        <input type="date" name="start_date" value={form.start_date} onChange={change} required />
      </label>
      <input type="number" name="amount" min="1" placeholder="Amount" value={form.amount} onChange={change} required />
      <button>Save</button>
      {message && <p>{message}</p>}
    </form>
  );
}