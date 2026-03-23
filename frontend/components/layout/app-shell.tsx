"use client";

import type { ReactNode } from "react";
import Link from "next/link";
import { BarChart3, DatabaseZap, GitCompareArrows, LayoutDashboard } from "lucide-react";

import { LanguageSwitcher } from "@/components/language-switcher";
import { useLanguage } from "@/lib/i18n";
import { cn } from "@/lib/utils";

export function AppShell({
  children,
  currentPath
}: {
  children: ReactNode;
  currentPath?: string;
}) {
  const { m } = useLanguage();
  const navItems = [
    { href: "/dashboard", label: m.nav.dashboard, icon: LayoutDashboard },
    { href: "/import", label: m.nav.import, icon: DatabaseZap },
    { href: "/compare", label: m.nav.compare, icon: GitCompareArrows }
  ];

  return (
    <div className="min-h-screen bg-mist bg-hero text-ink">
      <div className="mx-auto grid min-h-screen max-w-7xl gap-6 px-4 py-6 lg:grid-cols-[260px_minmax(0,1fr)] lg:px-6">
        <aside className="rounded-[2rem] border border-white/70 bg-white/90 p-5 shadow-soft backdrop-blur">
          <div className="flex items-center gap-3 border-b border-line pb-5">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-ink text-white">
              <BarChart3 className="h-6 w-6" />
            </div>
            <div>
              <p className="text-xs uppercase tracking-[0.2em] text-slate-500">{m.shell.projectLabel}</p>
              <h1 className="font-semibold">{m.shell.projectTitle}</h1>
            </div>
          </div>

          <nav className="mt-6 space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = currentPath === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition",
                    active ? "bg-ink text-white" : "text-slate-600 hover:bg-slate-100"
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="mt-8 rounded-3xl bg-slate-900 p-5 text-sm text-slate-200">
            <p className="font-semibold text-white">{m.shell.workflowTitle}</p>
            <p className="mt-2 leading-6 text-slate-300">{m.shell.workflowDescription}</p>
          </div>

          <LanguageSwitcher />
        </aside>

        <main className="space-y-6">{children}</main>
      </div>
    </div>
  );
}
