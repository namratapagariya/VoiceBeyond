// Why: a "layout route". Everything nested inside needs a logged-in user.
import { Navigate, Outlet } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "./AuthContext";

export default function ProtectedRoute() {
  const { user, loading } = useAuth();
  const { t } = useTranslation();

  // Still checking the saved token: don't redirect yet, or a refresh would log you out.
  if (loading) {
    return (
      <main className="card">
        <p>{t("common.loading")}</p>
      </main>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}