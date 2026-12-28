"use client";

import { useState } from "react";
import { FlaskConical, RotateCcw } from "lucide-react";
import { useI18n } from "@/hooks/use-i18n";
import type { Challenge, Experiment } from "@/types/api";

type Direction = "up" | "down" | "same";

export function ExperimentLab({ series, challenge }: { series: Experiment[]; challenge: Challenge }) {
  const { t } = useI18n();
  const [choice, setChoice] = useState(0);
  const [round, setRound] = useState(0);
  const active = series[choice];
  return (
    <section className="space-y-4 rounded-3xl bg-navy p-5 text-white">
      <header className="flex items-center gap-2 text-lg font-bold">
        <FlaskConical className="size-5 text-orange" aria-hidden />{t("lab.title")}
      </header>
      <p className="text-sm text-white/85">{t("lab.instructions")}</p>
      {series.length > 1 && (
        <div className="flex flex-wrap gap-2">
          {series.map(({ index }, i) => (
            <button key={index} aria-pressed={choice === i} onClick={() => setChoice(i)}
              className="min-h-11 rounded-full border border-white/35 px-4 text-sm font-semibold aria-pressed:bg-white aria-pressed:text-navy">
              {challenge.givens[index].label}
            </button>
          ))}
        </div>
      )}
      <Trial key={choice + "-" + round} experiment={active} challenge={challenge} reset={() => setRound(round + 1)} />
    </section>
  );
}

function Trial({ experiment, challenge, reset }: { experiment: Experiment; challenge: Challenge; reset: () => void }) {
  const { t } = useI18n();
  const { index, points } = experiment;
  const given = challenge.givens[index];
  const base = points.find((p) => p.x === Number(given.value))!;
  const ends = [points.length - 1, 0];
  const target = ends.find((i) => points[i].y !== base.y) ?? points.findIndex((p) => p.y !== base.y);
  const [position, setPosition] = useState(target);
  const [prediction, predict] = useState<Direction | null>(null);
  const current = points[position];
  const expected = points[target].y > base.y ? "up" : "down";
  const max = Math.max(...points.map((p) => p.y));
  const unit = challenge.unit ?? "";
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-2xl bg-white/10 p-4">
        <span className="font-semibold">{given.label}</span>
        <strong className="text-xl tabular-nums">{base.x} → <span className="text-orange">{current.x}</span></strong>
      </div>
      {!prediction ? (
        <>
          <p className="font-semibold">{t("lab.predict")}</p>
          <div className="grid grid-cols-3 gap-2">
            {(["up", "same", "down"] as const).map((direction, i) => (
              <button key={direction} onClick={() => predict(direction)}
                className="min-h-14 rounded-xl bg-white px-1 py-2 text-sm font-bold text-navy hover:bg-orange">
                <span aria-hidden className="block text-lg">{["↑", "=", "↓"][i]}</span>
                {t(`lab.${direction}`)}
              </button>
            ))}
          </div>
        </>
      ) : (
        <>
          <p role="status" className="font-bold text-orange">
            {t(prediction === expected ? "lab.correct" : "lab.compare")} {base.x} → {points[target].x}
            {" · "}{base.y} → {points[target].y} {unit}
          </p>
          <div aria-live="polite" className="space-y-3">
            {[base, current].map((point, i) => (
              <div key={i}>
                <div className="mb-1 flex justify-between gap-2 text-sm">
                  <span>{t(i ? "lab.now" : "lab.original")}</span>
                  <strong className="tabular-nums">{point.exact ? "" : "≈ "}{point.y} {unit}</strong>
                </div>
                <div className="h-3 overflow-hidden rounded-full bg-white/10">
                  <div className={`h-full rounded-full motion-safe:transition-all ${i ? "bg-orange" : "bg-white/70"}`}
                    style={{ width: (100 * point.y / max) + "%" }} />
                </div>
              </div>
            ))}
          </div>
          <p className="break-words rounded-xl bg-white/10 px-3 py-2 font-mono text-sm">
            {current.formula} {current.exact ? "=" : "≈"} {current.y} {unit}
          </p>
          <label className="block text-sm font-semibold">
            {t("lab.slide", { label: given.label })}
            <input className="block h-11 w-full accent-orange" type="range" min={0} max={points.length - 1}
              value={position} aria-valuetext={String(current.x)} onChange={(e) => setPosition(Number(e.target.value))} />
          </label>
          <button className="flex min-h-11 items-center gap-2 text-sm font-bold underline" onClick={reset}>
            <RotateCcw className="size-4" aria-hidden />{t("lab.again")}
          </button>
        </>
      )}
    </div>
  );
}
