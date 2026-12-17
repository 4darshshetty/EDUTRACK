import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  GraduationCap, LayoutDashboard, Users, Search, LogOut,
  ShieldCheck, RefreshCw, ChevronLeft, ChevronRight,
  UserCheck, UserX, AlertCircle, ArrowLeft
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import "./CollegeRoster.css";

export default function CollegeRoster() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState({
    total_students: 0,
    registered_students: 0,
    not_registered_students: 0,
    total_departments: 0
  });

  const [students, setStudents] = useState([]);
  const [search, setSearch] = useState("");
  const [department, setDepartment] = useState("");
  const [registrationStatus, setRegistrationStatus] = useState("");
  const [page, setPage] = useState(1);
  const [pagination, setPagination] = useState({
    total: 0, total_pages: 0, page: 1
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadStats = useCallback(async () => {
    try {
      const { data } = await api.get("/admin/roster/dashboard");
      setStats(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load roster statistics.");
    }
  }, []);

  const loadRoster = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const params = { page, page_size: 10 };

      if (search.trim()) params.search = search.trim();
      if (department.trim()) params.department = department.trim();
      if (registrationStatus) {
        params.registration_status = registrationStatus;
      }

      const { data } = await api.get("/admin/roster", { params });

      setStudents(data.students || []);
      setPagination(
        data.pagination || { total: 0, total_pages: 0, page: 1 }
      );
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load college roster.");
    } finally {
      setLoading(false);
    }
  }, [page, search, department, registrationStatus]);

  useEffect(() => {
    loadStats();
  }, [loadStats]);

  useEffect(() => {
    loadRoster();
  }, [loadRoster]);

  function signOut() {
    logout();
    navigate("/");
  }

  return (
    <div className="admin-layout">
      <aside className="admin-sidebar">
        <div className="admin-brand">
          <div className="admin-brand-icon">
            <GraduationCap size={25} />
          </div>
          <span>Edu<span>Track</span></span>
        </div>

        <div className="admin-nav-label">WORKSPACE</div>

        <div
          className="admin-nav-item"
          onClick={() => navigate("/admin")}
          role="button"
          tabIndex={0}
        >
          <LayoutDashboard size={19} /> Dashboard
        </div>

        <div className="admin-nav-item selected">
          <Users size={19} /> College Roster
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
            <LogOut size={18} /> Sign out
          </button>
        </div>
      </aside>

      <main className="admin-main">
        <header className="admin-topbar">
          <div>
            <span className="admin-eyebrow">EDUTRACK / ADMINISTRATION</span>
            <h1>College Roster Management</h1>
            <p>Manage the college master student records and registrations.</p>
          </div>

          <div className="admin-secure">
            <ShieldCheck size={19} />
            <span>Secure Admin Access</span>
          </div>
        </header>

        {error && (
          <div className="admin-alert error">
            <AlertCircle size={18} /> {error}
          </div>
        )}

        <section className="admin-stats">
          <div className="admin-stat-card">
            <div className="admin-stat-icon blue"><Users /></div>
            <div>
              <span>Total College Students</span>
              <strong>{stats.total_students}</strong>
            </div>
          </div>

          <div className="admin-stat-card">
            <div className="admin-stat-icon green"><UserCheck /></div>
            <div>
              <span>Registered Students</span>
              <strong>{stats.registered_students}</strong>
            </div>
          </div>

          <div className="admin-stat-card">
            <div className="admin-stat-icon orange"><UserX /></div>
            <div>
              <span>Not Registered</span>
              <strong>{stats.not_registered_students}</strong>
            </div>
          </div>

          <div className="admin-stat-card">
            <div className="admin-stat-icon red"><GraduationCap /></div>
            <div>
              <span>Departments</span>
              <strong>{stats.total_departments}</strong>
            </div>
          </div>
        </section>

        <section className="admin-table-panel">
          <div className="admin-table-heading">
            <div>
              <h2>College Student Records</h2>
              <p>Search and check student registration status.</p>
            </div>

            <button
              className="admin-refresh"
              onClick={() => {
                loadStats();
                loadRoster();
              }}
            >
              <RefreshCw size={16} /> Refresh
            </button>
          </div>

          <div className="admin-filters roster-filters">
            <div className="admin-search">
              <Search size={18} />
              <input
                value={search}
                placeholder="Search student name or USN..."
                onChange={(e) => {
                  setSearch(e.target.value);
                  setPage(1);
                }}
              />
            </div>

            <input
              className="roster-department-filter"
              value={department}
              placeholder="Filter by department"
              onChange={(e) => {
                setDepartment(e.target.value);
                setPage(1);
              }}
            />

            <select
              className="admin-status-filter"
              value={registrationStatus}
              onChange={(e) => {
                setRegistrationStatus(e.target.value);
                setPage(1);
              }}
            >
              <option value="">All registrations</option>
              <option value="REGISTERED">Registered</option>
              <option value="NOT_REGISTERED">Not registered</option>
            </select>
          </div>

          <div className="admin-table-wrap">
            <table className="admin-table roster-table">
              <thead>
                <tr>
                  <th>Sl. No.</th>
                  <th>Student Name</th>
                  <th>University USN</th>
                  <th>Department</th>
                  <th>Registration</th>
                  <th>Email / Account</th>
                </tr>
              </thead>

              <tbody>
                {loading ? (
                  <tr>
                    <td colSpan="6" className="admin-empty">
                      Loading college records...
                    </td>
                  </tr>
                ) : students.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="admin-empty">
                      No college records found.
                    </td>
                  </tr>
                ) : students.map((student) => (
                  <tr key={student.id}>
                    <td>{student.serial_number}</td>
                    <td>
                      <div className="admin-student-name">
                        {student.full_name}
                      </div>
                    </td>
                    <td>{student.usn}</td>
                    <td>{student.department}</td>
                    <td>
                      <span className={`roster-badge ${student.registered ? "registered" : "not-registered"}`}>
                        {student.registered ? "Registered" : "Not Registered"}
                      </span>
                    </td>
                    <td>
                      <div className="admin-student-email">
                        {student.email || "No account yet"}
                      </div>
                      {student.account_status && (
                        <small className="roster-account-status">
                          Account: {student.account_status}
                        </small>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="admin-pagination">
            <span>
              {pagination.total} college record(s) · Page {page} of {Math.max(1, pagination.total_pages)}
            </span>

            <div>
              <button
                disabled={page <= 1 || loading}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                <ChevronLeft size={18} /> Previous
              </button>

              <button
                disabled={page >= pagination.total_pages || loading || pagination.total_pages === 0}
                onClick={() => setPage((p) => p + 1)}
              >
                Next <ChevronRight size={18} />
              </button>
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
