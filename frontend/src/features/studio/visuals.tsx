import { CheckCircle2, CircleDashed, CircleDot } from "lucide-react";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import type { Challenge, Journey } from "@/types/api";

export type Mood = "idle" | "listening" | "thinking" | "happy";

/** The PRAYOGA companion: a small flask with a face. */
export function Companion({ mood, className }: { mood: Mood; className?: string }) {
  return (
    <svg viewBox="0 0 96 96" className={cn("size-20", className)} aria-hidden="true">
      <circle cx="48" cy="52" r="40" className="fill-secondary" />
      <path d="M40 14h16v18l18 34a10 10 0 0 1-9 15H31a10 10 0 0 1-9-15l18-34z" className="fill-card stroke-primary" strokeWidth="4" strokeLinejoin="round" />
      <path d="M28 62h40l5 9a6 6 0 0 1-5 8H28a6 6 0 0 1-5-8z" className="fill-teal/80" />
      <path d="M36 14h24" className="stroke-primary" strokeWidth="5" strokeLinecap="round" />
      {mood === "happy" ? (
        <g className="stroke-navy dark:stroke-white" strokeWidth="3" strokeLinecap="round" fill="none">
          <path d="M36 52q4-5 8 0M52 52q4-5 8 0" />
          <path d="M40 60q8 8 16 0" />
        </g>
      ) : (
        <g className="fill-navy dark:fill-white">
          <circle cx="40" cy="52" r={mood === "listening" ? 4.5 : 3.5} />
          <circle cx="56" cy="52" r={mood === "listening" ? 4.5 : 3.5} />
          {mood === "thinking" ? <circle cx="48" cy="62" r="2.5" /> : <path d="M42 60q6 5 12 0" className="fill-none stroke-navy dark:stroke-white" strokeWidth="3" strokeLinecap="round" />}
        </g>
      )}
      {mood === "thinking" && (
        <g className="fill-orange">
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={70 + i * 9} cy={24 - i * 6} r={3 + i} className="animate-pulse" style={{ animationDelay: `${i * 200}ms` }} />
          ))}
        </g>
      )}
      {mood === "listening" && (
        <g className="stroke-orange" strokeWidth="3" fill="none" strokeLinecap="round">
          <path d="M80 40q6 8 0 16M87 34q10 14 0 28" className="animate-pulse" />
        </g>
      )}
    </svg>
  );
}

/** The numbers in the story, styled like the setting: a scoreboard, price tags or cards. */
export function Givens({ challenge }: { challenge: Challenge }) {
  const scoreboard = challenge.context_key === "cricket";
  const price = challenge.context_key === "shopping";
  return (
    <dl className={cn("grid grid-cols-2 gap-2 rounded-2xl p-3 sm:grid-cols-4", scoreboard ? "bg-navy text-white" : "bg-muted")}>
      {challenge.givens.map((given) => (
        <div
          key={given.key}
          className={cn(
            "rounded-xl px-3 py-2 text-center",
            scoreboard ? "bg-white/10" : "bg-card",
            price && "border-2 border-dashed border-orange/50",
          )}
        >
          <dt className={cn("text-xs font-semibold", scoreboard ? "text-slate-300" : "text-muted-foreground")}>{given.label}</dt>
          <dd className={cn("font-heading text-2xl font-extrabold tabular-nums", scoreboard && "text-orange")}>{given.value}</dd>
        </div>
      ))}
    </dl>
  );
}

/** Where this idea has been tried. A record of situations, not a mastery claim. */
export function JourneyStrip({ journey }: { journey: Journey }) {
  const { t } = useI18n();
  return (
    <section aria-label={t("studio.journey", { concept: journey.concept })} className="surface p-4">
      <h2 className="text-sm font-bold">{t("studio.journey", { concept: journey.concept })}</h2>
      <ol className="mt-3 grid grid-cols-2 gap-2 pb-1 sm:grid-cols-3 lg:grid-cols-5">
        {journey.steps.map((step) => {
          const Icon = step.status === "solved" ? CheckCircle2 : step.current ? CircleDot : CircleDashed;
          return (
            <li
              key={step.context}
              aria-current={step.current ? "step" : undefined}
              className={cn(
                "flex min-w-24 shrink-0 flex-col items-center gap-1 rounded-2xl border p-2 text-center text-xs font-semibold",
                step.current && "border-primary bg-secondary text-primary",
                step.status === "solved" && "text-success-ink",
              )}
            >
              <Icon className="size-5" aria-hidden="true" />
              {t(`studio.context.${step.context}`)}
              <span className="text-xs font-normal">
                {step.method ? t(`studio.method.${step.method}`) : t(`studio.step.${step.status}`)}
              </span>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
