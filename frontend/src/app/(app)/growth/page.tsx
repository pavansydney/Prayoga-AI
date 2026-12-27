"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { buttonVariants } from "@/components/ui/button";
import { GrowthDashboard } from "@/features/growth/growth-dashboard";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";

export default function GrowthPage() {
  const { t } = useI18n();
  const growth = useQuery({
    queryKey: ["growth", "mine"],
    queryFn: api.growth,
    refetchOnMount: "always",
  });

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-extrabold">{t("growth.title")}</h1>
      {growth.isError ? (
        <ErrorState error={growth.error} onRetry={() => growth.refetch()} />
      ) : !growth.data ? (
        <LoadingCards />
      ) : growth.data.concepts.length === 0 && growth.data.missions_completed === 0 ? (
        <div className="surface space-y-4 p-8 text-center">
          <p className="text-muted-foreground">{t("growth.empty")}</p>
          <Link href="/discover" className={cn(buttonVariants(), "h-11 rounded-full px-6 font-bold")}>
            {t("growth.startNow")}
          </Link>
        </div>
      ) : (
        <GrowthDashboard data={growth.data} />
      )}
    </div>
  );
}
