"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";
import { ChallengeStage } from "./challenge-stage";

export function RecentLessons({compact = false}: {compact?: boolean}) {
  const { t, language } = useI18n();
  const query = useQuery({queryKey:["recent-lessons",language], queryFn:api.recent, staleTime:0});
  if (query.error) return <ErrorState error={query.error} onRetry={() => query.refetch()} />;
  if (!query.data) return <LoadingCards count={1} />;
  if (!query.data.length && compact) return null;
  return (
    <section className="space-y-3">
      <h2 className="text-xl font-extrabold">{t("path.recent")}</h2>
      <p className="text-sm text-muted-foreground">{t("path.resume")}</p>
      {query.data.slice(0,compact ? 3 : undefined).map(row => (
        <Link key={row.id} className="surface flex items-center justify-between gap-3 p-4 font-bold" href={`/missions?lesson=${row.id}`}>
          <div><span className="block text-xs font-semibold text-teal-ink">{row.topic}{row.field && " · " + t("path.mission")}</span>
            {row.title}</div><span aria-hidden>→</span>
        </Link>
      ))}
      {!compact && <Link href="/ask" className="block rounded-full bg-primary p-3 text-center font-bold text-white">{t("nav.ask")} →</Link>}
    </section>
  );
}

export function ResumeLesson({id}: {id:string}) {
  const { t, language } = useI18n();
  const router = useRouter();
  const query = useQuery({queryKey:["resume", id, language], queryFn:() => api.resume(id), staleTime:0});
  const status = useQuery({queryKey:["ai-status"], queryFn:api.aiStatus});
  if (query.error) return <ErrorState error={query.error} onRetry={() => query.refetch()} />;
  if (!query.data) return <LoadingCards />;
  return (
    <div className="space-y-4">
      <Link href="/missions" className="font-bold text-primary">← {t("path.recent")}</Link>
      <ChallengeStage key={id} data={query.data} maxSeconds={status.data?.max_recording_seconds ?? 20}
        voiceEnabled={Boolean(status.data?.voice_input && status.data.key_present)}
        translationEnabled={Boolean(status.data?.translation && status.data.key_present)}
        onMove={next => router.push(`/missions?lesson=${next.challenge.id}`)} />
    </div>
  );
}
