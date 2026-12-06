// Why: a custom dropdown, because the open list of a native <select> cannot be styled.
// Still accessible: keyboard (arrows, Enter, Esc) and screen-reader roles are handled.
import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { apiFetch, tokenStore } from "../api";
import { LANGUAGES, LANG_STORAGE_KEY } from "../languages";

export default function LanguageSwitcher() {
  const { i18n, t } = useTranslation();
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0); // highlighted row while the list is open
  const wrapRef = useRef(null);
  const triggerRef = useRef(null);
  const listRef = useRef(null);

  const currentIndex = Math.max(0, LANGUAGES.findIndex((l) => l.code === i18n.language));
  const current = LANGUAGES[currentIndex];

  // Close when the user clicks anywhere outside the menu.
  useEffect(() => {
    if (!open) return;
    function onDown(e) {
      if (!wrapRef.current?.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", onDown);
    return () => document.removeEventListener("mousedown", onDown);
  }, [open]);

  // When the list opens, move keyboard focus into it.
  useEffect(() => {
    if (open) listRef.current?.focus();
  }, [open]);

  function openList() {
    setActive(currentIndex);
    setOpen(true);
  }

  async function choose(code) {
    setOpen(false);
    triggerRef.current?.focus();

    // 1. Switch the screen immediately, without waiting for the server.
    await i18n.changeLanguage(code);

    // 2. Remember it for the next visit (works when logged out too).
    try {
      localStorage.setItem(LANG_STORAGE_KEY, code);
    } catch {
      /* storage blocked: the screen still changed */
    }

    // 3. If logged in, save it in the database as well.
    if (!tokenStore.get()) return;
    try {
      await apiFetch("/api/users/me/language", {
        method: "PATCH",
        body: { language: code },
        auth: true,
      });
    } catch {
      /* the screen already changed; a failed save is not fatal */
    }
  }

  function onListKeyDown(e) {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setActive((i) => (i + 1) % LANGUAGES.length);
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setActive((i) => (i - 1 + LANGUAGES.length) % LANGUAGES.length);
    } else if (e.key === "Home") {
      e.preventDefault();
      setActive(0);
    } else if (e.key === "End") {
      e.preventDefault();
      setActive(LANGUAGES.length - 1);
    } else if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      choose(LANGUAGES[active].code);
    } else if (e.key === "Escape" || e.key === "Tab") {
      setOpen(false);
      triggerRef.current?.focus();
    }
  }

  return (
    <div className="lang-menu" ref={wrapRef}>
      <button
        type="button"
        ref={triggerRef}
        className="lang-trigger"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-label={t("language.label")}
        onClick={() => (open ? setOpen(false) : openList())}
      >
        {/* globe icon: purely decorative */}
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
             strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="10" />
          <path d="M2 12h20" />
          <path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20z" />
        </svg>
        <span>{current.label}</span>
        <span className="lang-chevron" aria-hidden="true" />
      </button>

      {open && (
        <ul
          className="lang-list"
          role="listbox"
          tabIndex={-1}
          ref={listRef}
          aria-label={t("language.label")}
          aria-activedescendant={`lang-opt-${LANGUAGES[active].code}`}
          onKeyDown={onListKeyDown}
        >
          {LANGUAGES.map((l, i) => (
            <li
              key={l.code}
              id={`lang-opt-${l.code}`}
              role="option"
              aria-selected={l.code === current.code}
              className={i === active ? "is-active" : ""}
              onMouseEnter={() => setActive(i)}
              onClick={() => choose(l.code)}
            >
              <span>{l.label}</span>
              {l.code === current.code && <span className="lang-check" aria-hidden="true">✓</span>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}