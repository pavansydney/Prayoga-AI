"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { api } from "@/services/api";
import { setLanguage, setToken, useLanguage, useToken } from "@/stores/preferences";
import type { Language, ProfileInput, Session } from "@/types/api";

export function useProfile() {
  const token = useToken();
  return useQuery({
    queryKey: ["profile", token],
    queryFn: api.profile,
    enabled: Boolean(token),
  });
}

/** Store a new session and drop anything cached from a previous student. */
export function useStartSession() {
  const client = useQueryClient();
  return (session: Session) => {
    client.clear();
    setLanguage(session.profile.language);
    setToken(session.token);
  };
}

export function useLogout() {
  const client = useQueryClient();
  const router = useRouter();
  return () => {
    setToken(null);
    client.clear();
    router.replace("/onboarding");
  };
}

/** Switching language updates the UI immediately and the profile so content follows. */
export function useChangeLanguage() {
  const client = useQueryClient();
  const current = useLanguage();
  const token = useToken();
  const mutation = useMutation({
    mutationFn: async (language: Language) => {
      const profile = await api.profile();
      const input: ProfileInput = {
        nickname: profile.nickname,
        grade: profile.grade,
        interests: profile.interests,
        goals: profile.goals,
        language,
      };
      return api.updateProfile(input);
    },
    onSuccess: () => client.invalidateQueries(),
    onError: (_error, _language, previous) => previous && setLanguage(previous as Language),
    onMutate: (language) => {
      const previous = current;
      setLanguage(language);
      return previous;
    },
  });
  return (language: Language) => {
    if (language === current) return;
    if (token) mutation.mutate(language);
    else setLanguage(language);
  };
}
