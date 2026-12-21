// Serve the spike page and OCR the synthetic scan in Bun.WebView (system WebKit on macOS).
// usage: bun spike/browser-ocr/measure.ts   (run make_scan.py first; downloads ~35 MB of assets once into .cache)
import { $ } from "bun";
const here = import.meta.dir, cache = `${here}/.cache`;
if (!(await Bun.file(`${cache}/lang/eng.traineddata.gz`).exists())) {
  await $`mkdir -p ${cache}/lang ${cache}/tj ${cache}/core`;
  await $`cd ${cache} && npm pack -q tesseract.js@7.0.0 tesseract.js-core@7.0.0 && tar xzf tesseract.js-7.0.0.tgz -C tj --strip-components 2 package/dist && tar xzf tesseract.js-core-7.0.0.tgz -C core --strip-components 1`;
  for (const l of ["kor", "eng"]) await $`curl -sSfL -o ${cache}/lang/${l}.traineddata.gz https://tessdata.projectnaptha.com/4.0.0/${l}.traineddata.gz`;
}
const server = Bun.serve({ port: 0, routes: { "/*": { dir: here } } });
await using view = new Bun.WebView({ width: 1200, height: 900 });
const truth: string[][] = await Bun.file(`${here}/truth.json`).json();
const results = [];
for (let i = 0; i < 3; i++) {
  await view.navigate(`http://localhost:${server.port}/index.html?run=${i}`);
  const r = JSON.parse(await view.evaluate("window.run('scan-fin-deskewed.png').then(r => JSON.stringify(r))") as string);
  const toks = r.words.map((w: { text: string }) => w.text);
  const nums = truth.slice(1).flatMap((row) => row.slice(1));
  results.push({ loadMs: r.loadMs, ocrMs: r.ocrMs, words: r.words.length, numericCellsExact: `${nums.filter((c) => toks.includes(c)).length}/${nums.length}` });
  if (i === 0) await Bun.write(`${here}/words.json`, JSON.stringify(r.words));
}
console.log(JSON.stringify(results, null, 1));
server.stop();
