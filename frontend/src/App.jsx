// Why: proves the full chain works: React -> FastAPI -> PostgreSQL.
// NOTE: developer check only, not a user-facing screen. Replaced in step 0.2.
import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL;

export default function App() {
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((res) => res.json())
      .then((data) => setStatus(`API: ${data.status}, DB: ${data.database}`))
      .catch(() => setStatus("Cannot reach the API"));
  }, []);

  return <p>{status}</p>;
}
