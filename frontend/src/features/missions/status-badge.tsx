"use client";

import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import type { MissionStatus } from "@/types/api";

const TINTS: Record<MissionStatus, string> = {
  new: "bg-secondary text-secondary-foreground",
  verified: "bg-success/15 text-success-ink",
  self_review: "bg-teal/15 text-teal-ink",
  needs_review: "bg-orange/15 text-orange-ink",
};

export function MissionStatusBadge({ status }: { status: MissionStatus }) {
  const { t } = useI18n();
  return (
    <span className={cn("inline-block rounded-full px-3 py-1 text-xs font-bold", TINTS[status])}>
      {t(`missions.status.${status}`)}
    </span>
  );
}
