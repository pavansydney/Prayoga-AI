"use client";

import { useCallback, useEffect, useRef, useState } from "react";

const RATE = 16_000;
const BARS = 24;

export type RecorderError = "denied" | "unsupported" | "failed";

function encodeWav(samples: Float32Array): Blob {
  const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
  const text = (offset: number, value: string) => [...value].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
  text(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  text(8, "WAVE");
  text(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true); // PCM
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, RATE, true);
  view.setUint32(28, RATE * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  text(36, "data");
  view.setUint32(40, samples.length * 2, true);
  samples.forEach((s, i) => view.setInt16(44 + i * 2, Math.max(-1, Math.min(1, s)) * 0x7fff, true));
  return new Blob([view], { type: "audio/wav" });
}

/** Browsers record WebM or MP4; the server accepts 16 kHz mono WAV so it can check the real duration. */
async function toWav(recording: Blob): Promise<Blob> {
  const context = new AudioContext();
  try {
    const decoded = await context.decodeAudioData(await recording.arrayBuffer());
    const offline = new OfflineAudioContext(1, Math.max(1, Math.ceil(decoded.duration * RATE)), RATE);
    const source = offline.createBufferSource();
    source.buffer = decoded;
    source.connect(offline.destination);
    source.start();
    return encodeWav((await offline.startRendering()).getChannelData(0));
  } finally {
    void context.close();
  }
}

/** Microphone capture with a live level meter. Stops itself after `maxSeconds`. */
export function useRecorder(maxSeconds: number, onAudio: (wav: Blob) => void) {
  const [recording, setRecording] = useState(false);
  const [levels, setLevels] = useState<number[]>([]);
  const [error, setError] = useState<RecorderError>();
  const active = useRef<{ recorder: MediaRecorder; discard: boolean } | null>(null);
  const starting = useRef(false);
  const handler = useRef(onAudio);
  useEffect(() => {
    handler.current = onAudio;
  });

  const stop = useCallback(() => {
    if (active.current?.recorder.state === "recording") active.current.recorder.stop();
  }, []);

  useEffect(
    () => () => {
      if (active.current) active.current.discard = true;
      stop();
    },
    [stop],
  );

  const start = useCallback(async () => {
    if (starting.current || active.current) return;
    setError(undefined);
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
      setError("unsupported");
      return;
    }
    starting.current = true;
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch (e) {
      setError(e instanceof DOMException && e.name === "NotAllowedError" ? "denied" : "failed");
      return;
    } finally {
      starting.current = false;
    }

    const context = new AudioContext();
    const analyser = context.createAnalyser();
    analyser.fftSize = 512;
    context.createMediaStreamSource(stream).connect(analyser);
    const samples = new Uint8Array(analyser.fftSize);
    const meter = setInterval(() => {
      analyser.getByteTimeDomainData(samples);
      const rms = Math.sqrt(samples.reduce((sum, v) => sum + ((v - 128) / 128) ** 2, 0) / samples.length);
      setLevels((previous) => [...previous, Math.min(1, rms * 4)].slice(-BARS));
    }, 80);

    const recorder = new MediaRecorder(stream);
    const session = { recorder, discard: false };
    const chunks: Blob[] = [];
    const limit = setTimeout(stop, maxSeconds * 1000);
    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = async () => {
      clearInterval(meter);
      clearTimeout(limit);
      stream.getTracks().forEach((track) => track.stop());
      void context.close();
      active.current = null;
      if (session.discard) return;
      setRecording(false);
      try {
        handler.current(await toWav(new Blob(chunks, { type: recorder.mimeType })));
      } catch {
        setError("failed");
      }
    };
    active.current = session;
    setLevels([]);
    recorder.start();
    setRecording(true);
  }, [maxSeconds, stop]);

  return { recording, levels, error, start, stop };
}
