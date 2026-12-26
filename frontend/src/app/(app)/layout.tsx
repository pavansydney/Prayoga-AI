"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { LoadingCards } from "@/components/layout/states";
import { useProfile } from "@/hooks/use-session";
import { setLanguage, useToken } from "@/stores/preferences";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const token = useToken();
  const router = useRouter();
  const profile = useProfile();
  const savedLanguage = profile.data?.language;

  useEffect(() => {
    if (token === null) router.replace("/onboarding");
  }, [token, router]);

  // The server profile is the source of truth for language on this device.
  useEffect(() => {
    if (savedLanguage) setLanguage(savedLanguage);
  }, [savedLanguage]);

  if (!token) {
    return (
      <div className="mx-auto max-w-2xl p-4">
        <LoadingCards />
      </div>
    );
  }
  return <AppShell>{children}</AppShell>;
}
