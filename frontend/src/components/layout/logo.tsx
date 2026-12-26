export function Logo({ className }: { className?: string }) {
  return (
    <span className={`inline-flex items-center gap-2 ${className ?? ""}`}>
      <svg viewBox="0 0 32 32" className="size-8" aria-hidden="true">
        <rect width="32" height="32" rx="9" fill="#4F46E5" />
        <path d="M12 7h8M13.5 7v7.5L8.6 23a1.8 1.8 0 0 0 1.6 2.7h11.6a1.8 1.8 0 0 0 1.6-2.7l-4.9-8.5V7" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        <circle cx="14" cy="21" r="1.8" fill="#14B8A6" />
        <circle cx="19" cy="22" r="1.3" fill="#F97316" />
      </svg>
      <span className="font-heading text-lg font-extrabold tracking-tight">PRAYOGA</span>
    </span>
  );
}
