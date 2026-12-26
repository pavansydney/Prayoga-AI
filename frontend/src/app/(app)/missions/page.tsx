"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { ConceptArt } from "@/components/illustrations/concept-art";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { MissionStatusBadge } from "@/features/missions/status-badge";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";

export default function MissionsPage() {
  const { t } = useI18n();
  const missions = useQuery({ queryKey: ["missions"], queryFn: api.missions });

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">{t("missions.title")}</h1>
        <p className="text-muted-foreground">{t("missions.subtitle")}</p>
      </div>
      {missions.isError ? (
        <ErrorState error={missions.error} onRetry={() => missions.refetch()} />
      ) : !missions.data ? (
        <LoadingCards />
      ) : (
        <ul className="grid gap-4 sm:grid-cols-2">
          {missions.data.map((mission) => (
            <li key={mission.id}>
              <Link href={`/missions/${mission.id}`} className="surface block h-full overflow-hidden transition-transform hover:-translate-y-0.5">
                <ConceptArt concept={mission.concept.id} className="aspect-video w-full" />
                <div className="space-y-2 p-4">
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-muted-foreground">
                      {mission.concept.name} · {t("common.minutes", { n: mission.estimated_minutes })}
                    </span>
                    <MissionStatusBadge status={mission.status} />
                  </div>
                  <h2 className="text-lg font-bold">{mission.title}</h2>
                  <p className="text-sm text-muted-foreground">{mission.objective}</p>
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
