"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { ArrowRight, CheckCircle2, Circle, Footprints } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useI18n } from "@/hooks/use-i18n";
import { api, type Encounter } from "@/services/api";
import { aiErrorKey } from "./errors";

function Entry({ step }: { step: Encounter }) {
  const { t } = useI18n();
  return (
    <li className="flex flex-wrap items-center justify-between gap-2 py-2 text-sm">
      <span>{step.setting} · {t("path.level")} {step.difficulty}</span>
      <span className={step.outcome === "independent" ? "font-bold text-teal-ink" : "font-medium"}>
        {t(`path.${step.outcome}`)}
      </span>
    </li>
  );
}

const UNDERSTOOD = ["independent", "assisted", "unchecked"];

export function SkillPassport({ concept }: { concept?: string }) {
  const { t, language } = useI18n();
  const query = useQuery({queryKey:["passport", language], queryFn: api.passport});
  const skills = query.data?.filter(s => !concept || s.concept === concept);
  if (query.isError) return <Button variant="outline" onClick={() => query.refetch()}>{t("path.passport")} ↻</Button>;
  if (!skills?.length) {
    return concept || !query.data ? null
      : <Link href="/ask" className="surface block p-5 font-semibold text-primary">{t("skill.empty")} →</Link>;
  }
  return (
    <section className="surface space-y-4 p-5">
      <h2 className="flex items-center gap-2 text-lg font-extrabold"><Footprints aria-hidden className="text-primary" />{t("path.passport")}</h2>
      <p className="text-sm text-muted-foreground">{t("path.criteria")}</p>
      {skills.map(skill => {
        const steps = [skill.baseline, ...skill.checks];
        const milestones = [
          ["skill.understand", steps.some(s => UNDERSTOOD.includes(s.outcome))],
          ["skill.explain", steps.some(s => s.outcome === "independent")],
          ["skill.apply", skill.independent >= 1],
          ["skill.again", skill.demonstrated],
        ] as const;
        return (
        <article className="space-y-3 rounded-2xl border p-4" key={skill.concept}>
          <header className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="font-bold">{skill.topic}</h3>
            {skill.demonstrated && <span className="flex items-center gap-1 rounded-full bg-secondary px-3 py-1 text-sm font-bold text-teal-ink">
              <CheckCircle2 size={16} aria-hidden />{t("path.transfer")}
            </span>}
          </header>
          <ul className="space-y-2">
            {milestones.map(([key, reached]) => (
              <li key={key} className={`flex items-center gap-2 text-sm font-semibold ${reached ? "" : "text-muted-foreground"}`}>
                {reached ? <CheckCircle2 size={18} className="text-success-ink" aria-hidden />
                  : <Circle size={18} aria-hidden />}
                {t(key)}<span className="sr-only">{reached ? " ✓" : " –"}</span>
              </li>
            ))}
          </ul>
          <details className="text-sm">
            <summary className="cursor-pointer font-semibold text-primary">
              {t("path.after")} <span className="text-teal-ink">{skill.independent} / {skill.checks.length}</span>
            </summary>
            <p className="pt-2 text-xs font-bold text-muted-foreground">{t("path.before")}</p>
            <ul><Entry step={skill.baseline} /></ul>
            {skill.checks.length > 0 && <ul className="divide-y">{skill.checks.map(s => <Entry key={s.id} step={s} />)}</ul>}
          </details>
          {!skill.demonstrated && !concept && (
            <Link href={`/ask?concept=${skill.concept}`} className="block rounded-full bg-primary px-4 py-2 text-center text-sm font-bold text-primary-foreground">
              {t("skill.next")} →
            </Link>
          )}
        </article>
        );
      })}
    </section>
  );
}

export function Mission({ id, busy, onMove }: { id: string; busy: boolean; onMove: (values: string) => void }) {
  const { t } = useI18n();
  const [values, setValues] = useState({measure_a:"", measure_b:""});
  const ready = Number(values.measure_a) > 0 && Number(values.measure_b) > 0 && Number(values.measure_a) !== Number(values.measure_b);
  const plan = useMutation({mutationFn: () => api.roadmap(id)});
  return (
    <section className="space-y-3 rounded-3xl bg-secondary p-4">
      <h3 className="font-bold">{t("path.roadmap")} · Sarvam 105B</h3>
      {!plan.data && <Button className="h-auto min-h-11 whitespace-normal rounded-full" disabled={busy || plan.isPending}
        onClick={() => plan.mutate()}>{t(plan.isPending ? "studio.creating" : "path.create")}</Button>}
      {plan.error && <p role="alert">{t(aiErrorKey(plan.error))}</p>}
      {plan.data && (
        <form className="space-y-3" onSubmit={event => {
          event.preventDefault();
          if (!busy && ready && plan.data) onMove(
            `${plan.data.measure_a}: ${Number(values.measure_a)}, ${plan.data.measure_b}: ${Number(values.measure_b)}`
          );
        }}>
          {(["focus", "practice", "mission"] as const).map((item, i) =>
            <div key={item} className="flex items-start gap-3 text-sm">
              <span className="grid size-7 shrink-0 place-items-center rounded-full bg-navy font-bold text-white">{i+1}</span>
              <p><strong className="block text-teal-ink">{t(`path.${item}`)}</strong>{plan.data[item]}</p>
            </div>
          )}
          <p className="text-sm">{t("path.measure")}</p>
          <div className="grid gap-3 sm:grid-cols-2">
            {(["measure_a","measure_b"] as const).map(key =>
              <label key={key} className="space-y-2 text-sm font-semibold">{plan.data[key]}
                <Input className="bg-card" type="number" inputMode="decimal" min="0.000001" step="0.000001" max={10000000}
                  required value={values[key]} onChange={e => setValues({...values, [key]:e.target.value})} />
              </label>
            )}
          </div>
          <Button type="submit" disabled={busy || !ready} className="h-auto min-h-11 w-full whitespace-normal rounded-full">
            {t(busy ? "studio.creating" : "path.try")}<ArrowRight aria-hidden />
          </Button>
        </form>
      )}
    </section>
  );
}
