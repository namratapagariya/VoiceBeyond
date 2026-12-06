// Why: a temporary page that proves login works. Step 0.4 turns it into path selection.
import { useTranslation } from "react-i18next";
import { useAuth } from "../auth/AuthContext";
import LanguageSwitcher from "../components/LanguageSwitcher";

export default function Home() {
  const { t } = useTranslation();
  const { user, logout } = useAuth();

  return (
    <main className="card">
      <LanguageSwitcher />
      <h1>VoiceBeyond</h1>
      <p>{t("home.signedInAs", { email: user.email })}</p>
      <p>{t("home.placeholder")}</p>
      <button onClick={logout}>{t("nav.logout")}</button>
    </main>
  );
}