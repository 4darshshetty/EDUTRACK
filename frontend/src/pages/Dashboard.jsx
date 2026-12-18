
import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

import {
  GraduationCap,
  LayoutDashboard,
  LogOut,
  BookOpen,
  UserRound,
  Activity,
  Award,
  TrendingUp,
  AlertCircle,
  RefreshCw,
  FileUp,
} from "lucide-react";

export default function Dashboard({ role }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const admin = role === "ADMIN";

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      try {
        setLoading(true);
        setError("");

        const [profileResponse, dashboardResponse] = await Promise.all([
          api.get("/auth/me"),
          api.get("/student/dashboard"),
        ]);

        if (active) {
          setDashboard({
            ...dashboardResponse.data,
            student: {
              ...dashboardResponse.data.student,
              ...profileResponse.data,
            },
          });
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
              "Unable to load your academic dashboard. Please try again."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    if (!admin) loadDashboard();

    return () => {
      active = false;
    };
  }, [admin]);

  function signOut() {
    logout();
    navigate("/");
  }

  const student = dashboard?.student || user;
  const summary = dashboard?.academic_summary;
  const results = dashboard?.results || [];

  const totalSubjects = results.reduce(
    (total, result) => total + (result.subjects?.length || 0),
    0
  );

  const latestResult = results.length
    ? results[results.length - 1]
    : null;

  function displayScore(value) {
    return value === null || value === undefined
      ? "—"
      : Number(value).toFixed(2);
  }

  return (
    <div className="dashboard-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap />
          </div>
          <span>
            Edu<span className="blue-text">Track</span>
          </span>
        </div>

        <div className="side-caption">STUDENT PORTAL</div>

        <button
          type="button"
          className="side-link active"
          onClick={() => navigate("/student")}
        >
          <LayoutDashboard /> Dashboard
        </button>

        <button
          type="button"
          className="side-link"
          onClick={() => navigate("/student/results")}
        >
          <FileUp /> Upload Results
        </button>

        <button
          type="button"
          className="side-link"
          onClick={() => {
            document
              .getElementById("academic-records")
              ?.scrollIntoView({ behavior: "smooth" });
          }}
        >
          <BookOpen /> Academic Records
        </button>

        <button
          type="button"
          className="side-link"
          onClick={() => {
            document
              .getElementById("academic-overview")
              ?.scrollIntoView({ behavior: "smooth" });
          }}
        >
          <Activity /> Performance
        </button>

        <div className="side-bottom">
          <div className="profile-mini">
            <UserRound />
            <span>
              <b>{student?.full_name || user?.full_name}</b>
              <small>STUDENT</small>
            </span>
          </div>

          <button className="logout-button" onClick={signOut}>
            <LogOut /> Sign out
          </button>
        </div>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-header">
          <div>
            <span className="eyebrow">STUDENT PORTAL</span>
            <h1>Dashboard</h1>
          </div>

          <div className="user-chip">
            <div className="avatar">
              {student?.full_name?.charAt(0)?.toUpperCase()}
            </div>
            <span>{student?.full_name}</span>
          </div>
        </header>

        <section className="welcome-card">
          <div>
            <span>EDUTRACK STUDENT OVERVIEW</span>
            <h2>Welcome, {student?.full_name || "Student"}!</h2>
            <p>
              Track your academic progress and VTU performance.
            </p>
          </div>
          <GraduationCap size={58} />
        </section>

        {loading && (
          <section className="content-panel">
            <RefreshCw className="animate-spin" />
            <p>Loading your academic information...</p>
          </section>
        )}

        {!loading && error && (
          <section className="content-panel">
            <h3>
              <AlertCircle /> Dashboard connection
            </h3>
            <p>{error}</p>
            <button
              className="logout-button"
              onClick={() => window.location.reload()}
            >
              <RefreshCw /> Retry
            </button>
          </section>
        )}

        {!loading && !error && dashboard && (
          <>
            <h2 className="section-title" id="academic-overview">
              Academic overview
            </h2>

            <div className="stat-grid">
              <div className="stat-card">
                <div>
                  <span>Latest SGPA</span>
                  <strong>{displayScore(summary?.latest_sgpa)}</strong>
                </div>
                <Award />
              </div>

              <div className="stat-card">
                <div>
                  <span>Latest CGPA</span>
                  <strong>{displayScore(summary?.latest_cgpa)}</strong>
                </div>
                <TrendingUp />
              </div>

              <div className="stat-card">
                <div>
                  <span>Approved Semesters</span>
                  <strong>{summary?.approved_result_count ?? 0}</strong>
                </div>
                <BookOpen />
              </div>

              <div className="stat-card">
                <div>
                  <span>Recorded Subjects</span>
                  <strong>{totalSubjects}</strong>
                </div>
                <Activity />
              </div>
            </div>

            <h2 className="section-title">Student information</h2>

            <section className="content-panel">
              <h3>
                <UserRound /> Academic profile
              </h3>

              <div className="stat-grid">
                <div>
                  <span>University USN</span>
                  <strong>{student?.usn || "Not assigned"}</strong>
                </div>

                <div>
                  <span>Department</span>
                  <strong>{student?.department || "Not assigned"}</strong>
                </div>

                <div>
                  <span>Branch</span>
                  <strong>{student?.branch || "Not mapped"}</strong>
                </div>

                <div>
                  <span>VTU Scheme</span>
                  <strong>
                    {student?.scheme_year
                      ? `${student.scheme_year} Scheme`
                      : "Not assigned"}
                  </strong>
                </div>

                <div>
                  <span>Current Semester</span>
                  <strong>
                    {student?.current_semester ?? "Not assigned"}
                  </strong>
                </div>
              </div>
            </section>

            <h2 className="section-title" id="academic-records">
              Academic records
            </h2>

            {results.length === 0 ? (
              <section className="content-panel">
                <BookOpen size={32} />
                <h3>No approved results available</h3>
                <p>
                  Your academic results will appear here after you upload
                  your VTU result PDF and the administrator approves it.
                </p>

                <button
                  type="button"
                  className="logout-button"
                  onClick={() => navigate("/student/results")}
                >
                  <FileUp /> Upload VTU Result
                </button>
              </section>
            ) : (
              results.map((result) => (
                <section className="content-panel" key={result.id}>
                  <h3>
                    <Award /> Semester {result.semester ?? "—"}
                  </h3>

                  <div className="stat-grid">
                    <div>
                      <span>SGPA</span>
                      <strong>{displayScore(result.sgpa)}</strong>
                    </div>

                    <div>
                      <span>CGPA</span>
                      <strong>{displayScore(result.cgpa)}</strong>
                    </div>

                    <div>
                      <span>Result status</span>
                      <strong>{result.status}</strong>
                    </div>
                  </div>

                  <div className="academic-table-wrapper">
                    <table className="academic-table">
                      <thead>
                        <tr>
                          <th>Subject Code</th>
                          <th>Subject Name</th>
                          <th>Internal</th>
                          <th>External</th>
                          <th>Total</th>
                          <th>Grade</th>
                          <th>Result</th>
                        </tr>
                      </thead>

                      <tbody>
                        {(result.subjects || []).map((subject, index) => (
                          <tr key={`${subject.subject_code}-${index}`}>
                            <td>{subject.subject_code}</td>
                            <td>{subject.subject_name}</td>
                            <td>{subject.internal_marks ?? "—"}</td>
                            <td>{subject.external_marks ?? "—"}</td>
                            <td>{subject.total_marks ?? "—"}</td>
                            <td>{subject.letter_grade || "—"}</td>
                            <td>{subject.result || "—"}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>
              ))
            )}

            <section className="content-panel">
              <h3>
                <Activity /> System connection
              </h3>
              <p>Connected to EduTrack academic services.</p>
              <small>
                Only administrator-approved academic records are displayed.
              </small>
            </section>
          </>
        )}
      </main>
    </div>
  );
}
