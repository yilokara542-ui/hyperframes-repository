// Reicht Anfragen an das Backend weiter. So bleibt das Zugriffstoken auf dem Server und die Oberfläche braucht nur eine Adresse.
export const dynamic = "force-dynamic";
const BACKEND = process.env.BACKEND_URL ?? "http://localhost:8000";
const PASS_IN = ["content-type", "accept", "range", "if-none-match", "if-range"];
const DROP_OUT = ["content-encoding", "transfer-encoding", "connection"];

async function proxy(req: Request, { params }: { params: Promise<{ path: string[] }> }) {
  // Schreibzugriffe nur von der eigenen Seite annehmen (Schutz vor fremden Webseiten im selben Browser)
  const origin = req.headers.get("origin");
  if (req.method !== "GET" && origin && new URL(origin).host !== req.headers.get("host"))
    return Response.json({ message: "Anfrage von einer fremden Seite abgelehnt.", hint: "" }, { status: 403 });
  const { path } = await params;
  const target = `${BACKEND}/api/${path.map(encodeURIComponent).join("/")}${new URL(req.url).search}`;
  const headers = new Headers();
  for (const h of PASS_IN) { const v = req.headers.get(h); if (v) headers.set(h, v); }
  if (process.env.APP_API_TOKEN) headers.set("authorization", `Bearer ${process.env.APP_API_TOKEN}`);
  const hasBody = !["GET", "HEAD"].includes(req.method);
  try {
    const r = await fetch(target, { method: req.method, headers, body: hasBody ? req.body : undefined, cache: "no-store", ...(hasBody ? { duplex: "half" } : {}) } as RequestInit);
    const out = new Headers(r.headers);
    DROP_OUT.forEach((h) => out.delete(h));
    return new Response(r.status === 204 || r.status === 304 ? null : r.body, { status: r.status, headers: out });
  } catch {
    return Response.json({ message: "Der Server ist nicht erreichbar.", hint: "Starte das Backend. Siehe README, Abschnitt Fehlerhilfe." }, { status: 503 });
  }
}
export { proxy as GET, proxy as POST, proxy as PUT, proxy as PATCH, proxy as DELETE };
