"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { Camera } from "lucide-react";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ChallengeStage } from "@/features/studio/challenge-stage";
import { aiErrorKey } from "@/features/studio/errors";
import type { StudioChallenge } from "@/types/api";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
const MAX_BYTES = 8 * 1024 * 1024;
const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];
const TABS = ["photo", "describe"] as const;
type Tab = (typeof TABS)[number];
const TAB_KEYS = { photo: "scan.tabPhoto", describe: "scan.tabDescribe" } as const;

export function ScanStudio() {
  const { t, language } = useI18n();
  const [current, setCurrent] = useState<StudioChallenge | null>(null);
  const [goal, setGoal] = useState("");
  const [count, setCount] = useState("");
  const [total, setTotal] = useState("");
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const read = useMutation({
    mutationFn: api.readReceipt,
    onSuccess: (line) => {
      setCount(String(line.count));
      setTotal(String(line.total));
    },
  });
  const create = useMutation({
    mutationFn: () => api.receiptExercise(Number(count), Number(total), language, goal.trim() || undefined),
    onSuccess: setCurrent,
  });
  const [tab, setTab] = useState<Tab>("photo");

  const [photo, setPhoto] = useState<string>();
  const [fileError, setFileError] = useState<"scan.fileType" | "scan.fileSize">();
  const [description, setDescription] = useState("");
  const describe = useMutation({
    mutationFn: () => api.generate({ request: description.trim(), language }),
    onSuccess: setCurrent,
  });
  const busy = read.isPending || create.isPending || describe.isPending;
  useEffect(() => () => void (photo && URL.revokeObjectURL(photo)), [photo]);

  const onFile = (file: File | undefined) => {
    if (!file) return;

    const problem = !IMAGE_TYPES.includes(file.type) ? "scan.fileType" : file.size > MAX_BYTES ? "scan.fileSize" : undefined;
    setFileError(problem);
    read.reset();
    create.reset();
    setGoal("");
    setCount("");
    setTotal("");
    setPhoto(problem ? undefined : URL.createObjectURL(file));
  };

  if (current) {
    return (
      <div className="space-y-4">
        <Button variant="outline" onClick={() => setCurrent(null)}>{t("scan.no")}</Button>
        <ChallengeStage key={current.challenge.id} data={current} maxSeconds={status.data?.max_recording_seconds ?? 20}
          voiceEnabled={Boolean(status.data?.voice_input && status.data.key_present)}
          translationEnabled={Boolean(status.data?.translation && status.data.key_present)} onMove={setCurrent} />
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">{t("scan.title")}</h1>
        <p className="text-muted-foreground">{t("scan.subtitle")}</p>
      </div>

      <div role="tablist" className="grid grid-cols-2 gap-1 rounded-full bg-muted p-1">
        {TABS.map((id) => (
          <button
            key={id}
            type="button"
            role="tab"
            disabled={busy}
            id={`tab-${id}`}
            aria-selected={tab === id}
            aria-controls="scan-panel"
            onClick={() => {
              setTab(id);

            }}
            className={cn("rounded-full py-2 text-sm font-semibold text-muted-foreground", tab === id && "bg-card text-foreground shadow-sm")}
          >
            {t(TAB_KEYS[id])}
          </button>
        ))}
      </div>

      <div id="scan-panel" role="tabpanel" aria-labelledby={`tab-${tab}`} className="space-y-4">
        {tab === "photo" ? (
          <>
            <label className="surface flex cursor-pointer flex-col items-center gap-3 border-2 border-dashed p-8 text-center font-semibold has-focus-visible:ring-3 has-focus-visible:ring-ring/50">
              <Camera className="size-10 text-primary" aria-hidden="true" />
              {t("scan.takePhoto")}
              <span className="text-xs font-normal text-muted-foreground">{t("scan.photoPrivacy")}</span>
              <input
                type="file"
                disabled={busy}
                accept={IMAGE_TYPES.join(",")}
                capture="environment"
                className="sr-only"
                onChange={(e) => onFile(e.target.files?.[0])}
              />
            </label>
            {fileError && (
              <p role="alert" className="text-sm font-semibold text-destructive">
                {t(fileError)}
              </p>
            )}
            {photo && (
              <>
                {/* eslint-disable-next-line @next/next/no-img-element -- local object URL */}
                <img src={photo} alt={t("scan.previewAlt")} className="max-h-72 w-full rounded-3xl object-contain" />
                {!read.data && (
                  <Button className="w-full rounded-full" disabled={busy} onClick={() => read.mutate(photo)}>
                    {read.isPending ? t("scan.reading") : t("scan.send")}
                  </Button>
                )}
                {read.error && <p role="alert">{t(aiErrorKey(read.error))}</p>}
                {read.data && (
                  <form className="surface space-y-4 p-5" onSubmit={(event) => {
                    event.preventDefault();
                    if (!busy) create.mutate();
                  }}>
                    <p className="text-sm font-semibold">{t("scan.review")}</p>
                    <div className="grid grid-cols-2 gap-3">
                      <label>{t("scan.count")}
                        <Input required type="number" min={2} max={1000} value={count} onChange={(e) => setCount(e.target.value)} />
                      </label>
                      <label>{t("scan.receiptTotal")} (₹)
                        <Input required type="number" step="0.01" min={0.01} max={100000} value={total} onChange={(e) => setTotal(e.target.value)} />
                      </label>
                    </div>
                    <label className="block space-y-2">{t("path.receipt")}
                      <Input maxLength={120} minLength={2} value={goal} onChange={e => setGoal(e.target.value)} />
                    </label>
                    <Button type="submit" disabled={busy} className="w-full rounded-full">
                      {busy ? t("studio.creating") : t("scan.yes")}
                    </Button>
                    {create.error && <p role="alert">{t(aiErrorKey(create.error))}</p>}
                  </form>
                )}
              </>
            )}
          </>
        ) : (
          <>
            <form className="space-y-3" onSubmit={e => {
              e.preventDefault();
              if (!busy && description.trim().length >= 2) describe.mutate();
            }}>
              <Input required maxLength={500} value={description} onChange={e => setDescription(e.target.value)}
                aria-label={t("studio.prompt")} placeholder={t("studio.prompt")} />
              <Button type="submit" className="w-full rounded-full" disabled={busy || description.trim().length < 2}>
                {t(busy ? "studio.creating" : "studio.go")}
              </Button>
              {describe.error && <p role="alert">{t(aiErrorKey(describe.error))}</p>}
            </form>
          </>
        )}
      </div>
    </div>
  );
}
