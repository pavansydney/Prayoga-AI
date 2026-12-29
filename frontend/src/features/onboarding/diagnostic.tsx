"use client";

import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { useI18n } from "@/hooks/use-i18n";

export function Diagnostic() {
  const { t } = useI18n();
  const router = useRouter();
  const finish = () => router.push("/home");

  return (
    <div className="surface space-y-4 p-6 text-center">
      <h1 className="text-2xl font-extrabold">{t("onboarding.diagnostic")}</h1>
      <p className="text-muted-foreground">{t("onboarding.diagnosticText")}</p>
      <Button className="h-12 w-full rounded-full font-bold" onClick={() => router.push("/ask")}>
        {t("onboarding.diagnosticStart")}
      </Button>
      <Button variant="ghost" className="h-11 w-full rounded-full" onClick={finish}>
        {t("common.skip")}
      </Button>
    </div>
  );
}
