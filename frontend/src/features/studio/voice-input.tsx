"use client";

import { useMutation } from "@tanstack/react-query";
import { Loader2, Mic, Square } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useRecorder } from "@/features/studio/use-recorder";
import { useI18n } from "@/hooks/use-i18n";
import { aiErrorKey } from "@/features/studio/errors";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
import type { Transcript } from "@/types/api";

/** Records a short clip and turns it into text with Saaras or Dictate. Audio is not stored. */
export function VoiceInput({
  label,
  maxSeconds,
  disabled,
  large,
  dictate = false,
  onTranscript,
}: {
  label: string;
  maxSeconds: number;
  disabled?: boolean;
  large?: boolean;
  dictate?: boolean;
  onTranscript: (result: Transcript) => void;
}) {
  const { t, language } = useI18n();
  const transcribe = useMutation({
    mutationFn: (wav: Blob) => api.transcribe(wav, language, dictate),
    onSuccess: onTranscript,
  });
  const recorder = useRecorder(maxSeconds, (wav) => transcribe.mutate(wav));

  const busy = transcribe.isPending;
  const status = recorder.recording ? t("studio.listening") : busy ? t("studio.transcribing") : "";

  return (
    <div className="space-y-2">
      <div className={cn("flex items-center gap-3", large && "flex-col")}>
        <Button
          type="button"
          aria-label={recorder.recording ? t("studio.stopRecording") : label}
          disabled={disabled || busy}
          onClick={recorder.recording ? recorder.stop : () => void recorder.start()}
          className={cn(
            "shrink-0 rounded-full",
            large ? "size-24 [&_svg:not([class*='size-'])]:size-10" : "size-12 [&_svg:not([class*='size-'])]:size-5",
            recorder.recording && "animate-pulse bg-orange text-navy hover:bg-orange/90",
          )}
        >
          {busy ? <Loader2 className="animate-spin" aria-hidden="true" /> : recorder.recording ? <Square aria-hidden="true" /> : <Mic aria-hidden="true" />}
        </Button>
        {recorder.recording ? (
          <span className="flex h-8 items-center gap-0.5" aria-hidden="true">
            {Array.from({ length: 24 }, (_, i) => (
              <span
                key={i}
                className="w-1 rounded-full bg-teal transition-[height] duration-75"
                style={{ height: `${4 + (recorder.levels[recorder.levels.length - 24 + i] ?? 0) * 28}px` }}
              />
            ))}
          </span>
        ) : (
          <span className="text-sm font-semibold text-muted-foreground">{busy ? status : label}</span>
        )}
      </div>
      <p role="status" className="sr-only">
        {status}
      </p>
      {(recorder.error || transcribe.error) && (
        <p role="alert" className="rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          {t(recorder.error ? `studio.mic.${recorder.error}` : aiErrorKey(transcribe.error))}
        </p>
      )}
    </div>
  );
}
