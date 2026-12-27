import { useState } from "react";
import Login from "./Login";
import Dashboard from "./Dashboard";
import FollowUp from "./FollowUp";
import Contracts from "./Contracts";
import ImportExcel from "./ImportExcel";
import AddContract from "./AddContract";


export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [selected, setSelected] = useState(null);
  const [screen, setScreen] = useState("dashboard");

  if (!token) return <Login onLogin={setToken} />;

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }
 
    function show(name) {
    setSelected(null);
    setScreen(name);
  }


  return (
    <main>
           <h1>Contract RenewTrack</h1>
      <nav>
        <button onClick={() => show("dashboard")}>Dashboard</button>
        <button onClick={() => show("contracts")}>All contracts</button>
        <button onClick={() => show("import")}>Import Excel</button>
        <button onClick={logout}>Log out</button>
        <button onClick={() => show("add")}>Add contract</button>
      </nav>
           {selected ? (
        <FollowUp id={selected} onBack={() => setSelected(null)} />) 
        : screen === "contracts" ? (
        <Contracts onOpen={setSelected} />) 
        : screen === "import" ? (
        <ImportExcel />) 
        : screen === "add" ? (         
        <AddContract /> ) 
        : (
        <Dashboard onOpen={setSelected} />
      )}
    </main>
  );
}


