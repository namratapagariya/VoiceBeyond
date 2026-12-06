// Why: the whole login screen. It has two stages: "email" then "code".
import { useEffect, useState } from "react";
import { Navigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../auth/AuthContext";
import LanguageSwitcher from "../components/LanguageSwitcher";

const RESEND_SECONDS = 60; // matches the backend cooldown

export default function Login() {
  const { t } = useTranslation();
  const { user, requestOtp, verifyOtp } = useAuth();

  const [stage, setStage] = useState("email"); // "email" | "code"
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [errorCode, setErrorCode] = useState(null);
  const [busy, setBusy] = useState(false);
  const [resendIn, setResendIn] = useState(0);

  // Countdown for the "send a new code" button.
  useEffect(() => {
    if (resendIn <= 0) return;
    const id = setTimeout(() => setResendIn((s) => s - 1), 1000);
    return () => clearTimeout(id);
  }, [resendIn]);

  // Already logged in? Skip the login page.
  if (user) return <Navigate to="/" replace />;

  // Backend sends a code like "OTP_INVALID"; we look the text up in the translation file.
  const errorText = errorCode ? t(`errors.${errorCode}`, { defaultValue: t("errors.UNKNOWN") }) : null;

  async function sendCode(e) {
    e?.preventDefault();
    setErrorCode(null);
    setBusy(true);
    try {
      await requestOtp(email.trim().toLowerCase());
      setStage("code");
      setCode("");
      setResendIn(RESEND_SECONDS);
    } catch (err) {
      setErrorCode(err.code);
    } finally {
      setBusy(false);
    }
  }

  async function submitCode(e) {
    e.preventDefault();
    setErrorCode(null);
    setBusy(true);
    try {
      await verifyOtp(email.trim().toLowerCase(), code);
      // success: AuthContext now has the user, so this component redirects automatically
    } catch (err) {
      setErrorCode(err.code);
      setBusy(false);
    }
  }

  return (
    <main className="card">
      <LanguageSwitcher />
      {stage === "email" ? (
        <form onSubmit={sendCode}>
          <h1>{t("login.title")}</h1>
          <p>{t("login.subtitle")}</p>
          <label htmlFor="email">{t("login.emailLabel")}</label>
          <input
            id="email"
            type="email"
            required
            autoFocus
            value={email}
            placeholder={t("login.emailPlaceholder")}
            onChange={(e) => setEmail(e.target.value)}
          />
          {errorText && <p className="error" role="alert">{errorText}</p>}
          <button type="submit" disabled={busy}>
            {busy ? t("login.sending") : t("login.sendCode")}
          </button>
        </form>
      ) : (
        <form onSubmit={submitCode}>
          <h1>{t("otp.title")}</h1>
          <p>{t("otp.sentTo", { email })}</p>
          <label htmlFor="code">{t("otp.label")}</label>
          <input
            id="code"
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={6}
            required
            autoFocus
            value={code}
            onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))} // digits only
          />
          {errorText && <p className="error" role="alert">{errorText}</p>}
          <button type="submit" disabled={busy || code.length !== 6}>
            {busy ? t("otp.verifying") : t("otp.verify")}
          </button>
          <button type="button" className="link" disabled={busy || resendIn > 0} onClick={sendCode}>
            {resendIn > 0 ? t("otp.resendIn", { seconds: resendIn }) : t("otp.resend")}
          </button>
          <button type="button" className="link" onClick={() => { setStage("email"); setErrorCode(null); }}>
            {t("otp.changeEmail")}
          </button>
        </form>
      )}
    </main>
  );
}
