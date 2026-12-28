"use client";

import { useQuery } from "@tanstack/react-query";
import { PhoneCall } from "lucide-react";
import Link from "next/link";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";

export function TalkLink() {
  const { t } = useI18n();
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus, staleTime: 60000 });
  if (!status.data?.voice_agent) return null;
  return (
    <Link href="/talk" className="flex min-h-12 items-center justify-center gap-3 rounded-2xl bg-navy px-4 py-3 font-bold text-white">
      <PhoneCall className="size-5 text-orange" aria-hidden />{t("talk.title")}
    </Link>
  );
}
