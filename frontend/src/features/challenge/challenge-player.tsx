"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowRight, Bookmark, BookmarkCheck, CheckCircle2, Lightbulb, RotateCcw } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { ConceptArt, ShadowScene } from "@/components/illustrations/concept-art";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SpeakButton } from "@/features/challenge/speak-button";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api, ApiError } from "@/services/api";
import type { AttemptResult, Challenge, Option, ReasoningResult, RevealResult, Source } from "@/types/api";

interface Props {
  challenge: Challenge;
  source: Source;
  showArt?: boolean;
  /** Offered after the challenge is resolved; omit to hide the follow-up button. */
  onNext?: (challengeId: string) => void;
  onResolved?: () => void;
  headingLevel?: "h1" | "h2";
}

export function ChallengePlayer({ challenge, source, showArt = true, onNext, onResolved, headingLevel = "h2" }: Props) {
  const { t, language } = useI18n();
  const client = useQueryClient();
  const Heading = headingLevel;

  const [initialStatus] = useState(challenge.status);
  const [choice, setChoice] = useState<string | null>(null);
  const [text, setText] = useState("");
  const [unit, setUnit] = useState(challenge.unit ?? "");
  const [slider, setSlider] = useState(challenge.slider?.start ?? 0);
  const [hints, setHints] = useState(challenge.hints);
  const [saved, setSaved] = useState(challenge.saved);
  const [result, setResult] = useState<AttemptResult | null>(null);
  const [revealed, setRevealed] = useState<RevealResult | null>(null);
  const [reasoned, setReasoned] = useState<ReasoningResult | null>(null);

  const refreshProgress = () => client.invalidateQueries({ queryKey: ["growth"] });
  const isChoice = challenge.answer_type === "mcq" || challenge.answer_type === "prediction";
  const answer = isChoice ? (choice ?? "") : challenge.answer_type === "slider" ? String(slider) : text.trim();

  const attempt = useMutation({
    mutationFn: () =>
      api.attempt(challenge.id, answer, challenge.unit_choices.length ? unit : undefined, source),
    onSuccess: (data) => {
      setResult(data);
      setHints(data.hints);
      refreshProgress();
      if (data.correct || challenge.answer_type === "prediction") onResolved?.();
    },
  });
  const hint = useMutation({
    mutationFn: () => api.hint(challenge.id),
    onSuccess: (data) => setHints(data.hints),
  });
  const reveal = useMutation({
    mutationFn: () => api.reveal(challenge.id),
    onSuccess: (data) => {
      setRevealed(data);
      refreshProgress();
      onResolved?.();
    },
  });
  const reasoning = useMutation({
    mutationFn: (optionId: string) => api.reasoning(challenge.id, optionId),
    onSuccess: (data) => {
      setReasoned(data);
      refreshProgress();
    },
  });
  const save = useMutation({
    mutationFn: (value: boolean) => api.setSaved(challenge.id, value),
    onMutate: (value) => setSaved(value),
    onError: (_e, value) => setSaved(!value),
    onSuccess: () => client.invalidateQueries({ queryKey: ["saved"] }),
  });

  const resolved = Boolean(revealed || result?.correct || (challenge.answer_type === "prediction" && result));
  const explanation = reasoned?.explanation ?? revealed?.explanation ?? result?.explanation;
  const nextId = reasoned?.next_challenge_id ?? revealed?.next_challenge_id ?? result?.next_challenge_id;
  const pendingReasoning = result?.reasoning && !reasoned;
  const error = attempt.error ?? hint.error ?? reveal.error ?? reasoning.error;

  const errorMessage = (e: Error) => {
    if (e.message === "network") return t("common.offline");
    const invalidNumber = e instanceof ApiError && e.status === 422 && challenge.answer_type === "numeric";
    return t(invalidNumber ? "validation.number" : "common.error");
  };

  return (
    <article className="surface overflow-hidden">
      {showArt && (
        <div className="relative">
          {challenge.answer_type === "slider" && challenge.concept.id === "light-shadows" ? (
            <ShadowScene hour={slider} className="aspect-video max-h-60 w-full" />
          ) : (
            <ConceptArt concept={challenge.concept.id} challenge={challenge.id} className="aspect-video max-h-60 w-full" />
          )}
          <Badge className="absolute top-3 left-3 h-6 bg-navy/85 px-3 text-white">
            {t(`challenge.context.${challenge.context_type}`)}
          </Badge>
        </div>
      )}

      <div className="space-y-4 p-5 sm:p-6">
        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold text-muted-foreground">
          {!showArt && <span>{t(`challenge.context.${challenge.context_type}`)} ·</span>}
          <span className="text-teal-ink">{challenge.subject.name}</span>
          <span aria-hidden="true">·</span>
          <span>{challenge.concept.name}</span>
          <Link className="font-bold text-primary underline" href={`/ask?concept=${challenge.concept.id}`}>
            {t("studio.title")}
          </Link>
          <span aria-hidden="true">·</span>
          <span>{t("challenge.level", { n: challenge.difficulty })}</span>
          <span aria-hidden="true">·</span>
          <span>{t("common.minutes", { n: challenge.estimated_minutes })}</span>
        </div>

        {challenge.reasons.length > 0 && (
          <ul className="flex flex-wrap gap-2">
            {challenge.reasons.map((reason) => (
              <li key={reason}>
                <Badge variant="secondary">{t(`reason.${reason}`)}</Badge>
              </li>
            ))}
          </ul>
        )}

        <div className="flex items-start justify-between gap-3">
          <Heading className="text-xl font-extrabold sm:text-2xl">{challenge.title}</Heading>
          <div className="flex shrink-0 gap-1">
            <Button
              variant="ghost"
              size="icon-lg"
              aria-label={saved ? t("challenge.unsave") : t("challenge.save")}
              aria-pressed={saved}
              onClick={() => save.mutate(!saved)}
            >
              {saved ? <BookmarkCheck className="text-orange" aria-hidden="true" /> : <Bookmark aria-hidden="true" />}
            </Button>
          </div>
        </div>

        <p className="text-muted-foreground">{challenge.context}</p>
        <p className="text-lg font-semibold">{challenge.question}</p>

        <SpeakButton
          key={`${challenge.id}:${challenge.language}`}
          challengeId={challenge.id}
          part="question"
          language={challenge.language}
          disabled={challenge.language !== language}
        />
        {challenge.source !== "curated" && (
          <p className="text-xs text-muted-foreground">{t(`studio.source.${challenge.source}`)}</p>
        )}

        {(initialStatus === "solved" || initialStatus === "revealed") && !result && !revealed && (
          <p className="flex items-start gap-2 rounded-2xl bg-muted p-3 text-sm text-muted-foreground">
            <RotateCcw className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
            {t(initialStatus === "solved" ? "challenge.solvedBefore" : "challenge.revealedBefore")}
          </p>
        )}

        <form
          className="space-y-3"
          onSubmit={(event) => {
            event.preventDefault();
            if (answer && !resolved && !attempt.isPending) attempt.mutate();
          }}
        >
          {isChoice && (
            <OptionList
              name={`answer-${challenge.id}`}
              legend={challenge.question}
              options={challenge.options}
              value={choice}
              onChange={setChoice}
              disabled={resolved}
            />
          )}

          {challenge.answer_type === "numeric" && (
            <div className="flex gap-2">
              <Input
                className="h-12 rounded-2xl text-lg"
                inputMode="decimal"
                autoComplete="off"
                maxLength={20}
                aria-label={t("challenge.yourAnswer")}
                placeholder={t("challenge.yourAnswer")}
                value={text}
                disabled={resolved}
                onChange={(e) => setText(e.target.value)}
              />
              {challenge.unit_choices.length > 0 ? (
                <select
                  aria-label={t("challenge.unit")}
                  className="h-12 rounded-2xl border bg-card px-3 font-semibold"
                  value={unit}
                  disabled={resolved}
                  onChange={(e) => setUnit(e.target.value)}
                >
                  {challenge.unit_choices.map((u) => (
                    <option key={u}>{u}</option>
                  ))}
                </select>
              ) : (
                challenge.unit && <span className="grid h-12 place-items-center rounded-2xl bg-muted px-4 font-semibold">{challenge.unit}</span>
              )}
            </div>
          )}

          {challenge.answer_type === "slider" && challenge.slider && (
            <div className="rounded-2xl bg-muted p-4">
              <output className="block text-center font-heading text-3xl font-extrabold text-primary">
                {slider} <span className="text-lg">{challenge.unit}</span>
              </output>
              <input
                type="range"
                className="mt-3 h-8 w-full accent-primary"
                aria-label={t("challenge.yourAnswer")}
                min={challenge.slider.min}
                max={challenge.slider.max}
                step={challenge.slider.step}
                value={slider}
                disabled={resolved}
                onChange={(e) => setSlider(Number(e.target.value))}
              />
            </div>
          )}

          {!resolved && (
            <div className="flex flex-wrap items-center gap-2">
              <Button type="submit" className="h-11 rounded-full px-6 font-bold" disabled={!answer || attempt.isPending}>
                {t(challenge.answer_type === "prediction" ? "challenge.predict" : "challenge.check")}
              </Button>
              {hints.length < challenge.hint_count && (
                <Button type="button" variant="outline" className="h-11 rounded-full px-4" disabled={hint.isPending} onClick={() => hint.mutate()}>
                  <Lightbulb aria-hidden="true" />
                  {t("challenge.hint", { n: challenge.hint_count - hints.length })}
                </Button>
              )}
              <Button type="button" variant="link" className="h-11 text-muted-foreground" disabled={reveal.isPending} onClick={() => reveal.mutate()}>
                {t("challenge.reveal")}
              </Button>
            </div>
          )}
        </form>

        {hints.length > 0 && !resolved && (
          <ul className="space-y-2" aria-live="polite">
            {hints.map((h) => (
              <li key={h} className="flex gap-2 rounded-2xl border border-orange/30 bg-orange/10 p-3 text-sm">
                <Lightbulb className="mt-0.5 size-4 shrink-0 text-orange-ink" aria-hidden="true" />
                {h}
              </li>
            ))}
          </ul>
        )}

        <div role="status" className="space-y-3 empty:hidden">
          {result && !revealed && (
            <motion.div
              key={attempt.submittedAt}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={cn(
                "rounded-2xl p-4 font-semibold",
                result.correct ? "bg-success/15 text-success-ink" : "bg-orange/15 text-orange-ink",
              )}
            >
              <p className="flex items-center gap-2">
                {result.correct && <CheckCircle2 className="size-5" aria-hidden="true" />}
                {challenge.answer_type === "prediction"
                  ? t(result.correct ? "challenge.predictionRight" : "challenge.predictionWrong")
                  : t(result.correct ? "challenge.correct" : "challenge.notYet")}
              </p>
              {result.feedback && <p className="mt-1 text-sm font-normal">{result.feedback}</p>}
            </motion.div>
          )}
          {revealed && <p className="rounded-2xl bg-secondary p-4 font-bold">{t("challenge.answerIs", { answer: revealed.answer })}</p>}
        </div>

        {result?.reasoning && (
          <div className="space-y-3 rounded-2xl border-2 border-primary/20 p-4">
            <p className="text-xs font-bold text-primary">{t("challenge.why")}</p>
            <p className="font-semibold">{result.reasoning.question}</p>
            <div className="grid gap-2">
              {result.reasoning.options.map((o) => (
                <Button
                  key={o.id}
                  variant="outline"
                  className="h-auto min-h-11 justify-start rounded-2xl px-4 py-2 text-left whitespace-normal"
                  disabled={!pendingReasoning || reasoning.isPending}
                  aria-pressed={reasoning.variables === o.id}
                  onClick={() => reasoning.mutate(o.id)}
                >
                  {o.text}
                </Button>
              ))}
            </div>
            {reasoned && (
              <p role="status" className={cn("text-sm font-bold", reasoned.correct ? "text-success-ink" : "text-orange-ink")}>
                {t(reasoned.correct ? "challenge.reasonRight" : "challenge.reasonWrong")}
              </p>
            )}
          </div>
        )}

        {error && (
          <p role="alert" className="text-sm font-semibold text-destructive">
            {errorMessage(error)}
          </p>
        )}

        {explanation && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-3 rounded-2xl bg-muted p-4">
            <div>
              <p className="text-xs font-bold text-teal-ink">{t("challenge.explanation")}</p>
              <p>{explanation}</p>
            </div>
            <dl className="grid gap-2 text-sm sm:grid-cols-2">
              <div>
                <dt className="font-bold">{t("challenge.objective")}</dt>
                <dd className="text-muted-foreground">{challenge.learning_objective}</dd>
              </div>
              <div>
                <dt className="font-bold">{t("challenge.realWorld")}</dt>
                <dd className="text-muted-foreground">{challenge.real_world_application}</dd>
              </div>
            </dl>
            {challenge.related.length > 0 && (
              <div className="flex flex-wrap items-center gap-2 text-sm">
                <span className="font-bold">{t("challenge.related")}:</span>
                {challenge.related.map((concept) => (
                  <Link key={concept.id} href={`/discover?concept=${concept.id}`} className="rounded-full border bg-card px-3 py-1 font-semibold text-primary">
                    {concept.name}
                  </Link>
                ))}
              </div>
            )}
          </motion.div>
        )}

        {resolved && !pendingReasoning && onNext && nextId && (
          <Button className="h-11 w-full rounded-full font-bold" onClick={() => onNext(nextId)}>
            {t("challenge.next")}
            <ArrowRight aria-hidden="true" />
          </Button>
        )}
      </div>
    </article>
  );
}

function OptionList(props: {
  name: string;
  legend: string;
  options: Option[];
  value: string | null;
  onChange: (id: string) => void;
  disabled: boolean;
}) {
  return (
    <fieldset className="grid gap-2" disabled={props.disabled}>
      <legend className="sr-only">{props.legend}</legend>
      {props.options.map((option) => (
        <label
          key={option.id}
          className="flex min-h-12 cursor-pointer items-center gap-3 rounded-2xl border-2 px-4 py-2 font-medium transition-colors has-checked:border-primary has-checked:bg-secondary has-disabled:cursor-default has-focus-visible:ring-3 has-focus-visible:ring-ring/50"
        >
          <input
            type="radio"
            name={props.name}
            value={option.id}
            className="size-4 accent-primary"
            checked={props.value === option.id}
            onChange={() => props.onChange(option.id)}
          />
          {option.text}
        </label>
      ))}
    </fieldset>
  );
}
