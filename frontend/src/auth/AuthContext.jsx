// Why: "who is logged in?" is needed by many pages. A React Context shares it
// with the whole app so we do not pass it down by hand.
import { createContext, useContext, useEffect, useState } from "react";
import i18n from "../i18n";
import { apiFetch, tokenStore } from "../api";
import { LANG_STORAGE_KEY, isSupported } from "../languages";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true); // true while we check a saved token

  // On page load: if a token is saved, ask the backend who it belongs to.
  useEffect(() => {
    if (!tokenStore.get()) {
      setLoading(false);
      return;
    }
    apiFetch("/api/auth/me", { auth: true })
      .then(setUser)
      .catch(() => tokenStore.clear()) // expired or invalid token: forget it
      .finally(() => setLoading(false));
  }, []);

  // 0.3: reconcile the language once per login (or page load while logged in).
  useEffect(() => {
    if (!user) return;
    let saved = null;
    try {
      saved = localStorage.getItem(LANG_STORAGE_KEY);
    } catch {
      /* storage blocked */
    }

    if (isSupported(saved) && saved !== user.language) {
      apiFetch("/api/users/me/language", {
        method: "PATCH",
        body: { language: saved },
        auth: true,
      }).catch(() => {});
    } else if (isSupported(user.language)) {
      i18n.changeLanguage(user.language);
      try {
        localStorage.setItem(LANG_STORAGE_KEY, user.language);
      } catch {
        /* ignore */
      }
    }
  }, [user?.id]);

  const requestOtp = (email) =>
    apiFetch("/api/auth/request-otp", { method: "POST", body: { email } });

  const verifyOtp = async (email, code) => {
    const data = await apiFetch("/api/auth/verify-otp", {
      method: "POST",
      body: { email, code },
    });
    tokenStore.set(data.access_token);
    setUser(data.user);
  };

  // 0.4: save the chosen path, then update the user in memory so the guards see it at once.
  const setPath = async (path) => {
    const data = await apiFetch("/api/users/me/path", {
      method: "PATCH",
      body: { path },
      auth: true,
    });
    setUser((u) => ({ ...u, path: data.path }));
  };

  const logout = () => {
    tokenStore.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, requestOtp, verifyOtp, setPath, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);