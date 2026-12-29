"use client";
import { BarChart3, BookOpen, Clapperboard, Film, LayoutDashboard, Menu, Mic, PenLine, Settings, Shapes, Users, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { api, ApiError, refresh, useApi, type Job } from "@/lib/api";
import { usd } from "@/lib/labels";
import { Button, cn, Dialog } from "./ui";

const NAV = [["/", "Dashboard", LayoutDashboard], ["/neu", "Neue Story", PenLine], ["/bibliothek", "Story-Bibliothek", BookOpen], ["/charaktere", "Charaktere", Users], ["/szenen", "Szenen-Editor", Clapperboard], ["/video", "Video-Editor", Film], ["/stimme", "Voice-over", Mic], ["/vorlagen", "Templates", Shapes], ["/analytics", "Analytics", BarChart3], ["/einstellungen", "Einstellungen", Settings]] as const;

type Toast = { id: number; text: string; hint?: string; bad?: boolean };
type Ctx = { say: (text: string, hint?: string, bad?: boolean) => void; run: <T>(f: (accept?: number) => Promise<T>) => Promise<T | undefined>; ask: (title: string, text: string, yes: string) => Promise<boolean> };
const C = createContext<Ctx>(null!);
export const useUi = () => useContext(C);

export function Shell({ children }: { children: ReactNode }) {
  const path = usePathname();
  const [open, setOpen] = useState(false);
  const [toasts, setToasts] = useState<Toast[]>([]);
  const [q, setQ] = useState<{ title: string; text: string; yes: string; done: (v: boolean) => void } | null>(null);
  const n = useRef(0);
  const say = useCallback((text: string, hint?: string, bad?: boolean) => { const id = ++n.current; setToasts((t) => [...t.slice(-2), { id, text, hint, bad }]); setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), bad ? 12000 : 4500); }, []);
  const ask = useCallback((title: string, text: string, yes: string) => new Promise<boolean>((done) => setQ({ title, text, yes, done })), []);
  // Führt eine Aktion aus. Kostet sie etwas, fragt die Oberfläche nach und schickt die Bestätigung mit.
  const run = useCallback(async <T,>(f: (accept?: number) => Promise<T>) => {
    try { return await f(); } catch (e) {
      const err = e as ApiError;
      if (err.cost != null) {
        if (!(await ask("Kosten bestätigen", `Dieser Schritt kostet voraussichtlich ${usd(err.cost)}.`, "Einverstanden"))) return;
        try { return await f(Math.max(0.01, err.cost * 1.5)); } catch (x) { say((x as ApiError).message, (x as ApiError).hint, true); return; }
      }
      say(err.message, err.hint, true);
    }
  }, [ask, say]);
  const answer = (v: boolean) => { q?.done(v); setQ(null); };
  useEffect(() => setOpen(false), [path]);
  const { data: jobs } = useApi<Job[]>("/jobs?active=true", 3000);
  const active = (href: string) => (href === "/" ? path === "/" : path.startsWith(href) || (path.startsWith("/geschichte/") && ((href === "/szenen" && path.endsWith("/szenen")) || (href === "/video" && path.endsWith("/video")) || (href === "/stimme" && path.endsWith("/stimme")))));
  return <C.Provider value={{ say, run, ask }}>
    <a href="#inhalt" className="sr-only focus:not-sr-only focus:fixed focus:z-50 focus:bg-paper focus:p-3">Zum Inhalt</a>
    <div className="min-h-dvh lg:grid lg:grid-cols-[232px_minmax(0,1fr)]">
      <aside className="bg-pine text-white lg:sticky lg:top-0 lg:h-dvh lg:overflow-y-auto">
        <div className="flex items-center justify-between px-5 py-4 lg:py-6"><Link href="/" className="text-lg leading-tight font-semibold">Viral Story Engine</Link><button type="button" className="rounded p-2 hover:bg-pine-2 lg:hidden" aria-expanded={open} aria-label="Menü" onClick={() => setOpen(!open)}>{open ? <X /> : <Menu />}</button></div>
        <nav className={cn("px-3 pb-4 lg:block", !open && "hidden")}>{NAV.map(([href, label, Icon]) => <Link key={href} href={href} aria-current={active(href) ? "page" : undefined} className={cn("mb-0.5 flex h-10 items-center gap-3 rounded-md px-3", active(href) ? "bg-white font-medium text-pine" : "text-white/85 hover:bg-pine-2")}><Icon className="size-[18px]" />{label}</Link>)}</nav>
        {!!jobs?.length && <div className={cn("mx-3 mb-4 rounded-md bg-pine-2 px-3 py-2 text-sm lg:block", !open && "hidden")}>{jobs.length === 1 ? "1 Auftrag läuft" : `${jobs.length} Aufträge laufen`}<div className="truncate text-white/75">{jobs[jobs.length - 1].message}</div></div>}
      </aside>
      <main id="inhalt" className="mx-auto w-full max-w-[1240px] min-w-0 px-4 py-6 sm:px-8 lg:py-9">{children}</main>
    </div>
    <div className="fixed right-4 bottom-4 z-60 grid w-[min(24rem,calc(100vw-2rem))] gap-2" role="status">{toasts.map((t) => <div key={t.id} className={cn("flex items-start gap-3 rounded-md px-4 py-3 text-white shadow-lg", t.bad ? "bg-bad" : "bg-ink")}><div className="min-w-0 flex-1"><p className="font-medium">{t.text}</p>{t.hint && <p className="text-sm text-white/85">{t.hint}</p>}</div><button type="button" aria-label="Schließen" onClick={() => setToasts((x) => x.filter((y) => y.id !== t.id))}><X className="size-4" /></button></div>)}</div>
    <Dialog open={!!q} onClose={() => answer(false)} title={q?.title ?? ""} text={q?.text}><div className="flex justify-end gap-2"><Button onClick={() => answer(false)}>Abbrechen</Button><Button variant="primary" onClick={() => answer(true)}>{q?.yes}</Button></div></Dialog>
  </C.Provider>;
}

/** Verfolgt einen Auftrag bis zum Ende und lädt danach die betroffenen Daten neu. */
export function useJob(onDone?: (j: Job) => void) {
  const { say } = useUi();
  const [id, setId] = useState<string | null>(null);
  const seen = useRef<string | null>(null);
  const { data } = useApi<Job>(id ? `/jobs/${id}` : null, id ? 1000 : 0);
  const job = data?.id === id ? data : undefined;
  useEffect(() => {
    if (!job || job.status === "wartet" || job.status === "läuft" || seen.current === job.id) return;
    seen.current = job.id;
    setId(null);
    refresh("/stories"); refresh("/jobs"); refresh("/characters"); refresh("/dashboard");
    if (job.status === "fehler") say(job.error, job.hint, true);
    if (job.status === "fertig") onDone?.(job);
  }, [job, say, onDone]);
  return { job: id ? job ?? ({ progress: 0, message: "Wird gestartet", status: "wartet" } as Job) : undefined, follow: (j?: Job) => j && setId(j.id), id };
}
export const cancelJob = (id: string) => api(`/jobs/${id}/cancel`, { method: "POST" });
