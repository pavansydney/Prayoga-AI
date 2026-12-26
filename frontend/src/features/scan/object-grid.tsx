"use client";

import { Bike, Calculator, GlassWater, Milk, Pizza, Receipt, Refrigerator, Trophy, Fan, Zap, type LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import type { DemoObject } from "@/types/api";

const ICONS: Record<string, LucideIcon> = {
  "ceiling-fan": Fan,
  receipt: Receipt,
  scoreboard: Trophy,
  "water-bottle": GlassWater,
  calculator: Calculator,
  bicycle: Bike,
  refrigerator: Refrigerator,
  pizza: Pizza,
  "milk-packet": Milk,
  "electricity-bill": Zap,
};

export function ObjectGrid({ objects, selected, onSelect }: { objects: DemoObject[]; selected?: string; onSelect: (id: string) => void }) {
  return (
    <ul className="grid grid-cols-3 gap-3 sm:grid-cols-5">
      {objects.map((object) => {
        const Icon = ICONS[object.id] ?? Receipt;
        return (
          <li key={object.id}>
            <button
              type="button"
              aria-pressed={selected === object.id}
              onClick={() => onSelect(object.id)}
              className={cn(
                "surface flex h-full w-full flex-col items-center gap-2 rounded-2xl border-2 p-3 text-center text-xs font-semibold",
                selected === object.id && "border-primary bg-secondary",
              )}
            >
              <Icon className="size-7 text-primary" aria-hidden="true" />
              {object.name}
            </button>
          </li>
        );
      })}
    </ul>
  );
}
