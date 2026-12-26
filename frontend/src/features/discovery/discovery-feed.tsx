"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { Button, buttonVariants } from "@/components/ui/button";
import { ChallengePlayer } from "@/features/challenge/challenge-player";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
import type { Feed } from "@/types/api";

/** A vertical, swipeable session of five ideas with a deliberate stopping point. */
export function DiscoveryFeed({ concept }: { concept?: string }) {
  const { t } = useI18n();
  const client = useQueryClient();
  const [seen, setSeen] = useState<string[]>([]);
  const queryKey = ["feed", concept ?? "all", seen];
  const feed = useQuery({
    queryKey,
    queryFn: async () => {
      // A refetch (such as a language switch) re-reads the same cards instead of re-ranking them.
      const current = client.getQueryData<Feed>(queryKey);
      if (!current?.items.length) return api.feed(seen, concept);
      return { ...current, items: await Promise.all(current.items.map((item) => api.challenge(item.id))) };
    },
    staleTime: Infinity,
    // Keep a session stable while the student moves around the app.
    gcTime: 30 * 60_000,
  });

  useEffect(() => {
    const root = document.documentElement;
    root.style.scrollSnapType = "y proximity";
    return () => {
      root.style.scrollSnapType = "";
    };
  }, []);

  const scrollTo = (id: string) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });

  if (feed.isError) return <ErrorState error={feed.error} onRetry={() => feed.refetch()} />;

  const items = feed.data?.items ?? [];
  const nextBatch = () => {
    setSeen([...seen, ...items.map((i) => i.id)]);
    window.scrollTo({ top: 0 });
  };
  const conceptName = concept ? items[0]?.concept.name : undefined;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">{t("discover.title")}</h1>
        <p className="text-sm text-muted-foreground">
          {conceptName ? t("discover.filtered", { concept: conceptName }) : t("discover.subtitle")}
        </p>
        {concept && (
          <Link href="/discover" className="text-sm font-semibold text-primary underline">
            {t("discover.showAll")}
          </Link>
        )}
      </div>

      {!feed.data ? (
        <LoadingCards />
      ) : items.length === 0 ? (
        <div className="surface space-y-4 p-6 text-center">
          <p className="text-muted-foreground">{t("discover.empty")}</p>
          {seen.length > 0 && (
            <Button variant="outline" className="h-11 rounded-full px-6" onClick={() => setSeen([])}>
              {t("discover.restart")}
            </Button>
          )}
        </div>
      ) : (
        <>
          {items.map((item, index) => (
            <section key={`${item.id}-${item.title}`} id={`card-${item.id}`} className="min-h-[70dvh] scroll-mt-20 snap-start">
              <ChallengePlayer
                challenge={item}
                source="feed"
                onNext={(nextId) => {
                  if (items.some((i) => i.id === nextId)) scrollTo(`card-${nextId}`);
                  else scrollTo(items[index + 1] ? `card-${items[index + 1].id}` : "feed-end");
                }}
              />
            </section>
          ))}
          <section id="feed-end" className="surface snap-start scroll-mt-20 space-y-4 p-8 text-center">
            <h2 className="text-2xl font-extrabold">{t("discover.doneTitle")}</h2>
            <p className="text-muted-foreground">{t("discover.doneText", { n: items.length })}</p>
            <Link href="/growth" className={cn(buttonVariants(), "h-12 w-full rounded-full font-bold")}>
              {t("discover.seeGrowth")}
            </Link>
            <Button variant="outline" className="h-11 w-full rounded-full" onClick={nextBatch}>
              {t("discover.more")}
            </Button>
          </section>
        </>
      )}
    </div>
  );
}
