"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation } from "@tanstack/react-query";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowLeft, Play, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { ConceptArt } from "@/components/illustrations/concept-art";
import { LanguageSwitcher } from "@/components/layout/language-switcher";
import { Logo } from "@/components/layout/logo";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Diagnostic } from "@/features/onboarding/diagnostic";
import { GoalPicker, GradePicker, InterestPicker } from "@/features/profile/pickers";
import { profileSchema, type ProfileForm } from "@/features/profile/schema";
import { LANGUAGE_OPTIONS, useI18n } from "@/hooks/use-i18n";
import { useStartSession } from "@/hooks/use-session";
import { cn } from "@/lib/utils";
import type { MessageKey } from "@/locales/en";
import { api } from "@/services/api";
import { setLanguage } from "@/stores/preferences";
import type { ProfileInput } from "@/types/api";

const STEPS = ["language", "about", "interests", "goals"] as const;

export function OnboardingFlow() {
  const { t, language } = useI18n();
  const router = useRouter();
  const startSession = useStartSession();
  const [step, setStep] = useState(-1);
  const [done, setDone] = useState(false);

  const form = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: { language, nickname: "", grade: 7, interests: [], goals: [] },
  });
  const { errors } = form.formState;

  const demo = useMutation({
    mutationFn: () => api.startDemo(language),
    onSuccess: (session) => {
      startSession(session);
      router.push("/home");
    },
  });
  const create = useMutation({
    mutationFn: (values: ProfileForm) => api.onboard({ ...values, language } as ProfileInput),
    onSuccess: (session) => {
      startSession(session);
      setDone(true);
    },
  });

  const next = async () => {
    const fields = { language: [], about: ["nickname", "grade"], interests: ["interests"], goals: ["goals"] } as const;
    if (!(await form.trigger([...fields[STEPS[step]]]))) return;
    if (step < STEPS.length - 1) setStep(step + 1);
    else form.handleSubmit((values) => create.mutate(values))();
  };

  const failure = demo.error ?? create.error;
  const errorText = (message?: string) =>
    message ? (
      <p role="alert" className="text-sm font-semibold text-destructive">
        {t(message as MessageKey)}
      </p>
    ) : null;

  return (
    <div className="mx-auto flex min-h-dvh max-w-lg flex-col px-4 py-4">
      <header className="flex items-center justify-between">
        <Logo />
        {!done && <LanguageSwitcher />}
      </header>

      <main className="flex flex-1 flex-col justify-center py-6">
        {done ? (
          <Diagnostic />
        ) : step === -1 ? (
          <div className="space-y-6 text-center">
            <div className="surface overflow-hidden">
              <ConceptArt concept="airflow" className="w-full" />
            </div>
            <div className="space-y-2">
              <h1 className="text-3xl font-extrabold">{t("onboarding.welcome")}</h1>
              <p className="text-lg font-semibold text-primary">{t("app.tagline")}</p>
              <p className="text-muted-foreground">{t("onboarding.welcomeText")}</p>
            </div>
            <div className="space-y-3">
              <Button className="h-13 w-full rounded-full text-base font-bold" disabled={demo.isPending} onClick={() => demo.mutate()}>
                <Play aria-hidden="true" />
                {t("onboarding.demo")}
              </Button>
              <p className="text-xs text-muted-foreground">{t("onboarding.demoNote")}</p>
              <Button variant="outline" className="h-12 w-full rounded-full font-bold" onClick={() => setStep(0)}>
                <Sparkles aria-hidden="true" />
                {t("onboarding.start")}
              </Button>
            </div>
          </div>
        ) : (
          <form
            noValidate
            className="space-y-6"
            onSubmit={(event) => {
              event.preventDefault();
              next();
            }}
          >
            <div className="space-y-2">
              <p className="text-sm font-bold text-muted-foreground">
                {t("onboarding.step", { n: step + 1, total: STEPS.length })}
              </p>
              <div className="h-2 overflow-hidden rounded-full bg-muted" aria-hidden="true">
                <motion.div className="h-full rounded-full bg-teal" animate={{ width: `${((step + 1) / STEPS.length) * 100}%` }} />
              </div>
            </div>

            <AnimatePresence mode="wait">
              <motion.div
                key={step}
                initial={{ opacity: 0, x: 24 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -24 }}
                transition={{ duration: 0.18 }}
                className="surface space-y-5 p-6"
              >
                {STEPS[step] === "language" && (
                  <>
                    <h1 className="text-2xl font-extrabold">{t("onboarding.language")}</h1>
                    <div className="grid gap-3">
                      {LANGUAGE_OPTIONS.map((option) => (
                        <button
                          key={option.code}
                          type="button"
                          lang={option.code}
                          aria-pressed={language === option.code}
                          onClick={() => setLanguage(option.code)}
                          className={cn(
                            "min-h-14 rounded-2xl border-2 text-xl font-bold",
                            language === option.code && "border-primary bg-secondary text-primary",
                          )}
                        >
                          {option.label}
                        </button>
                      ))}
                    </div>
                  </>
                )}

                {STEPS[step] === "about" && (
                  <>
                    <h1 className="text-2xl font-extrabold">{t("onboarding.about")}</h1>
                    <label className="block space-y-2">
                      <span className="font-semibold">{t("onboarding.nickname")}</span>
                      <Input className="h-12 rounded-2xl" maxLength={30} autoComplete="off" aria-invalid={Boolean(errors.nickname)} {...form.register("nickname")} />
                      <span className="block text-xs text-muted-foreground">{t("onboarding.nicknameHint")}</span>
                    </label>
                    {errorText(errors.nickname?.message)}
                    <p className="font-semibold">{t("onboarding.grade")}</p>
                    <GradePicker control={form.control} />
                  </>
                )}

                {STEPS[step] === "interests" && (
                  <>
                    <h1 className="text-2xl font-extrabold">{t("onboarding.interests")}</h1>
                    <p className="text-sm text-muted-foreground">{t("onboarding.interestsHint")}</p>
                    <InterestPicker control={form.control} />
                    {errorText(errors.interests?.message)}
                  </>
                )}

                {STEPS[step] === "goals" && (
                  <>
                    <h1 className="text-2xl font-extrabold">{t("onboarding.goals")}</h1>
                    <GoalPicker control={form.control} />
                  </>
                )}
              </motion.div>
            </AnimatePresence>

            <div className="flex gap-2">
              <Button type="button" variant="ghost" className="h-12 rounded-full px-5" onClick={() => setStep(step - 1)}>
                <ArrowLeft aria-hidden="true" />
                {t("common.back")}
              </Button>
              <Button type="submit" className="h-12 flex-1 rounded-full font-bold" disabled={create.isPending}>
                {t(step === STEPS.length - 1 ? "onboarding.finish" : "common.continue")}
              </Button>
            </div>
          </form>
        )}

        {failure && (
          <p role="alert" className="mt-4 text-center text-sm font-semibold text-destructive">
            {failure.message === "network" ? t("common.offline") : t("common.error")}
          </p>
        )}
      </main>
      <p className="text-center text-xs text-muted-foreground">{t("app.demoBadge")}</p>
    </div>
  );
}
