"use client";

import { Check } from "lucide-react";
import { useController, type Control, type FieldPath } from "react-hook-form";
import type { ProfileForm } from "@/features/profile/schema";
import { GOALS, GRADES, INTERESTS } from "@/features/profile/schema";
import { useI18n } from "@/hooks/use-i18n";
import { cn } from "@/lib/utils";

const chip =
  "inline-flex min-h-11 items-center gap-2 rounded-full border-2 px-4 py-2 text-sm font-semibold transition-colors aria-pressed:border-primary aria-pressed:bg-secondary aria-pressed:text-primary";

function ChipGroup<T extends string | number>(props: {
  label: string;
  items: readonly T[];
  selected: T[];
  onToggle: (item: T) => void;
  render: (item: T) => string;
}) {
  return (
    <div role="group" aria-label={props.label} className="flex flex-wrap gap-2">
      {props.items.map((item) => {
        const active = props.selected.includes(item);
        return (
          <button key={item} type="button" className={cn(chip)} aria-pressed={active} onClick={() => props.onToggle(item)}>
            {active && <Check className="size-4" aria-hidden="true" />}
            {props.render(item)}
          </button>
        );
      })}
    </div>
  );
}

function useToggleList(control: Control<ProfileForm>, name: FieldPath<ProfileForm>) {
  const { field } = useController({ control, name });
  const selected = field.value as string[];
  const toggle = (item: string) =>
    field.onChange(selected.includes(item) ? selected.filter((v) => v !== item) : [...selected, item]);
  return { selected, toggle };
}

export function GradePicker({ control }: { control: Control<ProfileForm> }) {
  const { t } = useI18n();
  const { field } = useController({ control, name: "grade" });
  return (
    <ChipGroup
      label={t("onboarding.grade")}
      items={GRADES}
      selected={[field.value as (typeof GRADES)[number]]}
      onToggle={field.onChange}
      render={(n) => t("onboarding.class", { n })}
    />
  );
}

export function InterestPicker({ control }: { control: Control<ProfileForm> }) {
  const { t } = useI18n();
  const { selected, toggle } = useToggleList(control, "interests");
  return (
    <ChipGroup
      label={t("onboarding.interests")}
      items={INTERESTS}
      selected={selected as (typeof INTERESTS)[number][]}
      onToggle={toggle}
      render={(id) => t(`interest.${id}`)}
    />
  );
}

export function GoalPicker({ control }: { control: Control<ProfileForm> }) {
  const { t } = useI18n();
  const { selected, toggle } = useToggleList(control, "goals");
  return (
    <ChipGroup
      label={t("onboarding.goals")}
      items={GOALS}
      selected={selected as (typeof GOALS)[number][]}
      onToggle={toggle}
      render={(id) => t(`goal.${id}`)}
    />
  );
}
