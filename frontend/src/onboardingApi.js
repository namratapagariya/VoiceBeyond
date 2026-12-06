// Why: every onboarding request in one file; pages never write URLs by hand.
import { apiFetch } from "./api";

const A = { auth: true };
export const getOnboarding = () => apiFetch("/api/onboarding/me", A);
export const saveLevel = (level) =>
  apiFetch("/api/onboarding/level", { method: "PUT", body: { level }, ...A });
export const getPlacement = () => apiFetch("/api/onboarding/placement", A);
export const savePlacement = (answers) =>
  apiFetch("/api/onboarding/placement", { method: "POST", body: { answers }, ...A });
export const addChild = (child) =>
  apiFetch("/api/onboarding/children", { method: "POST", body: child, ...A });
export const removeChild = (id) =>
  apiFetch(`/api/onboarding/children/${id}`, { method: "DELETE", ...A });
export const completeOnboarding = () =>
  apiFetch("/api/onboarding/complete", { method: "POST", ...A });