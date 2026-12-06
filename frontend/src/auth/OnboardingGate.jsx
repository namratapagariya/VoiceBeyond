// Why: sits between PathRoute and the lessons. Parents who have not finished
// onboarding are sent to /onboarding; the self path passes straight through.
import { useEffect, useState } from "react";
import { Navigate, Outlet, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { getOnboarding } from "../onboardingApi";

export default function OnboardingGate() {
  const { path } = useParams();
  const { t } = useTranslation();
  const [state, setState] = useState("loading"); // loading | done | needed | error

  useEffect(() => {
    if (path !== "parent") {
      setState("done");
      return;
    }
    getOnboarding()
      .then((d) => setState(d.completed ? "done" : "needed"))
      .catch(() => setState("error"));
  }, [path]);

  if (state === "loading")
    return (
      <main className="card">
        <p>{t("common.loading")}</p>
      </main>
    );
  if (state === "needed") return <Navigate to="/onboarding" replace />;
  if (state === "error")
    return (
      <main className="card">
        <p className="error">{t("errors.UNKNOWN")}</p>
      </main>
    );
  return <Outlet />;
}