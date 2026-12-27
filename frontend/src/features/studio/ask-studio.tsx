"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { Loader2, RotateCcw, Sparkles } from "lucide-react";
import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ChallengeStage } from "@/features/studio/challenge-stage";
import { aiErrorKey } from "@/features/studio/errors";
import { Companion } from "@/features/studio/visuals";
import { VoiceInput } from "@/features/studio/voice-input";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";
import type { StudioChallenge } from "@/types/api";

const EXAMPLES = ["studio.example.cricket", "studio.example.pizza", "studio.example.shopping"] as const;

/** Ask PRAYOGA: say what you want to learn and get a challenge built around it. */
export function AskStudio() {
  const { t, language } = useI18n();
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const [text, setText] = useState("");
  const [heard, setHeard] = useState("");
  const [clarify, setClarify] = useState(false);
  const [step, setStep] = useState<"studio.understanding" | "studio.creating">("studio.understanding");
  const [current, setCurrent] = useState<StudioChallenge | null>(null);

  const request = useMutation({
    // Empty text means "surprise me": skip intent detection.
    mutationFn: async (wanted: string | null) => {
      setClarify(false);
      if (wanted === null) {
        setStep("studio.creating");
        return api.generate({ concept: "unit-rates", context: "school", language });
      }
      let concept: string | null = null;
      let context: string | null = null;
      if (wanted) {
        setStep("studio.understanding");
        const understood = await api.ask(wanted);
        if (!understood.concept && !understood.context) {
          setClarify(true);
          return null;
        }
        concept = understood.concept;
        context = understood.context === "unspecified" ? null : understood.context;
      }
      setStep("studio.creating");
      return api.generate({ concept, context, language });
    },
    onSuccess: setCurrent,
  });

  const ask = (wanted: string) => {
    if (!request.isPending) request.mutate(wanted);
  };
  const maxSeconds = status.data?.max_recording_seconds ?? 20;
  const voiceEnabled = Boolean(status.data?.voice_input && status.data.key_present);

  if (current) {
    return (
      <div className="space-y-4">
        <Button
          variant="ghost"
          className="h-10 rounded-full"
          onClick={() => {
            setCurrent(null);
            setText("");
            setHeard("");
          }}
        >
          <RotateCcw aria-hidden="true" />
          {t("studio.askAgain")}
        </Button>
        <ChallengeStage
          key={current.challenge.id}
          data={current}
          maxSeconds={maxSeconds}
          voiceEnabled={voiceEnabled}
          translationEnabled={Boolean(status.data?.translation && status.data.key_present)}
          onMove={setCurrent}
        />
      </div>
    );
  }

  return (
    <div className="space-y-6 text-center">
      <div className="flex flex-col items-center gap-2">
        <Companion mood={request.isPending ? "thinking" : "idle"} className="size-28" />
        <h1 className="text-3xl font-extrabold">{t("studio.title")}</h1>
        <p className="max-w-sm text-muted-foreground">{t("studio.subtitle")}</p>
      </div>

      {status.data && !status.data.key_present && (
        <p className="rounded-2xl bg-orange/15 p-3 text-sm font-semibold text-orange-ink">{t("studio.noKey")}</p>
      )}

      {request.isPending ? (
        <p role="status" className="flex items-center justify-center gap-2 py-6 text-lg font-semibold text-primary">
          <Loader2 className="size-5 animate-spin" aria-hidden="true" />
          {t(step)}
        </p>
      ) : (
        <>
          <button
            type="button"
            onClick={() => request.mutate(null)}
            className="mx-auto block w-full max-w-lg rounded-3xl bg-teal-900 p-5 text-left text-white shadow-sm transition hover:bg-teal-800 focus-visible:ring-4"
          >
            <span className="flex items-center gap-2 text-sm font-bold text-teal-100"><Sparkles className="size-4" />{t("studio.trail")}</span>
            <span className="mt-2 block text-xl font-extrabold">{t("studio.trailTitle")} →</span>
            <span className="mt-2 block text-sm leading-relaxed text-teal-50">{t("studio.trailBody")}</span>
          </button>
          {voiceEnabled && (
            <VoiceInput
              large
              label={t("studio.tapToSpeak")}
              maxSeconds={maxSeconds}
              onTranscript={(result) => {
                setHeard(result.transcript);
                setText(result.transcript.slice(0, 300));

              }}
            />
          )}
          <form
            className="flex gap-2 text-left"
            onSubmit={(event) => {
              event.preventDefault();
              if (text.trim().length >= 2) {
                setHeard("");
                ask(text.trim());
              }
            }}
          >
            <Input
              className="h-12 rounded-2xl"
              maxLength={300}
              aria-label={t("studio.prompt")}
              placeholder={t("studio.prompt")}
              value={text}
              onChange={(e) => setText(e.target.value)}
            />
            <Button type="submit" className="h-12 rounded-full px-5 font-bold" disabled={text.trim().length < 2}>
              {t("studio.go")}
            </Button>
          </form>
          <ul className="flex flex-wrap justify-center gap-2">
            {EXAMPLES.map((key) => (
              <li key={key}>
                <Button variant="outline" className="h-10 rounded-full px-4" onClick={() => ask(t(key))}>
                  {t(key)}
                </Button>
              </li>
            ))}
            <li>
              <Button variant="secondary" className="h-10 rounded-full px-4" onClick={() => ask("")}>
                <Sparkles aria-hidden="true" />
                {t("studio.surprise")}
              </Button>
            </li>
          </ul>
        </>
      )}

      {heard && <p className="text-sm text-muted-foreground">{t("studio.heard", { text: heard })} {t("studio.review")}</p>}
      {clarify && <p role="status" className="rounded-2xl bg-secondary p-4">{t("studio.error.off_topic")}</p>}
      {request.error && (
        <p role="alert" className="rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          {t(aiErrorKey(request.error))}
        </p>
      )}
    </div>
  );
}
