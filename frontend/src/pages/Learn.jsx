// Why: ONE component for both paths. The path comes from the URL (/learn/:path).
// Later modules and topics will be nested inside this route.
import { useNavigate, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../auth/AuthContext";
import LanguageSwitcher from "../components/LanguageSwitcher";

export default function Learn() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();
  const { path } = useParams(); // "parent" | "self" (already checked by PathRoute)
  const navigate = useNavigate();

  return (
    <main className="card">
      <LanguageSwitcher />
      <h1>{t(`learn.${path}Title`)}</h1>
      <p>{t(`learn.${path}Intro`)}</p>
      <p>{t("home.signedInAs", { email: user.email })}</p>
      <p>{t("learn.comingSoon")}</p>

      <button type="button" onClick={() => navigate("/choose-path")}>
        {t("learn.switchPath")}
      </button>
      <button type="button" className="link" onClick={logout}>
        {t("nav.logout")}
      </button>
    </main>
  );
}