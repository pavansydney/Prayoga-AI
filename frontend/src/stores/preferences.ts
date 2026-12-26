"use client";

import { useSyncExternalStore } from "react";
import type { Language } from "@/types/api";

type Theme = "light" | "dark";

const KEYS = { token: "prayoga.token", language: "prayoga.language", theme: "prayoga.theme" } as const;
const listeners = new Set<() => void>();
// Fallback when storage is blocked, e.g. some private browsing modes.
const memory = new Map<string, string>();

function read(key: string): string | null {
  try {
    return window.localStorage.getItem(key) ?? memory.get(key) ?? null;
  } catch {
    return memory.get(key) ?? null;
  }
}

function write(key: string, value: string | null) {
  if (value === null) memory.delete(key);
  else memory.set(key, value);
  try {
    if (value === null) window.localStorage.removeItem(key);
    else window.localStorage.setItem(key, value);
  } catch {}
  listeners.forEach((notify) => notify());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  window.addEventListener("storage", listener);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", listener);
  };
}

export const getToken = () => (typeof window === "undefined" ? null : read(KEYS.token));
export const setToken = (token: string | null) => write(KEYS.token, token);
export const setLanguage = (language: Language) => write(KEYS.language, language);

export function setTheme(theme: Theme) {
  document.documentElement.classList.toggle("dark", theme === "dark");
  write(KEYS.theme, theme);
}

/** `undefined` until the browser has been checked, then the token or null. */
export function useToken(): string | null | undefined {
  return useSyncExternalStore(
    subscribe,
    () => read(KEYS.token),
    () => undefined,
  );
}

export function useLanguage(): Language {
  return useSyncExternalStore<Language>(
    subscribe,
    () => {
      const value = read(KEYS.language);
      return value === "te-IN" || value === "hi-IN" ? value : "en-IN";
    },
    () => "en-IN",
  );
}

export function useTheme(): Theme {
  return useSyncExternalStore<Theme>(
    subscribe,
    () => (read(KEYS.theme) === "dark" ? "dark" : "light"),
    () => "light",
  );
}

/** Runs before first paint so dark mode does not flash. */
export const THEME_SCRIPT = `try{if(localStorage.getItem("${KEYS.theme}")==="dark")document.documentElement.classList.add("dark")}catch(e){}`;
