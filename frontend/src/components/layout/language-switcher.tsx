"use client";

import { LANGUAGE_OPTIONS, useI18n } from "@/hooks/use-i18n";
import { useChangeLanguage } from "@/hooks/use-session";
import { cn } from "@/lib/utils";

export function LanguageSwitcher({ className }: { className?: string }) {
  const { t, language } = useI18n();
  const change = useChangeLanguage();
  return (
    <div role="group" aria-label={t("common.language")} className={cn("inline-flex rounded-full bg-muted p-1", className)}>
      {LANGUAGE_OPTIONS.map((option) => (
        <button
          key={option.code}
          type="button"
          lang={option.code}
          aria-pressed={language === option.code}
          onClick={() => change(option.code)}
          className={cn(
            "rounded-full px-2.5 py-1 text-xs font-semibold text-muted-foreground transition-colors",
            language === option.code && "bg-card text-foreground shadow-sm",
          )}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
