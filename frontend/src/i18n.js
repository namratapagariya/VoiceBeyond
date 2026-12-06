// Why: all screen text comes from translation files, never from JSX.
// Starts in the remembered language and loads all 3 text files.
import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en.json";
import hi from "./locales/hi.json";
import mr from "./locales/mr.json";
import { LANG_STORAGE_KEY, isSupported } from "./languages";

const saved = localStorage.getItem(LANG_STORAGE_KEY);

i18n.use(initReactI18next).init({
  resources: {
    en: { translation: en },
    hi: { translation: hi },
    mr: { translation: mr },
  },
  lng: isSupported(saved) ? saved : "en", // remembered choice, else English
  fallbackLng: "en",                      // missing key -> show English
  interpolation: { escapeValue: false },  // React already escapes output
});

// Why: browsers and screen readers use <html lang> to pick fonts and pronunciation.
document.documentElement.lang = i18n.language;
i18n.on("languageChanged", (lng) => {
  document.documentElement.lang = lng;
});

export default i18n;