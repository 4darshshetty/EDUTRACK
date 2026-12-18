
import { BrowserRouter, Routes, Route } from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";

import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import AdminDashboard from "./pages/AdminDashboard";
import CollegeRoster from "./pages/CollegeRoster";
import StudentResults from "./pages/StudentResults";

import ProtectedRoute from "./components/ProtectedRoute";


export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Login />} />

          <Route element={<ProtectedRoute role="ADMIN" />}>
            <Route path="/admin" element={<AdminDashboard />} />
            <Route path="/admin/roster" element={<CollegeRoster />} />
          </Route>

          <Route element={<ProtectedRoute role="STUDENT" />}>
            <Route path="/student" element={<Dashboard role="STUDENT" />} />
            <Route path="/student/results" element={<StudentResults />} />
          </Route>

          <Route path="*" element={<Login />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
