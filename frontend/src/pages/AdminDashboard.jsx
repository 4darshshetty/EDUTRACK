import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  GraduationCap, LayoutDashboard, Users, Search, LogOut,
  ShieldCheck, RefreshCw, ChevronLeft, ChevronRight,
  UserCheck, UserX, Ban, AlertCircle
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import "./AdminDashboard.css";

export default function AdminDashboard() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState({
    total_students: 0,
    active_students: 0,
    inactive_students: 0,
    suspended_students: 0
  });

  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const [pagination, setPagination] = useState({
    total: 0, total_pages: 0, page: 1
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [updating, setUpdating] = useState("");

  const loadDashboard = useCallback(async () => {
    try {
      const { data } = await api.get("/admin/dashboard");
      setStats(data.statistics);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load dashboard statistics.");
    }
  }, []);

  const loadStudents = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const params = { page, page_size: 10 };
      if (search.trim()) params.search = search.trim();
      if (status) params.status = status;

      const { data } = await api.get("/admin/students", { params });
      setStudents(data.students || []);
      setPagination(data.pagination || { total: 0, total_pages: 0, page: 1 });
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load student records.");
    } finally {
      setLoading(false);
    }
  }, [page, search, status]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  useEffect(() => {
    loadStudents();
  }, [loadStudents]);

  function signOut() {
    logout();
    navigate("/");
  }

  async function updateStatus(student, nextStatus) {
    if (!nextStatus || nextStatus === student.status) return;

    const confirmed = window.confirm(
      `Change ${student.full_name}'s account status to ${nextStatus}?`
    );
    if (!confirmed) return;

    setUpdating(student.id);
    setNotice("");
    setError("");

    try {
      await api.patch(`/admin/students/${student.id}/status`, {
        status: nextStatus
      });
      setNotice(`${student.full_name}'s account status was updated.`);
      await Promise.all([loadDashboard(), loadStudents()]);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not update account status.");
    } finally {
      setUpdating("");
    }
  }

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <div className="admin-brand">
          <div className="admin-brand-icon"><GraduationCap size={25}/></div>
          <span>Edu<span>Track</span></span>
        </div>

        <div className="admin-nav-label">WORKSPACE</div>
        <div className="admin-nav-item selected">
          <LayoutDashboard size={19}/> Dashboard
        </div>
        <div className="admin-nav-item">
          <Users size={19}/> Student Management
        </div>
        <div
          className="admin-nav-item"
          onClick={() => navigate("/admin/roster")}
          role="button"
          tabIndex={0}
        >
          <GraduationCap size={19}/> College Roster
        </div>

        <div className="admin-sidebar-bottom">
          <div className="admin-profile">
            <div className="admin-avatar">
              {user?.full_name?.charAt(0)?.toUpperCase() || "A"}
            </div>
            <div>
              <strong>{user?.full_name || "Administrator"}</strong>
              <small>Administrator</small>
            </div>
          </div>
          <button className="admin-logout" onClick={signOut}>
            <LogOut size={18}/> Sign out
          </button>
        </div>
      </aside>

      <main className="admin-main">
        <header className="admin-topbar">
          <div>
            <span className="admin-eyebrow">EDUTRACK / ADMINISTRATION</span>
            <h1>Admin Dashboard</h1>
            <p>Manage students and monitor platform accounts.</p>
          </div>
          <div className="admin-secure">
            <ShieldCheck size={19}/>
            <span>Secure Admin Access</span>
          </div>
        </header>

        {error && (
          <div className="admin-alert error">
            <AlertCircle size={18}/> {error}
          </div>
        )}

        {notice && (
          <div className="admin-alert success">
            <UserCheck size={18}/> {notice}
          </div>
        )}

        <section className="admin-stats">
          <div className="admin-stat-card">
            <div className="admin-stat-icon blue"><Users/></div>
            <div><span>Total Students</span><strong>{stats.total_students}</strong></div>
          </div>
          <div className="admin-stat-card">
            <div className="admin-stat-icon green"><UserCheck/></div>
            <div><span>Active Students</span><strong>{stats.active_students}</strong></div>
          </div>
          <div className="admin-stat-card">
            <div className="admin-stat-icon orange"><UserX/></div>
            <div><span>Inactive Students</span><strong>{stats.inactive_students}</strong></div>
          </div>
          <div className="admin-stat-card">
            <div className="admin-stat-icon red"><Ban/></div>
            <div><span>Suspended Students</span><strong>{stats.suspended_students}</strong></div>
          </div>
        </section>

        <section className="admin-table-panel">
          <div className="admin-table-heading">
            <div>
              <h2>Student Management</h2>
              <p>Search, view and manage registered student accounts.</p>
            </div>
            <button className="admin-refresh" onClick={() => {
              loadDashboard();
              loadStudents();
            }}>
              <RefreshCw size={16}/> Refresh
            </button>
          </div>

          <div className="admin-filters">
            <div className="admin-search">
              <Search size={18}/>
              <input
                value={search}
                placeholder="Search name, USN, email or department..."
                onChange={(e) => {
                  setSearch(e.target.value);
                  setPage(1);
                }}
              />
            </div>

            <select
              className="admin-status-filter"
              value={status}
              onChange={(e) => {
                setStatus(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All statuses</option>
              <option value="ACTIVE">Active</option>
              <option value="INACTIVE">Inactive</option>
              <option value="SUSPENDED">Suspended</option>
            </select>
          </div>

          <div className="admin-table-wrap">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>Student</th>
                  <th>USN</th>
                  <th>Department</th>
                  <th>Status</th>
                  <th>Account Control</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan="5" className="admin-empty">Loading student records...</td></tr>
                ) : students.length === 0 ? (
                  <tr><td colSpan="5" className="admin-empty">No student records found.</td></tr>
                ) : students.map((student) => (
                  <tr key={student.id}>
                    <td>
                      <div className="admin-student-name">{student.full_name}</div>
                      <div className="admin-student-email">{student.email}</div>
                    </td>
                    <td>{student.usn || "—"}</td>
                    <td>{student.department || "—"}</td>
                    <td>
                      <span className={`admin-status ${student.status.toLowerCase()}`}>
                        {student.status}
                      </span>
                    </td>
                    <td>
                      <select
                        className="admin-row-action"
                        value={student.status}
                        disabled={updating === student.id}
                        onChange={(e) => updateStatus(student, e.target.value)}
                      >
                        <option value="ACTIVE">Active</option>
                        <option value="INACTIVE">Inactive</option>
                        <option value="SUSPENDED">Suspended</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="admin-pagination">
            <span>
              {pagination.total} student account(s) · Page {page} of {Math.max(1, pagination.total_pages)}
            </span>
            <div>
              <button
                disabled={page <= 1 || loading}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              ><ChevronLeft size={18}/> Previous</button>
              <button
                disabled={page >= pagination.total_pages || loading}
                onClick={() => setPage((p) => p + 1)}
              >Next <ChevronRight size={18}/></button>
            </div>
          </div>
        </section>

        <footer className="admin-footer">
          EduTrack · Student Academic Performance Analytics Platform
        </footer>
      </main>
    </div>
  );
}

