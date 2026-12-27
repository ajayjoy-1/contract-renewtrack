import { useState } from "react";
import Login from "./Login";
import Dashboard from "./Dashboard";
import FollowUp from "./FollowUp";


export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [selected, setSelected] = useState(null);

  if (!token) return <Login onLogin={setToken} />;

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  return (
    <main>
      <h1>RenewTrack</h1>
            {selected ? (
        <FollowUp id={selected} onBack={() => setSelected(null)} />
      ) : (
        <Dashboard onOpen={setSelected} />
      )}
      <button onClick={logout}>Log out</button>
    </main>
  );
}


