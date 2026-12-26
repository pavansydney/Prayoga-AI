"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useI18n } from "@/hooks/use-i18n";
import type { Growth } from "@/types/api";

const tooltipStyle = { background: "var(--popover)", border: "1px solid var(--border)", borderRadius: 12 };

export function ComparisonRadar({ concepts }: { concepts: Growth["concepts"] }) {
  const { t } = useI18n();
  const data = concepts.map((c) => ({
    name: c.concept.name,
    academic: c.academic_accuracy ?? 0,
    practical: c.practical_accuracy ?? 0,
  }));
  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={data} outerRadius="52%" margin={{ left: 16, right: 16 }}>
        <PolarGrid stroke="var(--border)" />
        <PolarAngleAxis dataKey="name" tick={{ fontSize: 11, fill: "var(--muted-foreground)" }} />
        <PolarRadiusAxis domain={[0, 100]} tick={false} axisLine={false} />
        <Radar name={t("growth.academic")} dataKey="academic" stroke="var(--chart-1)" fill="var(--chart-1)" fillOpacity={0.25} />
        <Radar name={t("growth.practical")} dataKey="practical" stroke="var(--chart-3)" fill="var(--chart-3)" fillOpacity={0.3} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Tooltip contentStyle={tooltipStyle} />
      </RadarChart>
    </ResponsiveContainer>
  );
}

export function WeeklyChart({ weekly }: { weekly: Growth["weekly"] }) {
  const { t, language } = useI18n();
  const data = weekly.map((d) => ({
    ...d,
    label: new Date(`${d.day}T12:00:00`).toLocaleDateString(language, { weekday: "short" }),
  }));
  return (
    <ResponsiveContainer width="100%" height={220}>
      <BarChart data={data} margin={{ left: -24 }}>
        <CartesianGrid vertical={false} stroke="var(--border)" />
        <XAxis dataKey="label" tick={{ fontSize: 11, fill: "var(--muted-foreground)" }} tickLine={false} />
        <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: "var(--muted-foreground)" }} axisLine={false} tickLine={false} />
        <Tooltip contentStyle={tooltipStyle} cursor={{ fill: "var(--muted)" }} />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Bar name={t("growth.weeklyAttempts")} dataKey="attempts" fill="var(--chart-1)" radius={[6, 6, 0, 0]} />
        <Bar name={t("growth.weeklyCorrect")} dataKey="correct" fill="var(--chart-4)" radius={[6, 6, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
