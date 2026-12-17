import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { GraduationCap, ShieldCheck, Mail, Lock, User, BookOpen, ArrowRight, Eye, EyeOff } from "lucide-react";

export default function Login() {
  const [role, setRole] = useState("STUDENT");
  const [register, setRegister] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    password: "",
    usn: "",
    department: ""
  });
  const [error, setError] = useState("");
  const { login, registerStudent, loading } = useAuth();
  const navigate = useNavigate();

  function update(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function submit(e) {
    e.preventDefault();
    setError("");

    try {
      const user = register
        ? await registerStudent({
            ...form,
            email: form.email.trim().toLowerCase(),
            usn: form.usn.trim().toUpperCase()
          })
        : await login(form.email, form.password, role);

      navigate(user.role === "ADMIN" ? "/admin" : "/student");
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to connect. Check the backend server.");
    }
  }

  return (
    <main className="login-page">
      <div className="login-glow glow-one" />
      <div className="login-glow glow-two" />

      <nav className="topbar">
        <div className="brand">
          <div className="brand-icon"><GraduationCap size={25} /></div>
          <span>Edu<span className="blue-text">Track</span></span>
        </div>
        <span className="secure-label"><ShieldCheck size={15}/> Secure Academic Portal</span>
      </nav>

      <section className="login-layout">
        <div className="welcome-panel">
          <span className="eyebrow">VTU ACADEMIC PLATFORM</span>
          <h1>Your academic journey.<br/><span>Made smarter.</span></h1>
          <p>Manage results, monitor academic progress and understand your performance with EduTrack.</p>

          <div className="feature-list">
            <div><BookOpen/><span><b>Academic records</b><small>Access your semester-wise results.</small></span></div>
            <div><GraduationCap/><span><b>Performance analytics</b><small>Understand your academic progress.</small></span></div>
            <div><ShieldCheck/><span><b>Secure access</b><small>Protected student and admin portals.</small></span></div>
          </div>
        </div>

        <div className="login-card">
          <div className="card-heading">
            <div className="mobile-brand"><GraduationCap/> EduTrack</div>
            <h2>{register ? "Create your account" : "Welcome back"}</h2>
            <p>{register ? "Register as a VTU student." : "Sign in to continue to your portal."}</p>
          </div>

          {!register && (
            <div className="role-switch">
              <button type="button" className={role === "STUDENT" ? "selected" : ""} onClick={() => setRole("STUDENT")}>
                <GraduationCap size={17}/> Student
              </button>
              <button type="button" className={role === "ADMIN" ? "selected" : ""} onClick={() => setRole("ADMIN")}>
                <ShieldCheck size={17}/> Admin
              </button>
            </div>
          )}

          <form onSubmit={submit}>
            {register && (
              <>
                <label>Full name</label>
                <div className="input-wrap"><User/><input name="full_name" value={form.full_name} onChange={update} placeholder="Enter your full name" required minLength={2}/></div>
              </>
            )}

            <label>Email address</label>
            <div className="input-wrap"><Mail/><input name="email" type="email" value={form.email} onChange={update} placeholder="Enter your email" required/></div>

            {register && (
              <>
                <label>University Seat Number (USN)</label>
                <div className="input-wrap"><BookOpen/><input name="usn" value={form.usn} onChange={update} placeholder="Enter your USN" required/></div>
                <label>Department</label>
                <div className="input-wrap"><GraduationCap/><input name="department" value={form.department} onChange={update} placeholder="e.g. Computer Science" /></div>
              </>
            )}

            <label>Password</label>
            <div className="input-wrap">
              <Lock/>
              <input name="password" type={showPassword ? "text" : "password"} value={form.password} onChange={update} placeholder="Enter your password" required minLength={8}/>
              <button className="eye-button" type="button" onClick={() => setShowPassword(!showPassword)} aria-label="Toggle password visibility">
                {showPassword ? <EyeOff/> : <Eye/>}
              </button>
            </div>

            {error && <div className="form-error">{error}</div>}

            <button className="submit-button" disabled={loading} type="submit">
              {loading ? "Please wait..." : register ? "Create account" : "Sign in"}
              {!loading && <ArrowRight size={18}/>}
            </button>
          </form>

          {role === "STUDENT" && (
            <p className="switch-text">
              {register ? "Already registered?" : "New to EduTrack?"}
              <button onClick={() => {setRegister(!register); setError("");}} type="button">
                {register ? "Sign in" : "Create account"}
              </button>
            </p>
          )}

          {role === "ADMIN" && <p className="admin-note"><ShieldCheck size={15}/> Admin accounts are created securely by the system administrator.</p>}
          <p className="card-footer">© 2026 EduTrack · VTU Academic Analytics</p>
        </div>
      </section>
    </main>
  );
}
