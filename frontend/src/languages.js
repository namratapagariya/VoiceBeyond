// Why: one list used by the menu AND the server-save helper.
// "label" is written in its own script and is never translated.
export const LANGUAGES = [
  { code: "en", label: "English" },
  { code: "hi", label: "हिन्दी" },
  { code: "mr", label: "मराठी" },
];

export const LANG_STORAGE_KEY = "vb_lang";

export function isSupported(code) {
  return LANGUAGES.some((l) => l.code === code);
}