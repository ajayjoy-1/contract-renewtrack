import { useState } from "react";
import Login from "./Login";
import Dashboard from "./Dashboard";


export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  if (!token) return <Login onLogin={setToken} />;

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  return (
    <main>
      <h1>RenewTrack</h1>
      <Dashboard />
      <button onClick={logout}>Log out</button>
    </main>
  );
}


