"use client";

import { AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useI18n } from "@/hooks/use-i18n";
import { ApiError } from "@/services/api";

export function LoadingCards({ count = 2 }: { count?: number }) {
  const { t } = useI18n();
  return (
    <div className="space-y-4" role="status" aria-label={t("common.loading")}>
      {Array.from({ length: count }, (_, i) => (
        <Skeleton key={i} className="h-56 w-full rounded-3xl" />
      ))}
    </div>
  );
}

export function ErrorState({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const { t } = useI18n();
  const status = error instanceof ApiError ? error.status : undefined;
  const message =
    status === 404 ? t("common.notFound") : status === 0 || (status ?? 0) >= 500 ? t("common.offline") : t("common.error");
  return (
    <div role="alert" className="surface flex flex-col items-center gap-4 p-8 text-center">
      <AlertCircle className="size-8 text-orange" aria-hidden="true" />
      <p className="text-muted-foreground">{message}</p>
      {onRetry && (
        <Button onClick={onRetry} className="h-11 rounded-full px-6">
          {t("common.retry")}
        </Button>
      )}
    </div>
  );
}
