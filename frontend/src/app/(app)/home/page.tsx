"use client";

import { useQuery } from "@tanstack/react-query";
import { ChevronRight, Compass, Flag, Mic, ScanLine } from "lucide-react";
import Link from "next/link";
import { ConceptArt } from "@/components/illustrations/concept-art";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { TalkLink } from "@/features/studio/talk-link";
import { useI18n } from "@/hooks/use-i18n";
import { useProfile } from "@/hooks/use-session";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
import type { Challenge } from "@/types/api";

export default function HomePage() {
  const { t } = useI18n();
  const profile = useProfile();
  const picks = useQuery({ queryKey: ["recommendations", 3], queryFn: () => api.recommendations(3) });
  const saved = useQuery({ queryKey: ["saved"], queryFn: api.saved });

  const shortcuts = [
    { href: "/discover", key: "home.quickDiscover", icon: Compass, tint: "bg-secondary text-primary" },
    { href: "/scan", key: "home.quickScan", icon: ScanLine, tint: "bg-teal/15 text-teal-ink" },
    { href: "/missions", key: "home.quickMissions", icon: Flag, tint: "bg-orange/15 text-orange-ink" },
  ] as const;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-extrabold">{t("home.greeting", { name: profile.data?.nickname ?? "" })}</h1>
        <p className="text-muted-foreground">{t("home.subtitle")}</p>
      </div>

      <Link href="/ask" className="surface flex items-center gap-4 border-2 border-orange/40 p-4">
        <span className="grid size-12 shrink-0 place-items-center rounded-full bg-orange text-navy">
          <Mic className="size-6" aria-hidden="true" />
        </span>
        <span className="min-w-0 flex-1">
          <span className="block font-bold">{t("nav.ask")}</span>
          <span className="block text-sm text-muted-foreground">{t("lab.how")}</span>
        </span>
        <ChevronRight className="size-5 shrink-0 text-muted-foreground" aria-hidden="true" />
      </Link>

      <TalkLink />
      <ul className="grid grid-cols-3 gap-3">
        {shortcuts.map(({ href, key, icon: Icon, tint }) => (
          <li key={href}>
            <Link href={href} className="surface flex h-full flex-col items-center gap-2 p-3 text-center text-sm font-semibold">
              <span className={cn("grid size-11 place-items-center rounded-2xl", tint)}>
                <Icon className="size-5" aria-hidden="true" />
              </span>
              {t(key)}
            </Link>
          </li>
        ))}
      </ul>

      <section className="space-y-3">
        <h2 className="text-lg font-bold">{t("home.upNext")}</h2>
        {picks.isError ? (
          <ErrorState error={picks.error} onRetry={() => picks.refetch()} />
        ) : !picks.data ? (
          <LoadingCards count={1} />
        ) : (
          <ChallengeList items={picks.data} showReason />
        )}
      </section>

      <section className="space-y-3">
        <h2 className="text-lg font-bold">{t("home.saved")}</h2>
        {saved.data?.length ? (
          <ChallengeList items={saved.data} />
        ) : (
          <p className="rounded-3xl border border-dashed p-5 text-sm text-muted-foreground">{t("home.savedEmpty")}</p>
        )}
      </section>
    </div>
  );
}

function ChallengeList({ items, showReason }: { items: Challenge[]; showReason?: boolean }) {
  const { t } = useI18n();
  return (
    <ul className="space-y-3">
      {items.map((item) => (
        <li key={item.id}>
          <Link href={`/challenge/${item.id}`} className="surface flex items-center gap-4 p-3 transition-transform hover:-translate-y-0.5">
            <ConceptArt concept={item.concept.id} challenge={item.id} className="h-16 w-24 shrink-0 rounded-2xl" />
            <span className="min-w-0 flex-1">
              <span className="block truncate font-bold">{item.title}</span>
              <span className="block truncate text-xs text-muted-foreground">
                {item.concept.name} · {t("common.minutes", { n: item.estimated_minutes })}
              </span>
              {showReason && item.reasons[0] && (
                <span className="text-xs font-semibold text-teal-ink">{t(`reason.${item.reasons[0]}`)}</span>
              )}
            </span>
            <ChevronRight className="size-5 shrink-0 text-muted-foreground" aria-label={t("challenge.open")} />
          </Link>
        </li>
      ))}
    </ul>
  );
}
