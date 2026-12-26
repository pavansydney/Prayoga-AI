"use client";

import { useQuery } from "@tanstack/react-query";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";

/** Contextual progress panel shown beside the learning area on wide screens. */
export function TodayPanel() {
  const { t } = useI18n();
  const { data } = useQuery({ queryKey: ["growth", "mine"], queryFn: () => api.growth(false) });
  const today = data?.weekly.at(-1);
  const score = data?.overall.transfer_score;

  return (
    <aside className="surface space-y-4 p-5" aria-label={t("today.title")}>
      <h2 className="text-sm font-bold">{t("today.title")}</h2>
      <dl className="grid grid-cols-2 gap-3">
        <div className="rounded-2xl bg-muted p-3">
          <dt className="text-xs text-muted-foreground">{t("today.attempts")}</dt>
          <dd className="font-heading text-2xl font-bold">{today?.attempts ?? "–"}</dd>
        </div>
        <div className="rounded-2xl bg-muted p-3">
          <dt className="text-xs text-muted-foreground">{t("today.correct")}</dt>
          <dd className="font-heading text-2xl font-bold text-success-ink">{today?.correct ?? "–"}</dd>
        </div>
      </dl>
      <div className="rounded-2xl bg-secondary p-3">
        <p className="text-xs text-secondary-foreground">{t("today.transfer")}</p>
        <p className="font-heading text-2xl font-bold text-primary">{score ?? "–"}</p>
        {score == null && <p className="text-xs text-muted-foreground">{t("today.notEnough")}</p>}
      </div>
      <p className="text-xs text-muted-foreground">{t("today.break")}</p>
    </aside>
  );
}
