"use client";

import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { use } from "react";
import { ConceptArt } from "@/components/illustrations/concept-art";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { MissionForm } from "@/features/missions/mission-form";
import { MissionStatusBadge } from "@/features/missions/status-badge";
import { useI18n } from "@/hooks/use-i18n";
import { api, ApiError } from "@/services/api";

export default function MissionPage({ params }: PageProps<"/missions/[id]">) {
  const { id } = use(params);
  const { t } = useI18n();
  const missions = useQuery({ queryKey: ["missions"], queryFn: api.missions });

  if (missions.isError) return <ErrorState error={missions.error} onRetry={() => missions.refetch()} />;
  if (!missions.data) return <LoadingCards />;
  const mission = missions.data.find((m) => m.id === id);
  if (!mission) return <ErrorState error={new ApiError(404, "not found")} />;

  const lists = [
    { title: t("missions.materials"), items: mission.materials },
    { title: t("missions.steps"), items: mission.instructions, ordered: true },
  ];

  return (
    <div className="space-y-4">
      <Link href="/missions" className="inline-flex items-center gap-1 text-sm font-semibold text-primary">
        <ArrowLeft className="size-4" aria-hidden="true" />
        {t("missions.back")}
      </Link>
      <article className="surface overflow-hidden">
        <ConceptArt concept={mission.concept.id} className="aspect-video max-h-56 w-full" />
        <div className="space-y-4 p-5">
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold text-muted-foreground">
            <span>{mission.concept.name}</span>
            <span aria-hidden="true">·</span>
            <span>{t("challenge.level", { n: mission.difficulty })}</span>
            <span aria-hidden="true">·</span>
            <span>{t("common.minutes", { n: mission.estimated_minutes })}</span>
            <MissionStatusBadge status={mission.status} />
          </div>
          <h1 className="text-2xl font-extrabold">{mission.title}</h1>
          <div>
            <h2 className="font-bold">{t("missions.objective")}</h2>
            <p>{mission.objective}</p>
          </div>
          <div className="flex gap-3 rounded-2xl bg-orange/10 p-4">
            <ShieldCheck className="size-5 shrink-0 text-orange-ink" aria-hidden="true" />
            <div>
              <h2 className="font-bold">{t("missions.safety")}</h2>
              <p className="text-sm">{mission.safety}</p>
            </div>
          </div>
          {lists.map(({ title, items, ordered }) => {
            const List = ordered ? "ol" : "ul";
            return (
              <div key={title}>
                <h2 className="font-bold">{title}</h2>
                <List className={ordered ? "list-decimal space-y-1 pl-5" : "list-disc space-y-1 pl-5"}>
                  {items.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </List>
              </div>
            );
          })}
          <div>
            <h2 className="font-bold">{t("missions.expect")}</h2>
            <p>{mission.observations}</p>
          </div>
          <div>
            <h2 className="font-bold">{t("missions.criteria")}</h2>
            <ul className="list-disc pl-5">
              {mission.criteria.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </div>
        </div>
      </article>
      <MissionForm key={`${mission.id}-${mission.title}`} mission={mission} />
    </div>
  );
}
