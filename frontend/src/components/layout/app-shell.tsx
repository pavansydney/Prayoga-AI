"use client";

import { ChartColumnIncreasing, Compass, Flag, House, Mic, ScanLine, UserRound } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { LanguageSwitcher } from "@/components/layout/language-switcher";
import { Logo } from "@/components/layout/logo";
import { TodayPanel } from "@/components/layout/today-panel";
import { useI18n } from "@/hooks/use-i18n";
import { useProfile } from "@/hooks/use-session";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/home", key: "nav.home", icon: House },
  { href: "/discover", key: "nav.discover", icon: Compass },
  { href: "/scan", key: "nav.scan", icon: ScanLine },
  { href: "/missions", key: "nav.missions", icon: Flag },
  { href: "/growth", key: "nav.growth", icon: ChartColumnIncreasing },
] as const;

export function AppShell({ children }: { children: React.ReactNode }) {
  const { t } = useI18n();
  const pathname = usePathname();
  const profile = useProfile();
  const isActive = (href: string) => pathname === href || pathname.startsWith(`${href}/`);

  const avatar = (
    <Link
      href="/profile"
      aria-label={t("nav.profile")}
      className="grid size-10 shrink-0 place-items-center rounded-full bg-secondary font-heading font-bold text-primary"
    >
      {profile.data?.nickname.slice(0, 1).toUpperCase() ?? <UserRound className="size-5" aria-hidden="true" />}
    </Link>
  );

  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[15rem_minmax(0,1fr)]">
      <aside className="sticky top-0 hidden h-dvh flex-col border-r bg-sidebar p-4 lg:flex">
        <Link href="/home" className="px-2 py-2">
          <Logo />
        </Link>
        <nav aria-label={t("nav.main")} className="mt-6 flex flex-col gap-1">
          <Link
            href="/ask"
            aria-current={isActive("/ask") ? "page" : undefined}
            className={cn(
              "mb-2 flex items-center gap-3 rounded-2xl bg-orange px-3 py-3 font-bold text-navy transition-colors hover:bg-orange/90",
              isActive("/ask") && "ring-4 ring-orange/30",
            )}
          >
            <Mic className="size-5" aria-hidden="true" />
            {t("nav.ask")}
          </Link>
          {NAV.map(({ href, key, icon: Icon }) => (
            <Link
              key={href}
              href={href}
              aria-current={isActive(href) ? "page" : undefined}
              className={cn(
                "flex items-center gap-3 rounded-2xl px-3 py-3 font-semibold text-muted-foreground transition-colors hover:bg-muted",
                isActive(href) && "bg-secondary text-primary",
                href === "/scan" && "my-1 bg-primary text-primary-foreground hover:bg-primary/90",
                href === "/scan" && isActive(href) && "bg-primary text-primary-foreground ring-4 ring-primary/25",
              )}
            >
              <Icon className="size-5" aria-hidden="true" />
              {t(key)}
            </Link>
          ))}
        </nav>
        <div className="mt-auto space-y-3">
          <div className="flex items-center gap-3">
            {avatar}
            <span className="truncate text-sm font-semibold">{profile.data?.nickname}</span>
          </div>
        </div>
      </aside>

      <div className="min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between gap-2 border-b bg-background/90 px-4 py-2 backdrop-blur lg:border-b-0 lg:px-8 lg:py-4">
          <Link href="/home" className="lg:hidden" aria-label="PRAYOGA">
            <Logo className="[&>span]:hidden sm:[&>span]:inline" />
          </Link>
          <div className="ml-auto flex items-center gap-2">
            <Link
              href="/ask"
              aria-label={t("nav.ask")}
              aria-current={isActive("/ask") ? "page" : undefined}
              className="grid size-10 place-items-center rounded-full bg-orange text-navy lg:hidden"
            >
              <Mic className="size-5" aria-hidden="true" />
            </Link>
            <LanguageSwitcher />
            <span className="lg:hidden">{avatar}</span>
          </div>
        </header>

        <div className="mx-auto flex max-w-5xl gap-8 px-4 pt-4 pb-32 lg:px-8 lg:pt-0 lg:pb-12">
          <main className="mx-auto w-full max-w-2xl min-w-0 flex-1">{children}</main>
          <div className="hidden w-64 shrink-0 xl:block">
            <div className="sticky top-24">
              <TodayPanel />
            </div>
          </div>
        </div>
      </div>

      <nav
        aria-label={t("nav.main")}
        className="fixed inset-x-0 bottom-0 z-40 border-t bg-card pb-[env(safe-area-inset-bottom)] lg:hidden"
      >
        <ul className="mx-auto grid max-w-lg grid-cols-5">
          {NAV.map(({ href, key, icon: Icon }) => (
            <li key={href} className="flex justify-center">
              <Link
                href={href}
                aria-current={isActive(href) ? "page" : undefined}
                className={cn(
                  "flex w-full flex-col items-center gap-1 py-2 text-[0.7rem] font-semibold text-muted-foreground",
                  isActive(href) && "text-primary",
                )}
              >
                {href === "/scan" ? (
                  <span className="-mt-7 grid size-14 place-items-center rounded-full bg-primary text-primary-foreground shadow-lg ring-4 ring-background">
                    <Icon className="size-7" aria-hidden="true" />
                  </span>
                ) : (
                  <Icon className="size-6" aria-hidden="true" />
                )}
                {t(key)}
              </Link>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
}
