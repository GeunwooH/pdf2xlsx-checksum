// usage: bun measure-photos.ts <data-portfolio dir> <photos dir> <out dir> <tag> [files...]
// Serves the demo + photos, ticks OCR, feeds each PDF through useFile(), saves xlsx + timings.
const [root, photos, out, tag, ...files] = process.argv.slice(2);
const server = Bun.serve({ port: 0, async fetch(req) {
  let p = decodeURIComponent(new URL(req.url).pathname);
  if (p.endsWith("/")) p += "index.html";
  const f = p.startsWith("/photos/") ? Bun.file(photos + p.slice(7)) : Bun.file(root + p);
  return (await f.exists()) ? new Response(f) : new Response("nf", { status: 404 });
} });
await using view = new Bun.WebView({ width: 1200, height: 900, ...(process.env.BACKEND ? { backend: process.env.BACKEND } : {}) });
const wait = async (expr: string, ms = 300000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { const v = await view.evaluate(expr); if (v) return v; await Bun.sleep(250); } throw new Error("timeout " + expr); };
await view.navigate(`http://localhost:${server.port}/demo/`);
await wait("window.demoBootSeconds");
const rows = [];
for (const f of files) {
  await view.evaluate("(window.demoLast = null, window.demoOcr = null, 0)");
  const t0 = performance.now();
  await view.evaluate(`(async () => { document.getElementById('ocr').checked = true; const b = await (await fetch('/photos/${f}')).arrayBuffer(); useFile('${f}', b, true); })(), 0`);
  await wait("window.demoLast");
  const wall = (performance.now() - t0) / 1000;
  const r = JSON.parse(await view.evaluate(`JSON.stringify({ bytes: Array.from(window.demoLast.bytes || []), err: window.demoLast.error, ocr: window.demoOcr && { s: window.demoOcr.seconds, perPageMs: window.demoOcr.perPageMs }, status: document.getElementById('status').textContent })`) as string);
  if (r.bytes.length) await Bun.write(`${out}/${tag}-${f.replace(/\.pdf$/, "")}.xlsx`, new Uint8Array(r.bytes));
  const row = { f, wall: +wall.toFixed(2), ocr: r.ocr, err: r.err, status: r.status.slice(0, 120) };
  rows.push(row); console.log(JSON.stringify(row));
}
await Bun.write(`${out}/runs-${tag}.json`, JSON.stringify(rows, null, 1));
server.stop(true);
