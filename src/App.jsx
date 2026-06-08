import { Routes, Route, NavLink } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Emails from "./pages/Emails";
import Senders from "./pages/Senders";
import EmailDetail from "./pages/EmailDetail";
import "./App.css";

export default function App() {
  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">📬 Email Intelligence Agent</div>
        <div className="nav-links">
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/emails">Emails</NavLink>
          <NavLink to="/senders">Senders</NavLink>
        </div>
      </nav>
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/emails" element={<Emails />} />
          <Route path="/emails/:id" element={<EmailDetail />} />
          <Route path="/senders" element={<Senders />} />
        </Routes>
      </main>
    </div>
  );
}
