"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { AnimatePresence, motion } from "framer-motion";
import { Camera } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { DemoReceipt } from "@/features/scan/demo-receipt";
import { ObjectGrid } from "@/features/scan/object-grid";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";
import { api } from "@/services/api";
import type { DemoObject } from "@/types/api";

const MAX_BYTES = 8 * 1024 * 1024;
const IMAGE_TYPES = ["image/jpeg", "image/png", "image/webp"];
const TABS = ["objects", "photo", "describe"] as const;
type Tab = (typeof TABS)[number];
const TAB_KEYS = { objects: "scan.tabObjects", photo: "scan.tabPhoto", describe: "scan.tabDescribe" } as const;

export function ScanStudio() {
  const { t } = useI18n();
  const [tab, setTab] = useState<Tab>("objects");
  const [selectedId, setSelectedId] = useState<string>();
  const [photo, setPhoto] = useState<string>();
  const [fileError, setFileError] = useState<"scan.fileType" | "scan.fileSize">();
  const [description, setDescription] = useState("");
  const confirmRef = useRef<HTMLDivElement>(null);
  const objects = useQuery({ queryKey: ["objects"], queryFn: api.demoObjects });
  const search = useMutation({ mutationFn: api.describeObject });

  useEffect(() => () => void (photo && URL.revokeObjectURL(photo)), [photo]);

  const selected = objects.data?.find((o) => o.id === selectedId);
  const select = (id: string) => {
    setSelectedId(id);
    requestAnimationFrame(() => confirmRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" }));
  };

  const onFile = (file: File | undefined) => {
    if (!file) return;
    setSelectedId(undefined);
    const problem = !IMAGE_TYPES.includes(file.type) ? "scan.fileType" : file.size > MAX_BYTES ? "scan.fileSize" : undefined;
    setFileError(problem);
    // The image is previewed locally only; nothing is sent to the server in this phase.
    setPhoto(problem ? undefined : URL.createObjectURL(file));
  };

  if (objects.isError) return <ErrorState error={objects.error} onRetry={() => objects.refetch()} />;

  const grid = (items: DemoObject[]) => <ObjectGrid objects={items} selected={selectedId} onSelect={select} />;
  const matches = search.data;

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-extrabold">{t("scan.title")}</h1>
        <p className="text-muted-foreground">{t("scan.subtitle")}</p>
      </div>

      <div role="tablist" className="grid grid-cols-3 gap-1 rounded-full bg-muted p-1">
        {TABS.map((id) => (
          <button
            key={id}
            type="button"
            role="tab"
            id={`tab-${id}`}
            aria-selected={tab === id}
            aria-controls="scan-panel"
            onClick={() => {
              setTab(id);
              setSelectedId(undefined);
            }}
            className={cn("rounded-full py-2 text-sm font-semibold text-muted-foreground", tab === id && "bg-card text-foreground shadow-sm")}
          >
            {t(TAB_KEYS[id])}
          </button>
        ))}
      </div>

      <div id="scan-panel" role="tabpanel" aria-labelledby={`tab-${tab}`} className="space-y-4">
        {!objects.data ? (
          <LoadingCards count={1} />
        ) : tab === "objects" ? (
          grid(objects.data)
        ) : tab === "photo" ? (
          <>
            <label className="surface flex cursor-pointer flex-col items-center gap-3 border-2 border-dashed p-8 text-center font-semibold has-focus-visible:ring-3 has-focus-visible:ring-ring/50">
              <Camera className="size-10 text-primary" aria-hidden="true" />
              {t("scan.takePhoto")}
              <span className="text-xs font-normal text-muted-foreground">{t("scan.photoPrivacy")}</span>
              <input
                type="file"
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
                <p className="rounded-2xl bg-secondary p-3 text-sm font-semibold text-secondary-foreground">{t("scan.noVision")}</p>
                {grid(objects.data)}
              </>
            )}
          </>
        ) : (
          <>
            <form
              className="flex gap-2"
              onSubmit={(event) => {
                event.preventDefault();
                setSelectedId(undefined);
                if (description.trim().length >= 2) search.mutate(description.trim());
              }}
            >
              <Input
                className="h-12 rounded-2xl"
                maxLength={200}
                aria-label={t("scan.describeLabel")}
                placeholder={t("scan.describePlaceholder")}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
              <Button type="submit" className="h-12 rounded-full px-5" disabled={description.trim().length < 2 || search.isPending}>
                {t("scan.find")}
              </Button>
            </form>
            {search.isError && <ErrorState error={search.error} />}
            {matches && matches.length === 0 && (
              <p role="status" className="text-sm font-semibold">
                {t("scan.noMatch")}
              </p>
            )}
            {matches && grid(matches.length ? matches : objects.data)}
          </>
        )}
      </div>

      <div ref={confirmRef} className="scroll-mb-28">
        <AnimatePresence mode="wait">
          {selected && (
            <motion.section
              key={selected.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              className="surface space-y-4 p-5"
              aria-live="polite"
            >
              <h2 className="text-xl font-extrabold">{t("scan.confirm", { object: selected.name })}</h2>
              {selected.id === "receipt" && tab === "objects" && <DemoReceipt />}
              <p className="text-muted-foreground">{selected.notice}</p>
              <div>
                <p className="mb-2 text-sm font-bold">{t("scan.concepts")}</p>
                <ul className="flex flex-wrap gap-2">
                  {selected.concepts.map((concept) => (
                    <li key={concept.id}>
                      <Link href={`/discover?concept=${concept.id}`} className="inline-block rounded-full bg-secondary px-3 py-1 text-sm font-semibold text-secondary-foreground">
                        {concept.name}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
              <div className="flex gap-2">
                <Button variant="ghost" className="h-11 rounded-full px-4" onClick={() => setSelectedId(undefined)}>
                  {t("scan.no")}
                </Button>
                <Link href={`/challenge/${selected.challenge_id}?from=scan`} className={cn(buttonVariants(), "h-11 flex-1 rounded-full font-bold")}>
                  {t("scan.yes")}
                </Link>
              </div>
            </motion.section>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
