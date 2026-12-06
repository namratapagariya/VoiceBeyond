// Why: the page where the user picks (or later changes) their learning path.
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../auth/AuthContext";
import LanguageSwitcher from "../components/LanguageSwitcher";
import { PATHS } from "../paths";

export default function ChoosePath() {
  const { t } = useTranslation();
  const { user, setPath } = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const [errorCode, setErrorCode] = useState(null);

  async function choose(code) {
    setErrorCode(null);
    if (code === user.path) {          // same path again: nothing to save
      navigate(`/learn/${code}`);
      return;
    }
    setBusy(true);
    try {
      await setPath(code);
      navigate(`/learn/${code}`);      // the path goes into the URL
    } catch (err) {
      setErrorCode(err.code || "UNKNOWN");
      setBusy(false);
    }
  }

  const errorText = errorCode
    ? t(`errors.${errorCode}`, { defaultValue: t("errors.UNKNOWN") })
    : null;

  return (
    <main className="card">
      <LanguageSwitcher />
      <h1>{t("path.title")}</h1>
      <p>{t("path.subtitle")}</p>

      <div className="path-grid">
        {PATHS.map((code) => (
          <button
            key={code}
            type="button"
            className={`path-option ${code}`}
            disabled={busy}
            onClick={() => choose(code)}
          >
            <strong>{t(`path.${code}Title`)}</strong>
            <span className="desc">{t(`path.${code}Desc`)}</span>
            {user.path === code && <span className="path-badge">{t("path.current")}</span>}
          </button>
        ))}
      </div>

      {errorText && <p className="error" role="alert">{errorText}</p>}

      {user.path && (
        <button type="button" className="link" onClick={() => navigate(`/learn/${user.path}`)}>
          {t("path.back")}
        </button>
      )}
    </main>
  );
}