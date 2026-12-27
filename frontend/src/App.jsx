import { useState } from "react";
import Login from "./Login";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  if (!token) return <Login onLogin={setToken} />;

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  return (
    <main>
      <h1>Logged in</h1>
      <button onClick={logout}>Log out</button>
    </main>
  );
}