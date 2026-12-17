import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import { GraduationCap, LayoutDashboard, LogOut, ShieldCheck, BookOpen, UserRound, Activity } from "lucide-react";

export default function Dashboard({ role }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [status, setStatus] = useState("Checking access...");
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api.get("/auth/me")
      .then(({ data }) => {
        if (active) setStatus(`Authenticated as ${data.role}`);
      })
      .catch(() => {
        if (active) {
          setError("Your session is invalid or expired. Please sign in again.");
        }
      });
    return () => { active = false; };
  }, []);

  function signOut() {
    logout();
    navigate("/");
  }

  const admin = role === "ADMIN";

  return (
    <div className="dashboard-shell">
      <aside className="sidebar">
        <div className="brand"><div className="brand-icon"><GraduationCap/></div><span>Edu<span className="blue-text">Track</span></span></div>
        <div className="side-caption">{admin ? "ADMINISTRATION" : "STUDENT PORTAL"}</div>
        <div className="side-link active"><LayoutDashboard/> Dashboard</div>
        <div className="side-link"><BookOpen/> Academic Records</div>
        <div className="side-link"><Activity/> Performance</div>
        <div className="side-bottom">
          <div className="profile-mini"><UserRound/><span><b>{user?.full_name}</b><small>{user?.role}</small></span></div>
          <button className="logout-button" onClick={signOut}><LogOut/> Sign out</button>
        </div>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-header">
          <div><span className="eyebrow">{admin ? "ADMINISTRATION" : "STUDENT PORTAL"}</span><h1>Dashboard</h1></div>
          <div className="user-chip"><div className="avatar">{user?.full_name?.charAt(0)?.toUpperCase()}</div><span>{user?.full_name}</span></div>
        </header>

        <section className="welcome-card">
          <div><span>EDUTRACK OVERVIEW</span><h2>Welcome, {user?.full_name}!</h2><p>{admin ? "Manage and monitor the EduTrack platform." : "Your academic journey starts here."}</p></div>
          {admin ? <ShieldCheck size={58}/> : <GraduationCap size={58}/>}
        </section>

        <h2 className="section-title">Account overview</h2>
        <div className="stat-grid">
          <div className="stat-card"><div><span>Account role</span><strong>{user?.role}</strong></div><ShieldCheck/></div>
          <div className="stat-card"><div><span>Account status</span><strong>{user?.status}</strong></div><Activity/></div>
          <div className="stat-card"><div><span>{admin ? "Admin account" : "University USN"}</span><strong>{admin ? "Authorized" : (user?.usn || "Not provided")}</strong></div><BookOpen/></div>
        </div>

        <section className="content-panel">
          <h3><Activity/> System connection</h3>
          <p>{error || status}</p>
          <small>Academic statistics will appear when verified VTU records are available.</small>
        </section>
      </main>
    </div>
  );
}
