"use client";

import { skipToken, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { ChallengeStage } from "@/features/studio/challenge-stage";
import { aiErrorKey } from "@/features/studio/errors";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";
import type { StudioChallenge } from "@/types/api";

export function DiscoveryFeed({ concept }: { concept?: string }) {
  const { t, language } = useI18n();
  const client = useQueryClient();
  const key = ["discovery-generated", concept ?? "all"];
  const current = useQuery<StudioChallenge>({ queryKey: key, queryFn: skipToken, staleTime: Infinity });
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const create = useMutation({
    mutationFn: () => api.generate({ concept, language }),
    onSuccess: (data) => client.setQueryData(key, data),
  });
  const data = current.data;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">{t("discover.title")}</h1>
        <p className="text-sm text-muted-foreground">
          {concept && data ? t("discover.filtered", { concept: data.challenge.concept.name }) : t("discover.subtitle")}
        </p>
        {concept && (
          <Link href="/discover" className="text-sm font-semibold text-primary underline">
            {t("discover.showAll")}
          </Link>
        )}
      </div>
      <Button className="h-11 rounded-full px-6" disabled={create.isPending} onClick={() => create.mutate()}>
        {create.isPending ? t("studio.creating") : t(data ? "discover.more" : "discover.create")}
      </Button>
      {create.error && (
        <p role="alert" className="rounded-2xl bg-destructive/10 p-3 text-sm font-semibold text-destructive">
          {t(aiErrorKey(create.error))}
        </p>
      )}
      {data && (
        <ChallengeStage
          key={data.challenge.id}
          data={data}
          maxSeconds={status.data?.max_recording_seconds ?? 20}
          voiceEnabled={Boolean(status.data?.voice_input && status.data.key_present)}
          translationEnabled={Boolean(status.data?.translation && status.data.key_present)}
          onMove={(next) => client.setQueryData(key, next)}
        />
      )}
    </div>
  );
}
