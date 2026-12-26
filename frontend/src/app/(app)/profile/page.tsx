"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { LogOut, Moon, Sun, Trash2 } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { GoalPicker, GradePicker, InterestPicker } from "@/features/profile/pickers";
import { profileSchema, type ProfileForm } from "@/features/profile/schema";
import { useI18n } from "@/hooks/use-i18n";
import { useLogout, useProfile } from "@/hooks/use-session";
import { cn } from "@/lib/utils";
import type { MessageKey } from "@/locales/en";
import { api } from "@/services/api";
import { setTheme, useTheme } from "@/stores/preferences";
import type { Profile, ProfileInput } from "@/types/api";

export default function ProfilePage() {
  const profile = useProfile();
  if (profile.isError) return <ErrorState error={profile.error} onRetry={() => profile.refetch()} />;
  if (!profile.data) return <LoadingCards />;
  return <ProfileEditor key={profile.data.id} profile={profile.data} />;
}

function ProfileEditor({ profile }: { profile: Profile }) {
  const { t, language } = useI18n();
  const client = useQueryClient();
  const logout = useLogout();
  const theme = useTheme();
  const [confirming, setConfirming] = useState(false);

  const form = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: profile,
  });
  const save = useMutation({
    mutationFn: (values: ProfileForm) => api.updateProfile({ ...values, language } as ProfileInput),
    onSuccess: () => client.invalidateQueries(),
  });
  const remove = useMutation({ mutationFn: api.deleteProfile, onSuccess: logout });
  const { errors, isDirty } = form.formState;

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-extrabold">{t("profile.title")}</h1>
        {profile.is_demo && <span className="rounded-full bg-secondary px-3 py-1 text-xs font-bold">{t("profile.demo")}</span>}
      </div>

      <form
        noValidate
        className="surface space-y-5 p-5"
        onSubmit={form.handleSubmit((values) => save.mutate(values, { onSuccess: () => form.reset(values) }))}
      >
        <label className="block space-y-1">
          <span className="font-semibold">{t("onboarding.nickname")}</span>
          <Input className="h-11 rounded-2xl" maxLength={30} {...form.register("nickname")} />
        </label>
        {errors.nickname && (
          <p role="alert" className="text-sm font-semibold text-destructive">
            {t(errors.nickname.message as MessageKey)}
          </p>
        )}
        <div className="space-y-2">
          <p className="font-semibold">{t("onboarding.grade")}</p>
          <GradePicker control={form.control} />
        </div>
        <div className="space-y-2">
          <p className="font-semibold">{t("onboarding.interests")}</p>
          <InterestPicker control={form.control} />
          {errors.interests && (
            <p role="alert" className="text-sm font-semibold text-destructive">
              {t("validation.interests")}
            </p>
          )}
        </div>
        <div className="space-y-2">
          <p className="font-semibold">{t("onboarding.goals")}</p>
          <GoalPicker control={form.control} />
        </div>
        <Button type="submit" className="h-12 w-full rounded-full font-bold" disabled={save.isPending}>
          {t("profile.save")}
        </Button>
        <p role="status" className="text-center text-sm font-semibold text-success-ink empty:hidden">
          {save.isSuccess && !isDirty ? t("profile.saved") : ""}
        </p>
        {save.isError && <ErrorState error={save.error} />}
      </form>

      <section className="surface space-y-3 p-5">
        <h2 className="font-bold">{t("profile.theme")}</h2>
        <div className="grid grid-cols-2 gap-2">
          {(["light", "dark"] as const).map((value) => (
            <button
              key={value}
              type="button"
              aria-pressed={theme === value}
              onClick={() => setTheme(value)}
              className={cn("flex min-h-11 items-center justify-center gap-2 rounded-2xl border-2 font-semibold", theme === value && "border-primary bg-secondary")}
            >
              {value === "light" ? <Sun className="size-4" aria-hidden="true" /> : <Moon className="size-4" aria-hidden="true" />}
              {t(value === "light" ? "profile.light" : "profile.dark")}
            </button>
          ))}
        </div>
      </section>

      <section className="surface space-y-3 p-5">
        <Button variant="outline" className="h-11 w-full rounded-full" onClick={logout}>
          <LogOut aria-hidden="true" />
          {t("profile.signOut")}
        </Button>
        {confirming ? (
          <div role="alertdialog" aria-label={t("profile.delete")} className="space-y-3 rounded-2xl bg-destructive/10 p-4">
            <p className="text-sm font-semibold">{t("profile.deleteConfirm")}</p>
            <div className="flex gap-2">
              <Button variant="outline" className="h-11 flex-1 rounded-full" onClick={() => setConfirming(false)}>
                {t("profile.cancel")}
              </Button>
              <Button variant="destructive" className="h-11 flex-1 rounded-full" disabled={remove.isPending} onClick={() => remove.mutate()}>
                {t("profile.confirmDelete")}
              </Button>
            </div>
          </div>
        ) : (
          <Button variant="ghost" className="h-11 w-full rounded-full text-destructive" onClick={() => setConfirming(true)}>
            <Trash2 aria-hidden="true" />
            {t("profile.delete")}
          </Button>
        )}
        {remove.isError && <ErrorState error={remove.error} />}
      </section>
    </div>
  );
}
