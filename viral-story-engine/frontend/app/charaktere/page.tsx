"use client";
import { ImagePlus, Plus, RefreshCw } from "lucide-react";
import { useState } from "react";
import { useJob, useUi } from "@/components/app";
import { JobBar, Thumb } from "@/components/story-bits";
import { Button, buttonClass, Dialog, Empty, Field, Head, Input, Spinner, Textarea } from "@/components/ui";
import { api, refresh, useApi, type Character } from "@/lib/api";

const FIELDS: [string, string, boolean?][] = [["name", "Name"], ["age", "Alter"], ["gender", "Geschlecht"], ["build", "Körperbau"], ["face", "Gesicht", true], ["hair_color", "Haarfarbe"], ["hairstyle", "Frisur"], ["clothing", "Kleidung", true], ["features", "Besondere Merkmale", true], ["personality", "Persönlichkeit", true], ["voice", "Stimme"], ["backstory", "Geschichte der Figur", true]];
const BLANK = Object.fromEntries(FIELDS.map(([k]) => [k, ""]));

export default function Characters() {
  const { run, say, ask } = useUi(), { data, error } = useApi<Character[]>("/characters");
  const [e, setE] = useState<Record<string, string> | null>(null), { job, follow } = useJob();
  const save = () => run(async () => { const json = Object.fromEntries(FIELDS.map(([k]) => [k, e![k] ?? ""])); await api(e!.id ? `/characters/${e!.id}` : "/characters", { method: e!.id ? "PUT" : "POST", json }); setE(null); refresh("/characters"); refresh("/stories"); say("Figur gespeichert"); });
  const reference = (id: string) => run(async (a) => follow(await api(`/characters/${id}/reference${a != null ? `?accept_cost=${a}` : ""}`, { method: "POST" })));
  return <>
    <Head title="Charaktere" text="Aussehen und Kleidung fließen automatisch in jedes Bild ein. Mit einem Referenzbild bleibt die Figur auch über mehrere Folgen gleich."><Button variant="primary" onClick={() => setE({ ...BLANK })}><Plus />Neue Figur</Button></Head>
    {job && <JobBar job={job} className="mb-5" />}
    {error ? <Empty title={error.message}>{error.hint}</Empty> : !data ? <Spinner /> : !data.length ? <Empty title="Noch keine Figuren">Beim Schreiben einer Geschichte werden sie automatisch angelegt.</Empty> :
      <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{data.map((c) => <li key={c.id} className="grid min-w-0 grid-cols-[104px_minmax(0,1fr)] gap-4 rounded-lg border bg-paper p-4"><Thumb src={c.reference} /><div className="flex min-w-0 flex-col"><h2 className="text-lg font-semibold">{c.name}</h2><p className="text-sm text-soft">{[c.age, c.gender].filter(Boolean).join(", ")}</p><p className="mt-1 line-clamp-3">{c.clothing || c.features}</p>
        <div className="mt-auto flex flex-wrap gap-1.5 pt-3"><Button size="sm" onClick={() => setE({ ...c } as any)}>Bearbeiten</Button><Button size="sm" disabled={!!job} onClick={() => reference(c.id)}><RefreshCw />Referenz</Button><label className={buttonClass({ size: "sm" })} title="Eigenes Referenzbild hochladen"><ImagePlus /><span className="sr-only">Eigenes Referenzbild hochladen</span><input type="file" accept="image/*" className="sr-only" onChange={(x) => { const f = x.target.files?.[0]; if (f) run(async () => { const form = new FormData(); form.append("file", f); await api(`/characters/${c.id}/upload`, { form }); refresh("/characters"); }); }} /></label></div></div></li>)}</ul>}
    <Dialog wide open={!!e} onClose={() => setE(null)} title={e?.id ? "Figur bearbeiten" : "Neue Figur"} text="Aussehen am besten auf Englisch beschreiben, das verstehen Bildmodelle genauer.">{e && <form onSubmit={(x) => { x.preventDefault(); save(); }}><div className="grid gap-4 sm:grid-cols-2">{FIELDS.map(([k, l, big]) => <Field key={k} label={l} className={big ? "sm:col-span-2" : ""}>{big ? <Textarea className="min-h-14" value={e[k] ?? ""} onChange={(x) => setE({ ...e, [k]: x.target.value })} /> : <Input required={k === "name"} maxLength={k === "hairstyle" || k === "build" ? 120 : k === "age" || k === "gender" ? 40 : 80} value={e[k] ?? ""} onChange={(x) => setE({ ...e, [k]: x.target.value })} />}</Field>)}</div>
      <div className="mt-5 flex justify-between gap-2">{e.id ? <Button variant="danger" onClick={async () => { const c = e; if (await ask("Figur löschen?", `„${c.name}“ wird endgültig gelöscht.`, "Löschen")) run(async () => { await api(`/characters/${c.id}`, { method: "DELETE" }); setE(null); refresh("/characters"); }); }}>Löschen</Button> : <span />}<Button type="submit" variant="primary">Speichern</Button></div></form>}</Dialog>
  </>;
}
