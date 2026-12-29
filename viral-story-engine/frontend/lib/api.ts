import useSWR, { mutate } from "swr";

export class ApiError extends Error {
  constructor(message: string, public hint: string, public status: number, public cost?: number) { super(message); }
}

export async function api<T = any>(path: string, opt: { method?: string; json?: unknown; form?: FormData } = {}): Promise<T> {
  const r = await fetch(`/api${path}`, {
    method: opt.method ?? (opt.json !== undefined || opt.form ? "POST" : "GET"),
    headers: opt.json !== undefined ? { "content-type": "application/json" } : undefined,
    body: opt.json !== undefined ? JSON.stringify(opt.json) : opt.form,
  }).catch(() => { throw new ApiError("Keine Verbindung zur Anwendung.", "Läuft sie noch?", 0); });
  if (r.status === 204) return undefined as T;
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new ApiError(d.message ?? "Es ist ein Fehler aufgetreten.", d.hint ?? "", r.status, d.cost);
  return d;
}

export const useApi = <T = any>(path: string | null, every = 0) => useSWR<T, ApiError>(path, (p: string) => api<T>(p), { refreshInterval: every, keepPreviousData: true, revalidateOnFocus: false });
export const refresh = (prefix: string) => mutate((k) => typeof k === "string" && k.startsWith(prefix));

export type Job = { id: string; kind: string; story_id: string | null; scene_id?: string; character_id?: string; status: string; progress: number; message: string; error: string; hint: string; result: any };
export type Beat = { section: string; text: string };
export type Animation = { move: string; intensity: string; effects: string[]; instruction: string };
export type Scene = {
  id: string; number: number; start: number; end: number; section: string; voice_over: string; action: string; image_description: string; camera: string; character_ids: string[]; emotion: string; lighting: string; background: string;
  sounds: string[]; music_mood: string; transition: string; image_prompt: string; voice_seconds: number | null; locked: boolean; animation: Animation; speech: { speed: string; tone: string }; image: string | null; clip: string | null; voice: string | null;
};
export type StoryRow = {
  id: string; title: string; description: string; genre: string; language: string; length_s: number; duration_s: number | null; status: string; score: number | null; part: number; series_id: string | null; structure: string; relation: string; variant_label: string; parent_id: string | null;
  thumbnail: string | null; video: string | null; approved: boolean; created_at: string; updated_at: string;
};
export type Options = {
  voice: string; speed: number; music: boolean; music_volume: number; sounds: boolean; subtitles: boolean; thumbnail_text: string; music_asset_id: string | null;
  subtitle_style: { size: number; max_words: number; position: number; highlight: boolean; uppercase: boolean }; llm_provider: string | null; image_provider: string | null; video_provider: string | null; tts_provider: string | null;
};
export type Story = StoryRow & {
  idea: string; tension: string; perspective: string; script: { beats?: Beat[]; twist_logic?: string; open_question?: string; pattern?: string; twist?: string };
  score_detail: { scores?: Record<string, number>; total?: number; issues?: string[]; problems?: string[]; strengths?: string[]; history?: number[]; judge?: string; stale?: boolean; passed?: boolean };
  originality: { ok?: boolean; warnings?: string[]; nearest?: { id: string; title: string; similarity: number }[]; compared?: number }; options: Options; preview: string | null; scenes: Scene[]; test_media: string[];
};
export type Character = { id: string; reference: string | null } & Record<string, string>;
