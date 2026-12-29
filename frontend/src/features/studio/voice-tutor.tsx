"use client";

import { useQuery } from "@tanstack/react-query";
import { Mic, MicOff, PhoneCall, PhoneOff } from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { Companion } from "@/features/studio/visuals";
import { useI18n } from "@/hooks/use-i18n";
import { api, ApiError } from "@/services/api";
import { BrowserAudioInterface, ConversationAgent, type VoiceState } from "../../../vendor/sarvam/browser.mjs";

const duration = 90;
type Status = VoiceState | "ended" | "limited";
type Turn = { role: "bot" | "user"; content: string };

export function VoiceTutor({ lesson }: { lesson?: Record<string, string> }) {
  const { t, language } = useI18n();
  const status = useQuery({ queryKey: ["ai-status"], queryFn: api.aiStatus });
  const active = useRef<ConversationAgent | null>(null);
  const clock = useRef<number | undefined>(undefined);
  const [state, setState] = useState<Status>("idle");
  const [remaining, setRemaining] = useState(duration);
  const [muted, setMuted] = useState(false);
  const [turns, setTurns] = useState<Turn[]>([]);
  const connected = state === "connected" || state === "listening" || state === "speaking";
  const running = connected || state === "connecting";

  const finish = useCallback((next: Status = "ended") => {
    const agent = active.current;
    if (!agent) return;
    active.current = null;
    window.clearInterval(clock.current);
    setState(next);
    setMuted(false);
    void agent.stop().catch(() => setState("error"));
  }, []);

  useEffect(() => {
    const leave = () => finish();
    window.addEventListener("pagehide", leave);
    return () => {
      window.removeEventListener("pagehide", leave);
      leave();
    };
  }, [finish]);

  async function start() {
    if (active.current) return;
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) return setState("error");
    setTurns([]);
    setState("connecting");
    setRemaining(duration);
    const agent: ConversationAgent = new ConversationAgent({
      apiKey: "",
      config: {
        ...(lesson ? {
          agent_variables: lesson,
          initial_language_name: {"en-IN":"English", "te-IN":"Telugu", "hi-IN":"Hindi"}[language],
          initial_bot_message: t("path.greeting", { skill: lesson.skill, question: lesson.question }),
        } : {}),
        sign: api.voiceSession, interaction_type: "call",
        user_identifier_type: "custom", user_identifier: crypto.randomUUID(),
        input_sample_rate: 16000, output_sample_rate: 16000,
      },
      audioInterface: new BrowserAudioInterface(16000),
      stateCallback: (next) => {
        if (active.current !== agent) return;
        if (next === "error" || next === "idle") finish(next === "error" ? "error" : "ended");
        else setState(next);
      },
      transcriptCallback: async (turn) => {
        if (active.current === agent && typeof turn.content === "string" && turn.content.trim()) {
          setTurns((old) => [...old.slice(-39), {role: turn.role, content: turn.content.slice(0, 1600)}]);
        }
      },
      endCallback: async () => { if (active.current === agent) finish(); },
    });
    active.current = agent;
    const until = Date.now() + duration * 1000;
    clock.current = window.setInterval(() => {
      const seconds = Math.ceil((until - Date.now()) / 1000);
      if (seconds <= 0) finish();
      else setRemaining(seconds);
    }, 500);
    try {
      await agent.start();
      if (active.current !== agent) return;
      void agent.waitForDisconnect().then(() => { if (active.current === agent) finish(); });
      if (!(await agent.waitForConnect(15)) && active.current === agent) finish("error");
    } catch (error) {
      if (active.current === agent) finish(error instanceof ApiError && error.status === 429 ? "limited" : "error");
    }
  }

  return (
    <div className="mx-auto max-w-xl space-y-5">
      <section className="surface space-y-5 p-5 text-center sm:p-8">
        <div className="text-xs font-bold tracking-wider text-teal-ink">SARVAM VOICE AGENTS</div>
        <h1 className="text-3xl font-extrabold">{t("talk.title")}</h1>
        <div className="rounded-3xl bg-navy p-6 text-white">
          <Companion mood={state === "listening" && !muted ? "listening" : state === "speaking" ? "happy" : "idle"}
            className="mx-auto size-28" />
          <p role="status" className="mt-3 text-lg font-bold">
            {status.isPending ? t("talk.connecting") : !status.data?.voice_agent ? t("talk.off") :
              muted && state !== "speaking" ? t("talk.muted") : t(`talk.${state}`)}
          </p>
          {running && <p className="tabular-nums text-orange">{Math.floor(remaining / 60)}:{String(remaining % 60).padStart(2,"0")}</p>}
        </div>
        <p className="text-sm leading-relaxed text-muted-foreground">{t("talk.notice")}</p>
        {running ? (
          <div className="flex flex-wrap justify-center gap-3">
            <Button variant="outline" disabled={!connected} aria-pressed={muted} onClick={() => {
              if (muted) active.current?.unmute();
              else active.current?.mute();
              setMuted(!muted);
            }}>{muted ? <Mic /> : <MicOff />}{t(muted ? "talk.unmute" : "talk.mute")}</Button>
            <Button variant="destructive" onClick={() => finish()}><PhoneOff />{t("talk.end")}</Button>
          </div>
        ) : status.data?.voice_agent && (
          <Button className="h-12 rounded-full px-6 font-bold" onClick={start}><PhoneCall />{t("talk.start")}</Button>
        )}
        {!lesson && <Link href="/ask" className="block text-sm font-bold text-primary underline">{t("nav.ask")}</Link>}
      </section>
      {turns.length > 0 && (
        <section className="surface space-y-3 p-4">
          <div className="flex items-center justify-between gap-2">
            <h2 className="font-bold">{t("talk.transcript")}</h2>
            <Button variant="ghost" onClick={() => setTurns([])}>{t("talk.clear")}</Button>
          </div>
          <ol role="log" className="space-y-2">
            {turns.map((turn,i) => <li key={i} className={turn.role === "user" ? "ml-6 rounded-xl bg-secondary p-3" : "mr-6 rounded-xl bg-teal/10 p-3"}>
              <b className="text-xs text-teal-ink">{turn.role === "user" ? t("talk.you") : "PRAYOGA"}</b>
              <p className="break-words">{turn.content}</p>
            </li>)}
          </ol>
        </section>
      )}
    </div>
  );
}
