"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import { ComparisonRadar, WeeklyChart } from "@/features/growth/charts";
import { TalkLink } from "@/features/studio/talk-link";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import type { Growth, Mastery, Named } from "@/types/api";

export function GrowthDashboard({ data }: { data: Growth }) {
  const { t } = useI18n();
  const { overall } = data;

  return (
    <div className="space-y-5">
      <TalkLink />
      <section className="surface grid gap-5 p-5 sm:grid-cols-[auto_1fr] sm:items-center">
        <ScoreRing score={overall.transfer_score} label={t("growth.transfer")} />
        <div className="space-y-3">
          <h2 className="text-lg font-bold">{t("growth.transfer")}</h2>
          {overall.transfer_score === null && <p className="text-sm">{t("growth.transferEmpty")}</p>}
          <Meter label={t("growth.academic")} value={overall.academic_accuracy} tone="bg-primary" />
          <Meter label={t("growth.practical")} value={overall.practical_accuracy} tone="bg-orange" />
          {overall.knowledge_gap !== null && overall.knowledge_gap > 0 && (
            <p className="text-sm font-semibold text-orange-ink">{t("growth.gap", { n: overall.knowledge_gap })}</p>
          )}
          <p className="text-xs text-muted-foreground">{t("growth.experimental")}</p>
        </div>
      </section>

      <dl className="grid grid-cols-3 gap-3 text-center">
        {[
          [t("growth.explored"), data.concepts_explored],
          [t("growth.missions"), data.missions_completed],
          [t("growth.subjects"), data.subjects.length],
        ].map(([label, value]) => (
          <div key={label} className="surface flex flex-col-reverse justify-end p-3">
            <dt className="text-xs text-muted-foreground">{label}</dt>
            <dd className="font-heading text-2xl font-extrabold">{value}</dd>
          </div>
        ))}
      </dl>
      {data.subjects.length > 0 && (
        <p className="text-center text-sm text-muted-foreground">{data.subjects.map((s) => s.name).join(" · ")}</p>
      )}

      <Panel title={t("growth.radar")}>
        {data.concepts.length >= 3 ? (
          <ComparisonRadar concepts={data.concepts} />
        ) : (
          <p className="text-sm text-muted-foreground">{t("growth.radarNeed")}</p>
        )}
      </Panel>

      <Panel title={t("growth.weekly")}>
        <WeeklyChart weekly={data.weekly} />
      </Panel>

      {data.concepts.length > 0 && (
        <>
          <Panel title={t("growth.heatmap")}>
            <Heatmap concepts={data.concepts} />
          </Panel>
          <Panel title={t("growth.details")}>
            <ul className="divide-y">
              {data.concepts.map((c) => (
                <ConceptRow key={c.concept.id} mastery={c} linked />
              ))}
            </ul>
          </Panel>
        </>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <Chips title={t("growth.strengths")} items={data.strengths} empty={t("growth.strengthsEmpty")} tone="bg-success/15 text-success-ink" />
        <Chips title={t("growth.improve")} items={data.improvements} empty={t("growth.improveEmpty")} tone="bg-orange/15 text-orange-ink" />
      </div>

      {data.recommended.length > 0 && (
        <Panel title={t("growth.recommended")}>
          <ul className="space-y-2">
            {data.recommended.map((c) => (
              <li key={c.id}>
                <Link href={`/challenge/${c.id}`} className="block rounded-2xl bg-muted p-3 font-semibold">
                  {c.title}
                  <span className="block text-xs font-normal text-muted-foreground">{c.concept.name}</span>
                </Link>
              </li>
            ))}
          </ul>
        </Panel>
      )}
      {data.recommended_missions.length > 0 && (
        <Panel title={t("growth.recommendedMissions")}>
          <ul className="space-y-2">
            {data.recommended_missions.map((m) => (
              <li key={m.id}>
                <Link href={`/missions/${m.id}`} className="block rounded-2xl bg-muted p-3 font-semibold">
                  {m.name}
                </Link>
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </div>
  );
}

function Panel({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="surface space-y-3 p-5">
      <h2 className="text-lg font-bold">{title}</h2>
      {children}
    </section>
  );
}

function ScoreRing({ score, label }: { score: number | null; label: string }) {
  const radius = 52;
  const length = 2 * Math.PI * radius;
  return (
    <div className="relative mx-auto size-32" role="img" aria-label={`${label}: ${score ?? "–"}`}>
      <svg viewBox="0 0 128 128" className="size-full -rotate-90" aria-hidden="true">
        <circle cx="64" cy="64" r={radius} fill="none" stroke="var(--muted)" strokeWidth="12" />
        {score !== null && (
          <motion.circle
            cx="64"
            cy="64"
            r={radius}
            fill="none"
            stroke="var(--teal)"
            strokeWidth="12"
            strokeLinecap="round"
            strokeDasharray={length}
            initial={{ strokeDashoffset: length }}
            animate={{ strokeDashoffset: length * (1 - score / 100) }}
          />
        )}
      </svg>
      <span className="absolute inset-0 grid place-items-center font-heading text-3xl font-extrabold" aria-hidden="true">
        {score ?? "–"}
      </span>
    </div>
  );
}

function Meter({ label, value, tone }: { label: string; value: number | null; tone: string }) {
  const { t } = useI18n();
  return (
    <div>
      <div className="flex justify-between text-sm font-semibold">
        <span>{label}</span>
        <span>{value === null ? t("growth.noData") : `${value}%`}</span>
      </div>
      <div className="mt-1 h-2 overflow-hidden rounded-full bg-muted" aria-hidden="true">
        <motion.div className={cn("h-full rounded-full", tone)} initial={{ width: 0 }} animate={{ width: `${value ?? 0}%` }} />
      </div>
    </div>
  );
}

function Heatmap({ concepts }: { concepts: Mastery[] }) {
  const { t } = useI18n();
  const columns = [
    ["growth.col.academic", (c: Mastery) => c.academic_accuracy],
    ["growth.col.familiar", (c: Mastery) => c.familiar_accuracy],
    ["growth.col.unfamiliar", (c: Mastery) => c.unfamiliar_accuracy],
    ["growth.col.reasoning", (c: Mastery) => c.reasoning_quality],
    ["growth.col.transfer", (c: Mastery) => c.transfer_score],
  ] as const;
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-separate border-spacing-0.5 text-center text-[0.7rem] sm:border-spacing-1 sm:text-xs">
        <thead>
          <tr>
            <th scope="col" className="text-left font-semibold">
              {t("growth.concept")}
            </th>
            {columns.map(([key]) => (
              <th key={key} scope="col" className="font-semibold">
                {t(key)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {concepts.map((c) => (
            <tr key={c.concept.id}>
              <th scope="row" className="max-w-20 text-left font-medium sm:max-w-28">
                {c.concept.name}
              </th>
              {columns.map(([key, get]) => {
                const value = get(c);
                return (
                  <td
                    key={key}
                    className={cn("h-10 min-w-8 rounded-lg font-bold sm:min-w-11", value === null ? "bg-muted text-muted-foreground" : "text-foreground")}
                    style={value === null ? undefined : { background: `color-mix(in srgb, var(--teal) ${10 + value * 0.55}%, var(--card))` }}
                  >
                    {value ?? "–"}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function ConceptRow({ mastery, linked }: { mastery: Mastery; linked: boolean }) {
  const { t } = useI18n();
  return (
    <li className="space-y-1 py-3 first:pt-0 last:pb-0">
      <div className="flex items-center justify-between gap-2">
        {linked ? (
          <Link href={`/ask?concept=${mastery.concept.id}`} className="font-bold text-primary">
            {mastery.concept.name}
          </Link>
        ) : (
          <span className="font-bold">{mastery.concept.name}</span>
        )}
        <span className="text-xs text-muted-foreground">{t("growth.evidence", { n: mastery.evidence_count })}</span>
      </div>
      {mastery.missing.length > 0 && (
        <p className="text-sm text-muted-foreground">
          {t("growth.needPrefix")} {mastery.missing.map((m) => t(`growth.need.${m}`)).join(", ")}
        </p>
      )}
      {mastery.misconceptions.length > 0 && (
        <div className="rounded-2xl bg-orange/10 p-3 text-sm">
          <p className="font-bold">{t("growth.mixups")}</p>
          <ul>
            {mastery.misconceptions.map((m) => (
              <li key={m.code}>{m.feedback}</li>
            ))}
          </ul>
        </div>
      )}
    </li>
  );
}

function Chips({ title, items, empty, tone }: { title: string; items: Named[]; empty: string; tone: string }) {
  return (
    <Panel title={title}>
      {items.length ? (
        <ul className="flex flex-wrap gap-2">
          {items.map((item) => (
            <li key={item.id} className={cn("rounded-full px-3 py-1 text-sm font-semibold", tone)}>
              {item.name}
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-muted-foreground">{empty}</p>
      )}
    </Panel>
  );
}
