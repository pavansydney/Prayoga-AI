"use client";

import { useQuery } from "@tanstack/react-query";
import { useRouter, useSearchParams } from "next/navigation";
import { use, Suspense } from "react";
import { ErrorState, LoadingCards } from "@/components/layout/states";
import { ChallengePlayer } from "@/features/challenge/challenge-player";
import { api } from "@/services/api";

export default function ChallengePage({ params }: PageProps<"/challenge/[id]">) {
  const { id } = use(params);
  return (
    <Suspense fallback={<LoadingCards count={1} />}>
      <ChallengeView id={id} />
    </Suspense>
  );
}

function ChallengeView({ id }: { id: string }) {
  const router = useRouter();
  const fromScan = useSearchParams().get("from") === "scan";
  const challenge = useQuery({ queryKey: ["challenge", id], queryFn: () => api.challenge(id) });

  if (challenge.isError) return <ErrorState error={challenge.error} onRetry={() => challenge.refetch()} />;
  if (!challenge.data) return <LoadingCards count={1} />;

  return (
    <ChallengePlayer
      key={`${challenge.data.id}-${challenge.data.title}`}
      challenge={challenge.data}
      source={fromScan ? "scan" : "challenge"}
      headingLevel="h1"
      onNext={(nextId) => router.push(`/challenge/${nextId}`)}
    />
  );
}
