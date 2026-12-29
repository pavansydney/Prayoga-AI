import type { MessageKey } from "@/locales/en";
import { ApiError } from "@/services/api";

const KEYS: Record<string, MessageKey> = {
  not_configured: "speech.error.not_configured",
  invalid_key: "speech.error.invalid_key",
  no_credits: "speech.error.no_credits",
  timeout: "speech.error.timeout",
  rate_limited: "studio.error.rate_limited",
  provider_rate_limited: "studio.error.rate_limited",
  daily_limit: "studio.error.daily_limit",
  disabled: "studio.error.disabled",
  observations: "path.measure",
  receipt_line: "scan.lineError",
  unsupported_image: "scan.lineError",
  validation_failed: "studio.generationError",
  invalid_response: "studio.generationError",
  unsupported_concept: "studio.error.off_topic",
  off_topic: "studio.error.off_topic",
  empty_transcript: "studio.error.empty_transcript",
  audio_too_short: "studio.error.empty_transcript",
  audio_too_long: "studio.error.audio_too_long",
  in_progress: "studio.error.in_progress",
};

export function aiErrorKey(error: unknown): MessageKey {
  if (!(error instanceof ApiError)) return "common.error";
  if (error.message === "network") return "common.offline";
  return KEYS[error.code ?? ""] ?? "common.error";
}

/** Generation occasionally fails verification; one automatic second try hides most of that. */
export const retryUnverified = (failures: number, error: Error) =>
  failures < 1 && error instanceof ApiError && error.code === "validation_failed";
