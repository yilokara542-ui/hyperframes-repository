"use client";
import Link from "next/link";
import { useUi } from "@/components/app";
import { Button, buttonClass, Card, Head, Spinner } from "@/components/ui";
import { api, refresh, useApi } from "@/lib/api";
import { GENRE, STRUCTURE, TENSION } from "@/lib/labels";

export default function Templates() {
  const { data } = useApi("/templates"), { run } = useUi();
  return <><Head title="Templates" text="Fertige Einstellungen für wiederkehrende Formate. Eigene Vorlagen speicherst du unter „Neue Story“." />
    {!data ? <Spinner /> : <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{data.map((t: any) => <li key={t.id}><Card className="flex h-full flex-col"><h2 className="text-lg font-semibold">{t.name}</h2><p className="mt-1">{t.description}</p><p className="mt-3 text-sm text-soft">{GENRE[t.params.genre]}, {t.params.length_s} Sekunden, {STRUCTURE[t.params.structure]}, Spannung {TENSION[t.params.tension].toLowerCase()}</p><div className="mt-auto flex gap-2 pt-4"><Link href={`/neu?vorlage=${t.id}`} className={buttonClass({ variant: "dark" })}>Verwenden</Link>{!t.builtin && <Button variant="danger" onClick={() => run(async () => { await api(`/templates/${t.id}`, { method: "DELETE" }); refresh("/templates"); })}>Löschen</Button>}</div></Card></li>)}</ul>}</>;
}
