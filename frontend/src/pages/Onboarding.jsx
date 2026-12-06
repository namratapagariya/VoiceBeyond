// Why: the onboarding wizard. Three steps: level -> placement (not for beginners) -> child.
// The server is the source of truth; this page only collects answers and shows them.
import { useEffect, useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { useAuth } from "../auth/AuthContext";
import LanguageSwitcher from "../components/LanguageSwitcher";
import {
  addChild, completeOnboarding, getOnboarding, getPlacement,
  removeChild, saveLevel, savePlacement,
} from "../onboardingApi";

export default function Onboarding() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [data, setData] = useState(null);       // answer of GET /me
  const [step, setStep] = useState("level");    // level | placement | child
  const [items, setItems] = useState([]);       // placement items
  const [answers, setAnswers] = useState({});   // { item_id: true/false }
  const [startModule, setStartModule] = useState(null);
  const [ageGroup, setAgeGroup] = useState("");
  const [ageYears, setAgeYears] = useState("");
  const [busy, setBusy] = useState(false);
  const [errorCode, setErrorCode] = useState(null);

  useEffect(() => {
    getOnboarding()
      .then(setData)
      .catch((e) => setErrorCode(e.code || "UNKNOWN"));
  }, []);

  // Only parents have onboarding.
  if (user.path !== "parent") return <Navigate to="/choose-path" replace />;

  // Translate an error CODE: onboarding text first, then the shared errors, then "unknown".
  const errorText = errorCode
    ? t(`onboarding.err.${errorCode}`, {
        defaultValue: t(`errors.${errorCode}`, { defaultValue: t("errors.UNKNOWN") }),
      })
    : null;

  // Runs an async action with the busy flag and error handling in one place.
  async function run(action) {
    setErrorCode(null);
    setBusy(true);
    try {
      await action();
    } catch (e) {
      setErrorCode(e.code || "UNKNOWN");
    } finally {
      setBusy(false);
    }
  }

  const chooseLevel = (level) =>
    run(async () => {
      const snap = await saveLevel(level);
      setData(snap);
      if (level === "beginner") {
        setStartModule(0);
        setStep("child");
        return;
      }
      const p = await getPlacement();
      setItems(p.items);
      setAnswers(Object.fromEntries(p.items.filter((i) => i.knows !== null).map((i) => [i.id, i.knows])));
      setStep(p.items.length ? "placement" : "child"); // no approved items yet: skip the quiz
    });

  const submitPlacement = () =>
    run(async () => {
      const list = items.map((i) => ({ item_id: i.id, knows: !!answers[i.id] }));
      const r = await savePlacement(list);
      setStartModule(r.start_module);
      setStep("child");
    });

  const submitChild = (e) => {
    e.preventDefault();
    run(async () => {
      const snap = await addChild({
        age_group: ageGroup,
        age_years: ageYears === "" ? null : Number(ageYears),
      });
      setData(snap);
      setAgeGroup("");
      setAgeYears("");
    });
  };

  const deleteChild = (id) => run(async () => setData(await removeChild(id)));

  const finish = () =>
    run(async () => {
      await completeOnboarding();
      navigate("/learn/parent", { replace: true });
    });

  if (!data) {
    return (
      <main className="card">
        {errorText ? <p className="error">{errorText}</p> : <p>{t("common.loading")}</p>}
      </main>
    );
  }

  const modules = [...new Set(items.map((i) => i.module_number))];

  return (
    <main className="card">
      <LanguageSwitcher />

      {step === "level" && (
        <>
          <h1>{t("onboarding.levelTitle")}</h1>
          <p>{t("onboarding.levelSubtitle")}</p>
          <div className="path-grid">
            {data.options.levels.map((lvl) => (
              <button
                key={lvl}
                type="button"
                className={`path-option lvl-${lvl}`}
                disabled={busy}
                onClick={() => chooseLevel(lvl)}
              >
                <strong>{t(`onboarding.level.${lvl}.title`)}</strong>
                <span className="desc">{t(`onboarding.level.${lvl}.desc`)}</span>
                {data.level === lvl && <span className="path-badge">{t("onboarding.currentBadge")}</span>}
              </button>
            ))}
          </div>
        </>
      )}

      {step === "placement" && (
        <>
          <h1>{t("onboarding.placementTitle")}</h1>
          <p>{t("onboarding.placementSubtitle")}</p>
          {modules.map((m) => (
            <fieldset key={m} className="check-group">
              <legend>{t("onboarding.module", { n: m })}</legend>
              {items
                .filter((i) => i.module_number === m)
                .map((i) => (
                  <label key={i.id} className="check-row">
                    <input
                      type="checkbox"
                      checked={!!answers[i.id]}
                      onChange={(e) => setAnswers((a) => ({ ...a, [i.id]: e.target.checked }))}
                    />
                    <span>{t(`onboarding.items.${i.item_key}`, { defaultValue: i.item_key })}</span>
                  </label>
                ))}
            </fieldset>
          ))}
          <button type="button" disabled={busy} onClick={submitPlacement}>
            {busy ? t("onboarding.saving") : t("onboarding.next")}
          </button>
        </>
      )}

      {step === "child" && (
        <>
          <h1>{t("onboarding.childTitle")}</h1>
          <p>{t("onboarding.childSubtitle")}</p>
          {startModule !== null && <p className="note">{t("onboarding.startsAt", { n: startModule })}</p>}

          {data.children.length > 0 && (
            <ul className="child-list">
              {data.children.map((c) => (
                <li key={c.id}>
                  <span>
                    {t(`onboarding.age.${c.age_group}`)}
                    {c.age_years !== null && ` (${c.age_years})`}
                  </span>
                  <button type="button" className="link" disabled={busy} onClick={() => deleteChild(c.id)}>
                    {t("onboarding.remove")}
                  </button>
                </li>
              ))}
            </ul>
          )}

          {data.children.length === 0 && (
            <form onSubmit={submitChild}>
              <label>{t("onboarding.ageGroupLabel")}</label>
              <div className="pill-row">
                {data.options.age_groups.map((g) => (
                  <button
                    key={g.code}
                    type="button"
                    className="pill"
                    aria-pressed={ageGroup === g.code}
                    onClick={() => setAgeGroup(g.code)}
                  >
                    {t(`onboarding.age.${g.code}`)}
                  </button>
                ))}
              </div>

              <label htmlFor="age-years">{t("onboarding.exactAge")}</label>
              <input
                id="age-years"
                type="number"
                min="0"
                max="12"
                value={ageYears}
                onChange={(e) => setAgeYears(e.target.value)}
              />
              <button type="submit" disabled={busy || !ageGroup}>
                {t("onboarding.addChild")}
              </button>
            </form>
          )}

          <p className="note">{t("onboarding.privacy")}</p>

          {errorText && <p className="error" role="alert">{errorText}</p>}

          <button type="button" disabled={busy || data.children.length === 0} onClick={finish}>
            {busy ? t("onboarding.saving") : t("onboarding.finish")}
          </button>
        </>
      )}

      {step !== "child" && errorText && <p className="error" role="alert">{errorText}</p>}
    </main>
  );
}