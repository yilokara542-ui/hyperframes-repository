"use client";
import { PenLine } from "lucide-react";
import Link from "next/link";
import { JobBar, StoryCard } from "@/components/story-bits";
import { buttonClass, Card, CardTitle, Empty, Head, Spinner } from "@/components/ui";
import { useApi } from "@/lib/api";
import { num, sec, STATUS, usd } from "@/lib/labels";

export default function Dashboard() {
  const { data: d, error } = useApi("/dashboard", 4000);
  if (error) return <Empty title={error.message}>{error.hint}</Empty>;
  if (!d) return <Spinner />;
  const total = Object.values(d.status as Record<string, number>).reduce((a, b) => a + b, 0);
  const cost: [string, string][] = [["text", "Texte"], ["bild", "Bilder"], ["video", "Animation"], ["stimme", "Stimme"]];
  return <>
    <Head title="Dashboard" text={d.stories ? undefined : "Hier siehst du deine Produktion auf einen Blick."}><Link href="/neu" className={buttonClass({ variant: "primary" })}><PenLine />Neue Story erstellen</Link></Head>
    <dl className="mb-6 grid grid-cols-2 gap-px overflow-hidden rounded-lg border bg-line lg:grid-cols-4">{[["Fertige Videos", num(d.videos)], ["Geschriebene Geschichten", num(d.scripts_done)], ["Durchschnittliche Länge", sec(d.avg_length)], ["Produktionskosten", usd(d.cost_total)]].map(([k, v]) => <div key={k} className="bg-paper p-4 sm:p-5"><dt className="text-soft">{k}</dt><dd className="mt-1 text-3xl font-semibold tabular-nums">{v}</dd></div>)}</dl>
    {!!d.jobs.length && <section className="mb-6 grid gap-3"><h2 className="text-lg font-semibold">Läuft gerade</h2>{d.jobs.map((j: any) => <JobBar key={j.id} job={j} />)}</section>}
    <div className="grid items-start gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
      <section className="min-w-0"><div className="mb-3 flex items-center justify-between"><h2 className="text-lg font-semibold">Zuletzt bearbeitet</h2><Link href="/bibliothek" className="underline">Alle ansehen</Link></div>
        {d.recent.length ? <div className="grid gap-3 sm:grid-cols-2">{d.recent.map((s: any) => <StoryCard key={s.id} s={s} />)}</div> : <Empty title="Noch keine Geschichte"><p className="mb-4">Gib eine Idee ein oder lass dir fünf vorschlagen.</p><Link href="/neu" className={buttonClass({ variant: "primary" })}>Erste Story erstellen</Link></Empty>}</section>
      <div className="grid min-w-0 gap-6">
        <Card><CardTitle>Produktionsstatus</CardTitle>{total ? <ul className="grid gap-2">{Object.entries(d.status as Record<string, number>).map(([k, n]) => <li key={k} className="grid grid-cols-[8.5rem_minmax(0,1fr)_2rem] items-center gap-2"><span>{STATUS[k] ?? k}</span><span className="h-2 rounded-full bg-desk"><span className="block h-full rounded-full bg-pine" style={{ width: `${(n / total) * 100}%` }} /></span><span className="text-right tabular-nums">{n}</span></li>)}</ul> : <p className="text-soft">Noch leer.</p>}</Card>
        <Card><CardTitle>Erfolgreichste Formate</CardTitle>{d.formats.length ? <ul className="grid gap-2">{d.formats.map((f: any) => <li key={f.genre} className="flex justify-between gap-3"><span>{f.genre} <span className="text-soft">({f.count} Videos)</span></span><span className="tabular-nums">{num(f.views)} Aufrufe</span></li>)}</ul> : <p className="text-soft">Trage unter <Link href="/analytics" className="underline">Analytics</Link> die Zahlen deiner Videos ein, dann erscheint hier der Vergleich.</p>}</Card>
        <Card><CardTitle>Kosten nach Bereich</CardTitle><ul className="grid gap-1.5">{cost.map(([k, l]) => <li key={k} className="flex justify-between"><span>{l}</span><span className="tabular-nums">{usd(d.costs[k] ?? 0)}</span></li>)}</ul></Card>
      </div>
    </div>
  </>;
}
