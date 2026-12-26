"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import type { MessageKey } from "@/locales/en";
import { api } from "@/services/api";
import type { Mission, MissionField } from "@/types/api";

function fieldSchema(field: MissionField) {
  const required = z.string().trim().min(1, "validation.required");
  if (field.kind === "number") {
    return required.refine((v) => Number(v.replace(/,/g, "")) > 0, "validation.number");
  }
  if (field.kind === "text") return z.string().trim().min(10, "validation.text").max(500, "validation.text");
  return required;
}

export function MissionForm({ mission }: { mission: Mission }) {
  const { t } = useI18n();
  const client = useQueryClient();
  const schema = z.object(Object.fromEntries(mission.fields.map((f) => [f.id, fieldSchema(f)])));
  const form = useForm<Record<string, string>>({
    resolver: zodResolver(schema),
    defaultValues: Object.fromEntries(mission.fields.map((f) => [f.id, ""])),
  });
  const submit = useMutation({
    mutationFn: (values: Record<string, string>) => api.submitMission(mission.id, values),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: ["missions"] });
      client.invalidateQueries({ queryKey: ["growth"] });
    },
  });

  const resultKey = { verified: "missions.resultVerified", needs_review: "missions.resultReview", self_review: "missions.resultSaved" } as const;

  return (
    <form noValidate className="surface space-y-4 p-5" onSubmit={form.handleSubmit((values) => submit.mutate(values))}>
      <h2 className="text-lg font-bold">{t("missions.submit")}</h2>
      <p className="text-sm text-muted-foreground">{mission.submission}</p>

      {mission.fields.map((field) => {
        const error = form.formState.errors[field.id]?.message;
        const common = { "aria-invalid": Boolean(error), ...form.register(field.id) };
        return (
          <div key={field.id} className="space-y-1">
            {field.kind === "choice" ? (
              <fieldset className="space-y-2">
                <legend className="font-semibold">{field.label}</legend>
                <div className="flex flex-wrap gap-2">
                  {field.options.map((option) => (
                    <label key={option.id} className="flex min-h-11 items-center gap-2 rounded-full border-2 px-4 font-medium has-checked:border-primary has-checked:bg-secondary">
                      <input type="radio" value={option.id} className="accent-primary" {...common} />
                      {option.text}
                    </label>
                  ))}
                </div>
              </fieldset>
            ) : (
              <label className="block space-y-1">
                <span className="font-semibold">{field.label}</span>
                {field.kind === "text" ? (
                  <textarea rows={4} maxLength={500} className="w-full rounded-2xl border border-input bg-card p-3" {...common} />
                ) : (
                  <Input inputMode="decimal" className="h-11 rounded-2xl" {...common} />
                )}
              </label>
            )}
            {error && (
              <p role="alert" className="text-sm font-semibold text-destructive">
                {t(error as MessageKey)}
              </p>
            )}
          </div>
        );
      })}

      <Button type="submit" className="h-12 w-full rounded-full font-bold" disabled={submit.isPending}>
        {t("missions.send")}
      </Button>

      <div role="status" className="empty:hidden">
        {submit.data && (
          <div className={cn("rounded-2xl p-4", submit.data.status === "needs_review" ? "bg-orange/15 text-orange-ink" : "bg-success/15 text-success-ink")}>
            <p className="font-bold">{t(resultKey[submit.data.status])}</p>
            <p className="text-sm">{submit.data.detail}</p>
          </div>
        )}
      </div>
      {submit.isError && (
        <p role="alert" className="text-sm font-semibold text-destructive">
          {submit.error.message === "network" ? t("common.offline") : t("common.error")}
        </p>
      )}
    </form>
  );
}
