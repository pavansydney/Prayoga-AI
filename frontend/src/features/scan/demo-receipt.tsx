"use client";

import { useI18n } from "@/hooks/use-i18n";

const ITEMS = [
  { name: "Shampoo A · 200 ml", price: 180 },
  { name: "Shampoo B · 350 ml", price: 280 },
  { name: "Milk · 500 ml", price: 33 },
  { name: "Notebooks × 6", price: 150 },
];

/** A fictional receipt. Its prices and quantities are the ones the supermarket challenge uses. */
export function DemoReceipt() {
  const { t } = useI18n();
  const total = ITEMS.reduce((sum, item) => sum + item.price, 0);
  return (
    <figure className="mx-auto max-w-xs rounded-t-lg border bg-white p-4 font-mono text-sm text-slate-900 shadow-md">
      <p className="border-b border-dashed pb-2 text-center font-bold">SUPER BAZAAR</p>
      <ul className="space-y-1 py-2">
        {ITEMS.map((item) => (
          <li key={item.name} className="flex justify-between gap-3">
            <span>{item.name}</span>
            <span>₹{item.price}</span>
          </li>
        ))}
      </ul>
      <p className="flex justify-between border-t border-dashed pt-2 font-bold">
        <span>{t("scan.receiptTotal")}</span>
        <span>₹{total}</span>
      </p>
      <figcaption className="pt-3 text-center text-xs text-slate-500">{t("scan.demoReceipt")}</figcaption>
    </figure>
  );
}
