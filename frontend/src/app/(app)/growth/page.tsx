"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { buttonVariants } from "@/components/ui/button";
import { GrowthDashboard } from "@/features/growth/growth-dashboard";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";

export default function GrowthPage() {
  const { t } = useI18n();
  const [sample, setSample] = useState(false);
  const growth = useQuery({
    queryKey: ["growth", sample ? "sample" : "mine"],
    queryFn: () => api.growth(sample),
    refetchOnMount: "always",
  });

  return (
    <div className="space-y-5">
      <h1 className="text-2xl font-extrabold">{t("growth.title")}</h1>
      <div className="grid grid-cols-2 gap-1 rounded-full bg-muted p-1">
        {[false, true].map((value) => (
          <button
            key={String(value)}
            type="button"
            aria-pressed={sample === value}
            onClick={() => setSample(value)}
            className={cn("rounded-full py-2 text-sm font-semibold text-muted-foreground", sample === value && "bg-card text-foreground shadow-sm")}
          >
            {t(value ? "growth.sample" : "growth.mine")}
          </button>
        ))}
      </div>

      {sample && (
        <p role="note" className="rounded-2xl border-2 border-dashed border-orange bg-orange/10 p-3 text-sm font-semibold">
          {t("growth.sampleNote")}
        </p>
      )}

      {growth.isError ? (
        <ErrorState error={growth.error} onRetry={() => growth.refetch()} />
      ) : !growth.data ? (
        <LoadingCards />
      ) : !sample && growth.data.concepts.length === 0 && growth.data.missions_completed === 0 ? (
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
