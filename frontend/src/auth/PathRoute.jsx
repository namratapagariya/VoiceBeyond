// Why: the guard for /learn/:path. It keeps the URL and the saved choice in sync.
import { Navigate, Outlet, useParams } from "react-router-dom";
import { useAuth } from "./AuthContext";
import { isValidPath } from "../paths";

export default function PathRoute() {
  const { user } = useAuth();
  const { path } = useParams();

  if (!isValidPath(path)) return <Navigate to="/" replace />;           // /learn/banana
  if (!user.path) return <Navigate to="/choose-path" replace />;        // nothing chosen yet
  if (path !== user.path) return <Navigate to={`/learn/${user.path}`} replace />; // wrong path
  return <Outlet />;
}