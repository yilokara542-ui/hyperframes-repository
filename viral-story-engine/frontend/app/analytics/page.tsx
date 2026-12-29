"use client";
import { Plus, RefreshCw, Upload } from "lucide-react";
import { useState } from "react";
import { useUi } from "@/components/app";
import { Badge, Button, buttonClass, Card, CardTitle, Dialog, Empty, Field, Head, Input, Notice, Select, Spinner } from "@/components/ui";
import { api, refresh, useApi, type StoryRow } from "@/lib/api";
import { GENRE, num } from "@/lib/labels";

const NUMS: [string, string][] = [["views", "Aufrufe"], ["likes", "Likes"], ["comments", "Kommentare"], ["shares", "Geteilt"], ["saves", "Gespeichert"], ["new_followers", "Neue Follower"], ["length_s", "Videolänge (Sekunden)"], ["avg_watch_s", "Wiedergabezeit im Schnitt (Sekunden)"], ["completion_rate", "Bis zum Ende gesehen (%)"], ["retention_3s", "Noch da nach 3 Sekunden (%)"]];
const OPTIONAL = ["length_s", "avg_watch_s", "completion_rate", "retention_3s"];

function Groups({ title, rows }: { title: string; rows: any[] }) {
  const max = Math.max(1, ...rows.map((r) => r.views));
  return <Card><CardTitle>{title}</CardTitle>{rows.length ? <ul className="grid gap-3">{rows.map((r) => <li key={r.name} className={r.enough ? "" : "opacity-60"}><div className="flex justify-between gap-2"><span className="font-medium">{r.name}</span><span className="tabular-nums">{num(r.views)}</span></div><div className="my-1 h-2 rounded-full bg-desk"><div className="h-full rounded-full bg-pine" style={{ width: `${(r.views / max) * 100}%` }} /></div><p className="text-sm text-soft">{r.count} {r.count === 1 ? "Video" : "Videos"}, {num(r.share_rate, 2)} % geteilt{r.completion != null && `, ${num(r.completion)} % bis zum Ende`}{!r.enough && ". Zu wenig für eine Aussage"}</p></li>)}</ul> : <p className="text-soft">Noch keine Daten.</p>}</Card>;
}
const Top = ({ title, rows, show }: { title: string; rows: any[]; show: (r: any) => string }) => <Card><CardTitle>{title}</CardTitle>{rows.length ? <ol className="grid gap-1.5">{rows.map((r) => <li key={r.id} className="flex justify-between gap-3"><span className="truncate">{r.title}</span><span className="shrink-0 tabular-nums">{show(r)}</span></li>)}</ol> : <p className="text-soft">Noch keine Daten.</p>}</Card>;

export default function Analytics() {
  const { run, say, ask } = useUi(), { data, error } = useApi("/stats"), { data: stories } = useApi<StoryRow[]>("/stories");
  const [e, setE] = useState<Record<string, any> | null>(null);
  const done = (r: any) => { refresh("/stats"); refresh("/dashboard"); say(`${r.new} neu, ${r.updated} aktualisiert${r.skipped ? `, ${r.skipped} übersprungen` : ""}`); };
  const save = () => run(async () => {
    const json: any = { title: e!.title, genre: e!.genre ?? "", hook: e!.hook ?? "", story_id: e!.story_id || null, published_at: e!.published_at || null };
    for (const [k] of NUMS) { const v = String(e![k] ?? "").replace(",", "."); json[k] = v === "" ? (OPTIONAL.includes(k) ? null : 0) : OPTIONAL.includes(k) ? parseFloat(v) : Math.round(parseFloat(v)); }
    await api(e!.id ? `/stats/${e!.id}` : "/stats", { method: e!.id ? "PUT" : "POST", json }); setE(null); refresh("/stats"); refresh("/stories");
  });
  if (error) return <Empty title={error.message}>{error.hint}</Empty>;
  if (!data) return <Spinner />;
  const r = data.report;
  return <>
    <Head title="Analytics" text="Trage die Zahlen deiner veröffentlichten Videos ein und sieh, was zusammenhängt."><label className={buttonClass()}><Upload />CSV importieren<input type="file" accept=".csv,text/csv" className="sr-only" onChange={(x) => { const f = x.target.files?.[0]; x.target.value = ""; if (f) run(async () => { const form = new FormData(); form.append("file", f); done(await api("/stats/import/csv", { form })); }); }} /></label><Button onClick={() => run(async () => done(await api("/stats/import/tiktok", { method: "POST" })))}><RefreshCw />Von TikTok holen</Button><Button variant="primary" onClick={() => setE({ title: "" })}><Plus />Video eintragen</Button></Head>
    {!r.count ? <Empty title="Noch keine Zahlen">Trage ein Video von Hand ein oder importiere eine CSV-Datei mit den Spalten Titel und Aufrufe. Weitere Spalten wie Likes, Geteilt, Dauer oder Abschlussrate werden erkannt.</Empty> : <div className="grid gap-6">
      <Notice tone="neutral" className="border bg-paper">{r.caution}</Notice>
      {!!r.tips.length && <section><h2 className="mb-3 text-lg font-semibold">Empfehlungen für die nächsten Geschichten</h2><ul className="grid gap-3 md:grid-cols-2">{r.tips.map((t: any) => <li key={t.area}><Card className="h-full"><Badge tone="dark">{t.area}</Badge><p className="mt-2 text-lg leading-snug font-medium">{t.text}</p><p className="mt-1 text-soft">{t.test}</p></Card></li>)}</ul></section>}
      <section><h2 className="mb-3 text-lg font-semibold">Mittlere Aufrufe im Vergleich</h2><div className="grid gap-4 lg:grid-cols-3"><Groups title="Genre" rows={r.dimensions.genre} /><Groups title="Videolänge" rows={r.dimensions.length} /><Groups title="Art des Hooks" rows={r.dimensions.hook} /></div></section>
      <div className="grid gap-4 lg:grid-cols-3"><Top title="Am häufigsten geteilt" rows={r.top_shared} show={(x) => `${num(x.share_rate, 2)} %`} /><Top title="Bis zum Ende gesehen" rows={r.top_completed} show={(x) => `${num(x.completion)} %`} /><Card><CardTitle>Zusammenhang mit Aufrufen</CardTitle>{r.links.length ? <ul className="grid gap-2">{r.links.map((l: any) => <li key={l.name}><b>{l.name}:</b> {l.text} <span className="text-soft">({l.n} Videos, Wert {num(l.r, 2)})</span></li>)}</ul> : <p className="text-soft">Ab fünf Videos mit vollständigen Zahlen.</p>}</Card></div>
      <Card><CardTitle>Alle Videos</CardTitle><div className="overflow-x-auto"><table className="w-full min-w-[720px]"><thead><tr className="border-b text-left text-sm text-soft">{["Titel", "Aufrufe", "Likes", "Geteilt", "Gespeichert", "Bis zum Ende", ""].map((h, i) => <th key={i} className="py-1.5 pr-3 font-medium">{h}</th>)}</tr></thead><tbody>{data.videos.map((v: any) => <tr key={v.id} className="border-b"><td className="max-w-80 truncate py-2 pr-3">{v.title}</td><td className="pr-3 tabular-nums">{num(v.views)}</td><td className="pr-3 tabular-nums">{num(v.likes)}</td><td className="pr-3 tabular-nums">{num(v.shares)}</td><td className="pr-3 tabular-nums">{num(v.saves)}</td><td className="pr-3 tabular-nums">{v.completion_rate != null ? `${num(v.completion_rate)} %` : "–"}</td><td className="text-right"><Button size="sm" onClick={() => setE(v)}>Bearbeiten</Button></td></tr>)}</tbody></table></div></Card>
    </div>}
    <Dialog wide open={!!e} onClose={() => setE(null)} title={e?.id ? "Zahlen bearbeiten" : "Video eintragen"} text="Die Zahlen findest du in TikTok Studio beim jeweiligen Video.">{e && <form onSubmit={(x) => { x.preventDefault(); save(); }}><div className="grid gap-4 sm:grid-cols-2"><Field label="Gehört zu dieser Geschichte" className="sm:col-span-2"><Select options={[["", "Keine, extern produziert"], ...(stories ?? []).map((s) => [s.id, s.title] as [string, string])]} value={e.story_id ?? ""} onChange={(x) => { const s = stories?.find((y) => y.id === x.target.value); setE({ ...e, story_id: x.target.value, title: e.title || s?.title || "", genre: s?.genre ?? e.genre }); }} /></Field><Field label="Titel"><Input required value={e.title} onChange={(x) => setE({ ...e, title: x.target.value })} /></Field><Field label="Genre"><Select options={[["", "Ohne"], ...Object.entries(GENRE)]} value={e.genre ?? ""} onChange={(x) => setE({ ...e, genre: x.target.value })} /></Field>{!e.story_id && <Field label="Erster Satz des Videos" className="sm:col-span-2"><Input value={e.hook ?? ""} onChange={(x) => setE({ ...e, hook: x.target.value })} /></Field>}{NUMS.map(([k, l]) => <Field key={k} label={l}><Input inputMode="decimal" pattern="[0-9]*[.,]?[0-9]*" value={e[k] ?? ""} onChange={(x) => setE({ ...e, [k]: x.target.value })} /></Field>)}</div>
      <div className="mt-5 flex justify-between">{e.id ? <Button variant="danger" onClick={async () => { const v = e; if (await ask("Eintrag löschen?", `„${v.title}“ wird aus der Statistik entfernt.`, "Löschen")) run(async () => { await api(`/stats/${v.id}`, { method: "DELETE" }); setE(null); refresh("/stats"); }); }}>Löschen</Button> : <span />}<Button type="submit" variant="primary">Speichern</Button></div></form>}</Dialog>
  </>;
}
