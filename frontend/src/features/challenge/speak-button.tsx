"use client";

import { Loader2, Square, Volume2 } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { useI18n } from "@/hooks/use-i18n";
import type { MessageKey } from "@/locales/en";
import { cn } from "@/lib/utils";
import { api, ApiError } from "@/services/api";
import type { Language, SpeechPart } from "@/types/api";

const ERROR_KEYS: Record<string, MessageKey> = {
  not_configured: "speech.error.not_configured",
  invalid_key: "speech.error.invalid_key",
  no_credits: "speech.error.no_credits",
  rate_limited: "speech.error.rate_limited",
  daily_limit: "speech.error.daily_limit",
  timeout: "speech.error.timeout",
};

// Only one card speaks at a time.
let stopActive: (() => void) | null = null;

/**
 * Plays server-held challenge text with a Sarvam voice. There is no browser-voice fallback,
 * so any audio heard here really came from Sarvam. Remount (key) when the content changes.
 */
export function SpeakButton({
  challengeId,
  part,
  level = 1,
  language,
  disabled,
  autoPlay,
  compact,
}: {
  challengeId: string;
  part: SpeechPart;
  level?: number;
  language: Language;
  disabled?: boolean;
  autoPlay?: boolean;
  compact?: boolean;
}) {
  const { t } = useI18n();
  const [status, setStatus] = useState<"idle" | "loading" | "playing">("idle");
  const [errorKey, setErrorKey] = useState<MessageKey>();
  const player = useRef<HTMLAudioElement | null>(null);
  const ticket = useRef(0);

  const stop = useCallback(() => {
    ticket.current += 1;
    player.current?.pause();
    setStatus("idle");
  }, []);

  useEffect(
    () => () => {
      ticket.current += 1;
      if (player.current) {
        player.current.pause();
        URL.revokeObjectURL(player.current.src);
        player.current = null;
      }
    },
    [],
  );

  const play = async () => {
    stopActive?.();
    stopActive = stop;
    const current = ++ticket.current;
    setErrorKey(undefined);
    try {
      if (!player.current) {
        setStatus("loading");
        const audio = await api.synthesize({ challengeId, part, level, language });
        if (current !== ticket.current) return;
        const element = new Audio(URL.createObjectURL(audio));
        element.onended = () => setStatus("idle");
        player.current = element;
      }
      player.current.currentTime = 0;
      await player.current.play();
      if (current === ticket.current) setStatus("playing");
    } catch (error) {
      if (current !== ticket.current) return;
      setStatus("idle");
      if (error instanceof ApiError) {
        setErrorKey(error.message === "network" ? "common.offline" : (ERROR_KEYS[error.code ?? ""] ?? "speech.error.failed"));
      } else {
        // The audio arrived but the browser would not start it; a second tap plays it.
        setErrorKey("speech.error.playback");
      }
    }
  };

  const playRef = useRef(play);
  useEffect(() => {
    playRef.current = play;
  });
  useEffect(() => {
    if (!autoPlay) return;
    // Deferred so React's development double-mount does not send two requests.
    const timer = setTimeout(() => void playRef.current(), 0);
    return () => clearTimeout(timer);
  }, [autoPlay]);

  const label = { idle: "speech.listen", loading: "speech.loading", playing: "speech.stop" } as const;

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-3">
        <Button
          type="button"
          variant={status === "playing" ? "default" : "secondary"}
          className={cn("rounded-full font-bold", compact ? "h-9 px-4 text-xs" : "h-11 px-5")}
          disabled={disabled || status === "loading"}
          aria-busy={status === "loading"}
          onClick={status === "playing" ? stop : play}
        >
          {status === "loading" && <Loader2 className="animate-spin" aria-hidden="true" />}
          {status === "playing" && <Square aria-hidden="true" />}
          {status === "idle" && <Volume2 aria-hidden="true" />}
          {t(label[status])}
        </Button>
        {status === "playing" && (
          <span className="flex items-center gap-2 text-xs font-semibold text-teal-ink">
            <span className="flex h-4 items-end gap-0.5" aria-hidden="true">
              {[0, 150, 300, 450].map((delay) => (
                <span key={delay} className="h-full w-1 animate-pulse rounded-full bg-teal" style={{ animationDelay: `${delay}ms` }} />
              ))}
            </span>
            {t("speech.voiceBy")}
          </span>
        )}
      </div>
      <p role="status" className="sr-only">
        {status === "idle" ? "" : t(label[status])}
      </p>
      {errorKey && (
        <p role="alert" className="rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          {t(errorKey)}
        </p>
      )}
    </div>
  );
}
