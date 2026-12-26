"use client";

import { useCallback } from "react";
import { en, type MessageKey } from "@/locales/en";
import { hi } from "@/locales/hi";
import { te } from "@/locales/te";
import { useLanguage } from "@/stores/preferences";
import type { Language } from "@/types/api";

const CATALOGS = { "en-IN": en, "te-IN": te, "hi-IN": hi };

export const LANGUAGE_OPTIONS: { code: Language; label: string }[] = [
  { code: "en-IN", label: "English" },
  { code: "te-IN", label: "తెలుగు" },
  { code: "hi-IN", label: "हिन्दी" },
];

export function useI18n() {
  const language = useLanguage();
  const t = useCallback(
    (key: MessageKey, params?: Record<string, string | number>) => {
      let text = CATALOGS[language][key] ?? en[key];
      for (const [name, value] of Object.entries(params ?? {})) text = text.replace(`{${name}}`, String(value));
      return text;
    },
    [language],
  );
  return { t, language };
}
