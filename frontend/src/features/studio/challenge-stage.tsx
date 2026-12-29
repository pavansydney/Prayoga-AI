"use client";

import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { ArrowRight, Bookmark, BookmarkCheck, CheckCircle2, Lightbulb, Loader2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { SpeakButton } from "@/features/challenge/speak-button";
import { aiErrorKey, retryUnverified } from "@/features/studio/errors";
import { Mission, SkillPassport } from "./skill-passport";
import { VoiceTutor } from "./voice-tutor";
import { ExperimentLab } from "@/features/studio/experiment";
import { Companion, Givens, JourneyStrip } from "@/features/studio/visuals";
import { VoiceInput } from "@/features/studio/voice-input";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
import type { Evaluation, Language, RevealResult, StudioChallenge } from "@/types/api";

interface Props {
  data: StudioChallenge;
  maxSeconds: number;
  voiceEnabled: boolean;
  translationEnabled: boolean;
  onMove: (next: StudioChallenge) => void;
}

/** One generated challenge: listen, answer by voice or text, explain, then move the idea elsewhere. */
export function ChallengeStage({ data, maxSeconds, voiceEnabled, translationEnabled, onMove }: Props) {
  const { t, language } = useI18n();
  const client = useQueryClient();
  const id = data.challenge.id;
  const query = useQuery({
    queryKey: ["challenge", id, language],
    queryFn: () => api.challenge(id),
    initialData: data.challenge.language === language ? data.challenge : undefined,
    placeholderData: keepPreviousData,
  });
  const challenge = query.data ?? data.challenge;
  const journey = useQuery({
    queryKey: ["journey", data.journey.concept_id, language],
    queryFn: () => api.journey(data.journey.concept_id),
    placeholderData: keepPreviousData,
  });

  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const [answer, setAnswer] = useState("");
  const [explanation, setExplanation] = useState("");
  const [heard, setHeard] = useState("");
  const [result, setResult] = useState<(Evaluation & { language: Language }) | null>(null);
  const [revealed, setRevealed] = useState<RevealResult | null>(null);

  const refresh = () => {
    client.invalidateQueries({ queryKey: ["challenge", id] });
    client.invalidateQueries({ queryKey: ["journey"] });
    client.invalidateQueries({ queryKey: ["growth"] });
    client.invalidateQueries({ queryKey: ["passport"] });
    client.invalidateQueries({ queryKey: ["resume", id] });
  };
  const evaluate = useMutation({
    mutationFn: (input: { answer?: string; explanation?: string }) => api.evaluate(id, input),
    onSuccess: (evaluation) => {
      setResult({ ...evaluation, language });
      refresh();
    },
  });
  const hint = useMutation({ mutationFn: () => api.hint(id), onSuccess: refresh });
  const reveal = useMutation({
    mutationFn: () => api.reveal(id),
    onSuccess: (data) => {
      setRevealed(data);
      refresh();
    },
  });
  const [talk, setTalk] = useState(false);
  const [setting, setSetting] = useState("");
  const transfer = useMutation({
    mutationFn: (values: string) => api.transfer(id, values ? "" : setting.trim(), values),
    retry: retryUnverified,
    onSuccess: (next) => {
      onMove(next);
      window.scrollTo({ top: 0, behavior: "instant" });
    },
  });
  const save = useMutation({
    mutationFn: () => api.setSaved(id, !challenge.saved),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: ["saved"] });
      refresh();
    },
  });

  const solved = challenge.status === "solved" || result?.answer_correct === true;const gaveUp = !!revealed || challenge.status === "revealed";
  const explaining = solved && !gaveUp && (result ? result.next_action === "explain_reasoning" : data.explain);
  const series = result?.experiments ?? data.experiments;
  const localized = useQuery({
    queryKey: ["solution", id, language],
    queryFn: () => api.resume(id),
    enabled: (gaveUp || (solved && !explaining)) && language !== (result?.language ?? data.challenge.language),
  });
  const done = gaveUp || (solved && !explaining);
  // Finishing removes the teach-back form, which would otherwise leave the next step off screen.
  const justFinished = done && (!!revealed || result?.next_action === "transfer_challenge");
  const nextStep = useRef<HTMLElement>(null);
  useEffect(() => {
    if (justFinished) nextStep.current?.scrollIntoView({ behavior: "smooth", block: "center" });
  }, [justFinished]);
  const feedback = result && result.language === language ? result : null;
  const busy = evaluate.isPending || hint.isPending || reveal.isPending || transfer.isPending;
  const error = evaluate.error ?? hint.error ?? reveal.error ?? transfer.error ?? save.error;
  const steps = journey.data?.steps ?? data.journey.steps;
  const independent = new Set(steps.filter((step) => step.method === "independent").map(step => step.context)).size;
  const phase = done ? 2 : explaining ? 1 : 0;
  const completed = (journey.data?.steps.filter((s) => s.status === "solved").length ?? 0) >= 2;
  const explanationText = language !== (result?.language ?? data.challenge.language)
    ? localized.data?.solution : revealed?.explanation ?? feedback?.explanation ?? data.solution;

  const submit = (input: { answer?: string; explanation?: string }) => {
    if (!evaluate.isPending) evaluate.mutate(input);
  };

  return (
    <div className="space-y-4">
      <ol className="grid grid-cols-3 gap-2 text-center text-sm font-bold">
        {(["lab.path", "lab.explain", "lab.test"] as const).map((key, i) => (
          <li key={key} aria-current={phase === i ? "step" : undefined}
            className={cn("rounded-xl border px-1 py-2", i === phase ? "bg-primary text-white" : "bg-card")}>
            {i + 1} · {t(i === 2 && done && !series?.length ? "challenge.explanation" : key)}
          </li>
        ))}
      </ol>
      <article className="surface space-y-4 p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <Companion mood={transfer.isPending || evaluate.isPending ? "thinking" : solved ? "happy" : "idle"} className="size-16 shrink-0" />
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap gap-2">
              <Badge variant="secondary">{challenge.concept.name}</Badge>
              <Badge variant="outline">{t("path.level")} {challenge.difficulty}</Badge>
              {challenge.context_key && <Badge variant="outline">{challenge.setting ?? challenge.context_key.replaceAll("-", " ")}</Badge>}
              <Badge variant="outline">{t(`challenge.context.${challenge.context_type}`)}</Badge>
            </div>
            <h2 className="mt-2 text-xl font-extrabold sm:text-2xl">{challenge.title}</h2>
          </div>
          <Button
            variant="ghost"
            size="icon-lg"
            aria-label={t(challenge.saved ? "challenge.unsave" : "challenge.save")}
            aria-pressed={challenge.saved}
            disabled={save.isPending}
            onClick={() => save.mutate()}
          >
            {challenge.saved ? <BookmarkCheck className="text-orange" aria-hidden="true" /> : <Bookmark aria-hidden="true" />}
          </Button>
        </div>
        <Givens challenge={challenge} />
        <p className="text-muted-foreground">{challenge.context}</p>
        <p className="text-lg font-semibold">{challenge.question}</p>
        {translationEnabled && challenge.language === language && (
          <ReadingAid key={language} id={id} source={language} />
        )}
        <SpeakButton
          key={`${id}:${challenge.language}`}
          challengeId={id}
          part="question"
          language={challenge.language}
          disabled={challenge.language !== language}
          autoPlay={challenge.status === "new"}
        />
        {challenge.source !== "curated" && (
          <p className="text-xs text-muted-foreground">{challenge.setting ? t("studio.generated") : t(`studio.source.${challenge.source}`)}</p>
        )}
      </article>

      {!solved && !gaveUp && (
        <section className="surface space-y-4 p-5" aria-label={t("challenge.yourAnswer")}>
          {voiceEnabled && (
            <VoiceInput
              label={t("studio.sayAnswer")}
              maxSeconds={maxSeconds}
              disabled={busy}
              onTranscript={(result) => {
                setHeard(result.transcript);
                setAnswer(result.transcript.slice(0, 200));
              }}
            />
          )}
          <form
            className="flex gap-2"
            onSubmit={(event) => {
              event.preventDefault();
              if (answer.trim()) {
                setHeard("");
                submit({ answer: answer.trim() });
              }
            }}
          >
            <Input
              className="h-12 rounded-2xl text-lg"
              inputMode="decimal"
              autoComplete="off"
              maxLength={200}
              aria-label={t("challenge.yourAnswer")}
              placeholder={t("studio.typeAnswer")}
              value={answer}
              onChange={(e) => setAnswer(e.target.value)}
            />
            {challenge.unit && <span className="grid h-12 place-items-center rounded-2xl bg-muted px-3 font-semibold">{challenge.unit}</span>}
            <Button type="submit" className="h-12 rounded-full px-5 font-bold" disabled={!answer.trim() || busy}>
              {t("challenge.check")}
            </Button>
          </form>
          <div className="flex flex-wrap gap-2">
            {challenge.hints.length < challenge.hint_count && (
              <Button type="button" variant="outline" className="h-10 rounded-full px-4" disabled={busy} onClick={() => hint.mutate()}>
                <Lightbulb aria-hidden="true" />
                {t("challenge.hint", { n: challenge.hint_count - challenge.hints.length })}
              </Button>
            )}
            <Button type="button" variant="link" className="h-10 text-muted-foreground" disabled={busy} onClick={() => reveal.mutate()}>
              {t("challenge.reveal")}
            </Button>
          </div>
        </section>
      )}

      {heard && !done && <p className="px-2 text-sm text-muted-foreground">{t("studio.heard", { text: heard })} {t("studio.review")}</p>}
      {evaluate.isPending && (
        <p className="flex items-center gap-2 px-2 font-semibold text-primary">
          <Loader2 className="size-4 animate-spin" aria-hidden="true" />
          {t("studio.checking")}
        </p>
      )}

      <div role="status" className="empty:hidden">
        {feedback && !evaluate.isPending && (
          <motion.div
            key={evaluate.submittedAt}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            className={cn(
              "space-y-2 rounded-3xl p-4",
              feedback.answer_correct ? "bg-success/15" : "bg-orange/15",
            )}
          >
            {feedback.answer_correct !== null && (
              <p className={cn("flex items-center gap-2 font-bold", feedback.answer_correct ? "text-success-ink" : "text-orange-ink")}>
                {feedback.answer_correct && <CheckCircle2 className="size-5" aria-hidden="true" />}
                {t(feedback.answer_correct ? "path.correct" : "challenge.notYet")}
              </p>
            )}
            {feedback.next_action === "explain_reasoning" && feedback.reasoning_status !== "insufficient_evidence" && (
              <p className="font-semibold">{t("studio.repair")}</p>
            )}
            {feedback.reasoning_score !== null && (
              <p className="text-xs font-bold text-teal-ink">
                {t(`studio.reasoning.${feedback.reasoning_status}`)} · {t("studio.score", { n: feedback.reasoning_score })}
              </p>
            )}
            <p>{feedback.feedback}</p>
            {feedback.next_action !== "clarify_answer" && (
              <SpeakButton key={feedback.feedback} challengeId={id} part="feedback" language={feedback.language} compact />
            )}
            {feedback.ai_error && <p className="text-xs text-muted-foreground">{t("studio.tutorFallback")}</p>}
          </motion.div>
        )}
      </div>

      {challenge.hints.length > 0 && !done && !explaining && (
        <ul className="space-y-2" aria-live="polite">
          {challenge.hints.map((h) => (
            <li key={h} className="flex gap-2 rounded-2xl border border-orange/30 bg-orange/10 p-3 text-sm">
              <Lightbulb className="mt-0.5 size-4 shrink-0 text-orange-ink" aria-hidden="true" />
              {h}
            </li>
          ))}
          <li>
            <SpeakButton
              key={`${challenge.hints.length}:${challenge.language}`}
              challengeId={id}
              part="hint"
              level={challenge.hints.length}
              language={challenge.language}
              compact
            />
          </li>
        </ul>
      )}

      {feedback && !done && feedback.next_action !== "clarify_answer" && (
        <CoachCard key={id + language + feedback.next_action} id={id} kind="coach" disabled={busy} onHint={refresh} />
      )}

      {explaining && (
        <section className="surface space-y-3 p-5" aria-label={t("studio.explain")}>
          <h3 className="font-bold">{t("path.teach")}</h3>
          <p>{challenge.concept.name} · {t("studio.explain")}</p>
          {voiceEnabled && (
            <VoiceInput
              dictate
              label={t("coach.dictate")}
              maxSeconds={maxSeconds}
              disabled={busy}
              onTranscript={(result) => {
                setHeard(result.transcript);
                setExplanation(result.transcript.slice(0, 600));

              }}
            />
          )}
          {voiceEnabled && <p className="text-sm text-muted-foreground">{t("coach.review")}</p>}
          <textarea
            className="min-h-20 w-full rounded-2xl border bg-card p-3 text-base outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
            maxLength={600}
            aria-label={t("studio.explain")}
            placeholder={t("studio.explainPlaceholder")}
            value={explanation}
            onChange={(e) => setExplanation(e.target.value)}
          />
          <div className="flex flex-wrap gap-2">
            <Button
              className="h-11 rounded-full px-5 font-bold"
              disabled={!explanation.trim() || busy}
              onClick={() => submit({ explanation: explanation.trim() })}
            >
              {t("studio.sendExplanation")}
            </Button>
            <Button variant="link" className="h-11 text-muted-foreground" disabled={busy} onClick={() => transfer.mutate("")}>
              {t("studio.skipExplanation")}
            </Button>
            <Button variant="outline" disabled={busy} onClick={() => reveal.mutate()}>
              {t("challenge.reveal")}
            </Button>
          </div>
        </section>
      )}

      {error && (
        <p role="alert" className="rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          {t(aiErrorKey(error))}
        </p>
      )}

      {done && (
        <>
        <section ref={nextStep} className="surface space-y-3 border-2 border-orange/60 p-5 text-center">
          <p className="text-xl font-extrabold">
            {gaveUp ? t("next.revealed") : `🎉 ${t("next.won", { skill: challenge.concept.name })}`}
          </p>
          <p className="font-semibold text-muted-foreground">{t("next.question")}</p>
          <Button className="h-auto min-h-14 w-full whitespace-normal rounded-full text-base font-bold" disabled={busy || talk} onClick={() => transfer.mutate("")}>
            {transfer.isPending ? <Loader2 className="animate-spin" aria-hidden="true" /> : <ArrowRight aria-hidden="true" />}
            {t(transfer.isPending ? "studio.finding" : "lab.transfer")}
          </Button>
          <details className="text-left text-sm">
            <summary className="cursor-pointer font-semibold text-primary">{t("next.setting")}</summary>
            <Input className="mt-2" disabled={transfer.isPending} maxLength={80} value={setting} aria-label={t("lab.setting")}
              onChange={(e) => setSetting(e.target.value)} placeholder={t("lab.choose")} />
          </details>
          <p className="text-sm font-semibold text-teal-ink">{t("lab.evidence", { n: independent })}</p>
        </section>
        <section className="surface space-y-3 p-5">
          {revealed && <p className="rounded-2xl bg-secondary p-3 font-bold">{t("challenge.answerIs", { answer: revealed.answer })}</p>}
          {explanationText && (
            <div className="space-y-2">
              <p className="text-xs font-bold text-teal-ink">{t("challenge.explanation")}</p>
              <p>{explanationText}</p>
              <SpeakButton key={`explain:${language}`} challengeId={id} part="explanation" language={language} compact />
            </div>
          )}
          {!!series?.length && (
            <ExperimentLab series={series} challenge={challenge} />
          )}
          <details className="space-y-3 rounded-2xl border p-3">
            <summary className="cursor-pointer text-sm font-bold text-primary">{t("next.more")}</summary>
            <div className="space-y-3 pt-3">
              <SkillPassport concept={data.journey.concept_id} />
              <Mission key={"mission-" + id + language} id={id} busy={busy || talk} onMove={values => transfer.mutate(values)} />
              {status.data?.voice_agent && (
                <Button variant="outline" className="min-h-11 w-full" disabled={busy} onClick={() => setTalk(!talk)}>
                  {t(talk ? "path.close" : "talk.title")}
                </Button>
              )}
              {talk && <VoiceTutor lesson={{
                skill: challenge.concept.name, setting: challenge.setting ?? "",
                question: challenge.question, independent_settings: String(independent),
                last_method: steps.find(s => s.challenge_id === id)?.method ?? "unchecked",
                misconception: result?.identified_misconception ?? data.gap ?? "",
              }} />}
              {status.data?.planner && solved && !gaveUp && (
                <CoachCard key={id + language} id={id} kind="plan" disabled={busy} />
              )}
              {completed && (
                <a className="block rounded-2xl bg-secondary p-4 font-bold text-teal-ink" href="/growth">
                  {t("growth.title")} →
                </a>
              )}
            </div>
          </details>
        </section>
        </>
      )}

      {journey.data && (
        <JourneyStrip
          journey={{
            ...journey.data,
            steps: journey.data.steps.map((s) => ({ ...s, current: s.challenge_id === id })),
          }}
        />
      )}
    </div>
  );
}

function CoachCard({ id, kind, disabled, onHint }: {
  id: string; kind: "plan" | "coach"; disabled: boolean; onHint?: () => void;
}) {
  const { t } = useI18n();
  const response = useMutation({
    mutationFn: () => api.coach(id, kind),
    retry: false,
    onSuccess: () => onHint?.(),
  });
  const plan = kind === "plan";
  return (
    <aside className="space-y-2 rounded-2xl border border-teal/30 bg-teal/5 p-4">
      <p className="text-xs font-bold text-teal-ink">{plan ? "Sarvam Managed Agents" : "Sarvam Prism · Token Factory"}</p>
      <p className="text-sm">{t(plan ? "coach.privacy" : "coach.assisted")}</p>
      {response.data ? (
        <p role="status" className="whitespace-pre-line break-words leading-7">{response.data.text}</p>
      ) : (
        <Button variant="outline" className="min-h-11 h-auto whitespace-normal rounded-full"
          disabled={disabled || response.isPending} onClick={() => response.mutate()}>
          {response.isPending && <Loader2 className="size-4 animate-spin" />}
          {t(plan ? "coach.plan" : "coach.ask")}
        </Button>
      )}
      {response.error && <p role="alert" className="text-sm">{t(aiErrorKey(response.error))}</p>}
    </aside>
  );
}

const readingLanguages = [
  ["te-IN", "తెలుగు"], ["hi-IN", "हिन्दी"], ["en-IN", "English"], ["ta-IN", "தமிழ்"],
  ["kn-IN", "ಕನ್ನಡ"], ["ml-IN", "മലയാളം"], ["bn-IN", "বাংলা"], ["mr-IN", "मराठी"],
  ["gu-IN", "ગુજરાતી"], ["pa-IN", "ਪੰਜਾਬੀ"], ["or-IN", "ଓଡ଼ିଆ"],
];

function ReadingAid({ id, source }: { id: string; source: Language }) {
  const { t } = useI18n();
  const choices = readingLanguages.filter(([code]) => code !== source);
  const [target, setTarget] = useState(choices[0][0]);
  const translation = useQuery({
    queryKey: ["reading", id, source, target],
    queryFn: () => api.translate(id, source, target),
    enabled: false,
    retry: false,
    staleTime: Infinity,
  });
  return (
    <details className="rounded-2xl border bg-secondary/40 p-3">
      <summary className="cursor-pointer text-sm font-semibold">{t("studio.compare")}</summary>
      <div className="mt-3 flex flex-wrap gap-2">
        <select aria-label={t("common.language")} value={target} onChange={(event) => setTarget(event.target.value)}
          className="rounded-xl border bg-card px-3 py-2">
          {choices.map(([code, name]) => <option key={code} value={code}>{name}</option>)}
        </select>
        <Button type="button" disabled={translation.isFetching || !!translation.data}
          onClick={() => void translation.refetch()}>
          {translation.isFetching && <Loader2 className="size-4 animate-spin" />}
          {t("studio.translate")}
        </Button>
      </div>
      {translation.data && <p role="status" lang={target} className="mt-3 leading-8">{translation.data.text}</p>}
      {translation.error && <p role="alert">{t(aiErrorKey(translation.error))}</p>}
    </details>
  );
}
