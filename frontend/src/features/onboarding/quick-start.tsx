"use client";

import { useMutation } from "@tanstack/react-query";
import { ChefHat, Loader2, Rocket, ShoppingBag, Trophy } from "lucide-react";
import { useRouter } from "next/navigation";
import { ConceptArt } from "@/components/illustrations/concept-art";
import { Button } from "@/components/ui/button";
import { useI18n } from "@/hooks/use-i18n";
import { useStartSession } from "@/hooks/use-session";
import { api } from "@/services/api";

const TOPICS = [
  { key: "cricket", icon: Trophy },
  { key: "shopping", icon: ShoppingBag },
  { key: "cooking", icon: ChefHat },
  { key: "space", icon: Rocket },
] as const;

type Topic = (typeof TOPICS)[number]["key"];

/** One tap from the first screen to a first challenge; the profile can be edited later. */
export function QuickStart({ onProfile }: { onProfile: () => void }) {
  const { t, language } = useI18n();
  const router = useRouter();
  const startSession = useStartSession();
  const start = useMutation({
    mutationFn: (topic: Topic) =>
      api.onboard({ nickname: t("start.guest"), grade: 7, language, interests: [topic], goals: ["practical-thinking"] }),
    onSuccess: (session, topic) => {
      startSession(session);
      router.push(`/ask?start=${encodeURIComponent(t(`start.ask.${topic}`))}`);
    },
  });
  const busy = start.isPending || start.isSuccess;

  return (
    <div className="space-y-5 text-center">
      <div className="surface overflow-hidden">
        <ConceptArt concept="percentages" className="max-h-40 w-full" />
      </div>
      <div className="space-y-2">
        <h1 className="text-3xl font-extrabold text-balance">{t("start.headline")}</h1>
        <p className="text-muted-foreground">{t("start.sub")}</p>
      </div>
      <p className="font-bold text-primary">{t("start.pick")}</p>
      <div className="grid grid-cols-2 gap-3">
        {TOPICS.map(({ key, icon: Icon }) => (
          <Button key={key} variant="secondary" disabled={busy} onClick={() => start.mutate(key)}
            className="h-auto min-h-20 flex-col gap-1 rounded-3xl text-base font-bold">
            {busy && start.variables === key ? <Loader2 className="size-6 animate-spin" aria-hidden="true" />
              : <Icon className="size-6" aria-hidden="true" />}
            {t(`start.${key}`)}
          </Button>
        ))}
      </div>
      <p className="text-xs text-muted-foreground">{t("start.free")}</p>
      {start.error && (
        <p role="alert" className="text-sm font-semibold text-destructive">
          {t(start.error.message === "network" ? "common.offline" : "common.error")}
        </p>
      )}
      <Button variant="link" disabled={busy} onClick={onProfile}>{t("start.profile")}</Button>
    </div>
  );
}
