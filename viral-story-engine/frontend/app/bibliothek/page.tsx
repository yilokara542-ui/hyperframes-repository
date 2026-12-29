"use client";
import { useState } from "react";
import { StoryCard } from "@/components/story-bits";
import { Empty, Head, Input, Select, Spinner } from "@/components/ui";
import { useApi, type StoryRow } from "@/lib/api";
import { GENRE, STATUS } from "@/lib/labels";

export default function Library() {
  const [f, setF] = useState({ q: "", genre: "", status: "" });
  const { data, error } = useApi<StoryRow[]>(`/stories?${new URLSearchParams(f)}`);
  return <>
    <Head title="Story-Bibliothek" />
    <div className="mb-5 grid gap-3 sm:grid-cols-[minmax(0,1fr)_12rem_12rem]"><Input type="search" aria-label="Suchen" placeholder="Titel oder Beschreibung suchen" value={f.q} onChange={(e) => setF({ ...f, q: e.target.value })} /><Select aria-label="Genre" options={[["", "Alle Genres"], ...Object.entries(GENRE)]} value={f.genre} onChange={(e) => setF({ ...f, genre: e.target.value })} /><Select aria-label="Status" options={[["", "Jeder Status"], ...Object.entries(STATUS)]} value={f.status} onChange={(e) => setF({ ...f, status: e.target.value })} /></div>
    {error ? <Empty title={error.message}>{error.hint}</Empty> : !data ? <Spinner /> : data.length ? <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">{data.map((s) => <StoryCard key={s.id} s={s} />)}</div> : <Empty title="Nichts gefunden">Ändere die Suche oder erstelle eine neue Story.</Empty>}
  </>;
}
