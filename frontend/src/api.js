// Why: ONE place that talks to the backend. Pages never call fetch() directly,
// so the token header and error handling are written once.
const API_URL = import.meta.env.VITE_API_URL;
const TOKEN_KEY = "vb_token";

// localStorage can throw (private mode, blocked storage), so every access is wrapped.
export const tokenStore = {
  get() {
    try {
      return localStorage.getItem(TOKEN_KEY);
    } catch {
      return null;
    }
  },
  set(token) {
    try {
      localStorage.setItem(TOKEN_KEY, token);
    } catch {
      /* ignore */
    }
  },
  clear() {
    try {
      localStorage.removeItem(TOKEN_KEY);
    } catch {
      /* ignore */
    }
  },
};

// Errors carry a CODE (like "OTP_INVALID"); the UI translates the code into text.
export class ApiError extends Error {
  constructor(code, status) {
    super(code);
    this.code = code;
    this.status = status;
  }
}

export async function apiFetch(path, { method = "GET", body, auth = false } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = tokenStore.get();
    if (token) headers.Authorization = `Bearer ${token}`;
  }

  let res;
  try {
    res = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("NETWORK", 0);
  }

  if (res.ok) return res.json();

  let code = "UNKNOWN";
  try {
    const data = await res.json();
    if (data?.detail?.code) code = data.detail.code;
    else if (res.status === 422) code = "VALIDATION";
  } catch {
    /* response was not JSON */
  }
  throw new ApiError(code, res.status);
}