"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { LoadingCards } from "@/components/layout/states";
import { useToken } from "@/stores/preferences";

export default function RootPage() {
  const token = useToken();
  const router = useRouter();

  useEffect(() => {
    if (token !== undefined) router.replace(token ? "/home" : "/onboarding");
  }, [token, router]);

  return (
    <div className="mx-auto max-w-2xl p-4">
      <LoadingCards />
    </div>
  );
}
