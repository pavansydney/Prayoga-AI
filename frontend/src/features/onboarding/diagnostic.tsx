"use client";

import { useQuery } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { Button } from "@/components/ui/button";
import { ChallengePlayer } from "@/features/challenge/challenge-player";
import { useI18n } from "@/hooks/use-i18n";
import { api } from "@/services/api";

/** Optional warm-up: its textbook answers give the knowledge-gap indicator a starting point. */
export function Diagnostic() {
  const { t } = useI18n();
  const router = useRouter();
  const [started, setStarted] = useState(false);
  const [index, setIndex] = useState(0);
  const [resolved, setResolved] = useState(false);
  const questions = useQuery({ queryKey: ["diagnostic"], queryFn: api.diagnostic, enabled: started });

  const finish = () => router.push("/home");

  if (!started) {
    return (
      <div className="surface space-y-4 p-6 text-center">
        <h1 className="text-2xl font-extrabold">{t("onboarding.diagnostic")}</h1>
        <p className="text-muted-foreground">{t("onboarding.diagnosticText")}</p>
        <Button className="h-12 w-full rounded-full font-bold" onClick={() => setStarted(true)}>
          {t("onboarding.diagnosticStart")}
        </Button>
        <Button variant="ghost" className="h-11 w-full rounded-full" onClick={finish}>
          {t("common.skip")}
        </Button>
      </div>
    );
  }
  if (questions.isError) return <ErrorState error={questions.error} onRetry={() => questions.refetch()} />;
  if (!questions.data) return <LoadingCards count={1} />;

  const last = index === questions.data.length - 1;
  const current = questions.data[index];
  return (
    <div className="space-y-4">
      <p className="text-sm font-bold text-muted-foreground">
        {t("onboarding.question", { n: index + 1, total: questions.data.length })}
      </p>
      <ChallengePlayer
        key={`${current.id}-${current.title}`}
        challenge={current}
        source="diagnostic"
        showArt={false}
        headingLevel="h1"
        onResolved={() => setResolved(true)}
      />
      <div className="flex gap-2">
        <Button variant="ghost" className="h-11 rounded-full px-5" onClick={finish}>
          {t("common.skip")}
        </Button>
        <Button
          className="h-11 flex-1 rounded-full font-bold"
          variant={resolved ? "default" : "outline"}
          onClick={() => {
            if (last) return finish();
            setIndex(index + 1);
            setResolved(false);
          }}
        >
          {t(last ? "onboarding.enter" : "onboarding.nextQuestion")}
        </Button>
      </div>
    </div>
  );
}
