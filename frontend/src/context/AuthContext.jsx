import { createContext, useContext, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem("edutrack_user"));
    } catch {
      return null;
    }
  });

  const [loading, setLoading] = useState(false);

  async function login(email, password, role) {
    setLoading(true);
    try {
      const endpoint = role === "ADMIN"
        ? "/auth/admin/login"
        : "/auth/student/login";

      const { data } = await api.post(endpoint, { email, password });

      sessionStorage.setItem("edutrack_token", data.access_token);
      sessionStorage.setItem("edutrack_user", JSON.stringify(data.user));
      setUser(data.user);

      return data.user;
    } finally {
      setLoading(false);
    }
  }

  async function registerStudent(form) {
    setLoading(true);
    try {
      const { data } = await api.post("/auth/register", form);
      sessionStorage.setItem("edutrack_token", data.access_token);
      sessionStorage.setItem("edutrack_user", JSON.stringify(data.user));
      setUser(data.user);
      return data.user;
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    sessionStorage.removeItem("edutrack_token");
    sessionStorage.removeItem("edutrack_user");
    setUser(null);
  }

  return (
    <AuthContext.Provider value={{
      user, loading, login, logout, registerStudent
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
