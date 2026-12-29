"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { Loader2, RotateCcw, Sparkles } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ChallengeStage } from "@/features/studio/challenge-stage";
import { aiErrorKey, retryUnverified } from "@/features/studio/errors";
import { Companion } from "@/features/studio/visuals";
import { VoiceInput } from "@/features/studio/voice-input";
import { TalkLink } from "@/features/studio/talk-link";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";
import type { StudioChallenge } from "@/types/api";


/** Ask PRAYOGA: say what you want to learn and get a challenge built around it. */
export function AskStudio({ initial = "", autoStart = false }: { initial?: string; autoStart?: boolean }) {
  const { t, language } = useI18n();
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const [text, setText] = useState(initial);
  const [heard, setHeard] = useState("");
  const [current, setCurrent] = useState<StudioChallenge | null>(null);

  const request = useMutation({
    mutationFn: (wanted: string) => api.generate({ request: wanted || undefined, language }),
    retry: retryUnverified,
    onSuccess: setCurrent,
  });

  const ask = (wanted: string) => {
    if (!request.isPending) request.mutate(wanted);
  };
  // A topic tapped on the first screen starts once; removing the query stops a reload repeating it.
  const started = useRef(false);
  const { mutate } = request;
  useEffect(() => {
    if (!autoStart || started.current || !initial) return;
    started.current = true;
    mutate(initial);
    window.history.replaceState(null, "", "/ask");
  }, [autoStart, initial, mutate]);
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
        <p className="max-w-sm text-muted-foreground">{t("lab.how")}</p>
      </div>

      <TalkLink />
      <details className="mx-auto max-w-md rounded-2xl border bg-card px-4 py-3 text-left">
        <summary className="cursor-pointer text-sm font-bold text-primary">{t("coach.guide")}</summary>
        <p className="my-2 text-sm">{t("coach.script")}</p>
        <audio className="w-full" controls preload="none" key={language} aria-label={t("coach.guide")}
          src={`/guide/${language}.${language === "en-IN" ? "mp3" : "wav"}`} />
        <p className="mt-2 text-xs text-muted-foreground">
          {language === "en-IN" ? "Sarvam Bulbul" : "Sarvam Content Studio · Dubbing"}
        </p>
      </details>

      {status.data && !status.data.key_present && (
        <p className="rounded-2xl bg-orange/15 p-3 text-sm font-semibold text-orange-ink">{t("studio.noKey")}</p>
      )}

      {request.isPending ? (
        <p role="status" className="flex items-center justify-center gap-2 py-6 text-lg font-semibold text-primary">
          <Loader2 className="size-5 animate-spin" aria-hidden="true" />
          {t("studio.creating")}
        </p>
      ) : (
        <>
          {voiceEnabled && (
            <VoiceInput
              large
              label={t("studio.tapToSpeak")}
              maxSeconds={maxSeconds}
              onTranscript={(result) => {
                setHeard(result.transcript);
                setText(result.transcript.slice(0, 500));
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
              maxLength={500}
              aria-label={t("studio.prompt")}
              placeholder={t("studio.prompt")}
              value={text}
              onChange={(e) => setText(e.target.value)}
            />
            <Button type="submit" className="h-12 rounded-full px-5 font-bold" disabled={text.trim().length < 2}>
              {t("studio.go")}
            </Button>
          </form>
          <ul>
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
      {request.error && (
        <div role="alert" className="space-y-2 rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          <p>{t(aiErrorKey(request.error))}</p>
          <div className="flex flex-wrap justify-center gap-2">
            <Button variant="outline" onClick={() => ask(request.variables ?? "")}>{t("common.retry")}</Button>
            <Link href="/discover" className="rounded-full px-4 py-2 font-bold text-primary underline">{t("nav.discover")}</Link>
          </div>
        </div>
      )}
    </div>
  );
}
