import fs from "fs"; import path from "path"; import { createRequire } from "module"; import { spawn } from "child_process";
const require = createRequire("/opt/node22/lib/node_modules/"); const { chromium } = require("playwright");
export const PDIR = process.env.PDIR || "/home/user/season/scenes"; const LIB = "/home/user/season/lib";
const find = (n) => { for (const d of [PDIR, LIB]) if (fs.existsSync(path.join(d, n))) return path.join(d, n); throw new Error("no " + n); };
const uri = (p) => { const k = { ".png": "image/png", ".webp": "image/webp", ".ttf": "font/ttf" }[path.extname(p)]; return `data:${k};base64,` + fs.readFileSync(p).toString("base64"); };
export function html(tpl, params, dur) {
  let b = fs.readFileSync(find(tpl + ".html"), "utf8"); const man = JSON.parse(fs.readFileSync(find(fs.existsSync(path.join(PDIR, tpl + ".images.json")) ? tpl + ".images.json" : "kino.images.json"), "utf8"));
  const names = new Set(man.always || []); const walk = (o) => { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) { const m = man[k]; if (m && !Array.isArray(m) && typeof v === "string" && m[v]) m[v].forEach((n) => typeof n === "string" && names.add(n)); else if (Array.isArray(m) && v && k !== "always") m.forEach((n) => names.add(n)); walk(v); } }; walk(params);
  const imgs = [...names].filter((n) => fs.existsSync(path.join(PDIR, "bg", n + ".webp"))).map((n) => `<img data-n="${n}" src="${uri(path.join(PDIR, "bg", n + ".webp"))}">`).join("");
  const head = `<style>${fs.readFileSync(find("_base.css"), "utf8")}</style><script>window.PARAMS = ${JSON.stringify(params)}; window.THEME = {}; window.DURATION = ${dur.toFixed(4)};\n${fs.readFileSync(find("_base.js"), "utf8")}</script>`;
  b = b.replace(/<!--INCLUDE:([\w.-]+)-->/g, (_, i) => `<script>\n${fs.readFileSync(find(i), "utf8")}\n//# sourceURL=${i}\n</script>`);
  b = b.replace("<!--IMAGES-->", () => imgs).replace(/\/\*FONT:([\w-]+):([^*]+)\*\//g, (_, n, r) => `@font-face{font-family:${n};src:url(${uri(path.resolve(PDIR, r))})}`);
  return b.replace("<!--BASE-->", () => head);
}
export async function open(n = 1) { const br = await chromium.launch({ args: ["--no-sandbox", "--disable-gpu"] }); return br; }
export async function page(br, tpl, params, dur) {
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 }); p.on("console", (m) => console.log("[page]", m.text())); p.on("pageerror", (e) => console.log("[ERR]", e.message, (e.stack || "").split("\n").slice(0, 4).join(" | ")));
  await p.setContent(html(tpl, params, dur), { waitUntil: "load" }); await p.evaluate(() => document.fonts.ready.then(() => 1)); return p;
}
// a sheet of frames: cw = width of one cell; crop [x, y, w, h] in grid pixels
export async function sheet(p, ts, out, { cw = 270, cols = 6, crop = [0, 0, 270, 480], label = true } = {}) {
  const d = await p.evaluate(({ ts, cw, cols, crop, label }) => { const ch = Math.round(cw * crop[3] / crop[2]), rows = Math.ceil(ts.length / cols), c = document.createElement("canvas"); c.width = cols * (cw + 4); c.height = rows * (ch + 4); const x = c.getContext("2d"); x.fillStyle = "#444"; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingEnabled = cw < crop[2]; x.imageSmoothingQuality = "high"; ts.forEach((t, i) => { window.renderAt(t); const X = (i % cols) * (cw + 4), Y = Math.floor(i / cols) * (ch + 4); x.drawImage(_cv, crop[0] * 4, crop[1] * 4, crop[2] * 4, crop[3] * 4, X, Y, cw, ch); if (label) { x.fillStyle = "#000"; x.fillRect(X, Y, 44, 14); x.fillStyle = "#ff0"; x.font = "12px sans-serif"; x.fillText(t.toFixed(2), X + 3, Y + 11); } }); return c.toDataURL("image/png"); }, { ts, cw, cols, crop, label });
  fs.writeFileSync(out, Buffer.from(d.slice(22), "base64"));
}
export async function clip(br, tpl, params, dur, out, { fps = 30, workers = 4, from = 0, to = null, crf = 14, scale = null, rate = 1 } = {}) {
  const n = Math.round(dur * fps), a = Math.round(from * fps), b = to == null ? n : Math.round(to * fps), N = b - a, per = Math.ceil(N / workers), parts = [];
  await Promise.all([...Array(workers).keys()].map(async (w) => { const s = a + w * per, e = Math.min(b, s + per); if (s >= e) return; const f = `${out}.${w}.mp4`; parts[w] = f; const p = await page(br, tpl, params, dur);
    const ff = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "mjpeg", "-i", "-", "-vf", (scale ? `scale=${scale}:flags=area,` : "") + "setsar=1", "-c:v", "libx264", "-preset", "veryfast", "-crf", String(crf), "-pix_fmt", "yuv420p", "-an", f], { stdio: ["pipe", "inherit", "inherit"] });
    for (let i = s; i < e; i += 8) { const ts = []; for (let k = i; k < Math.min(e, i + 8); k++) ts.push(k / fps * rate); const fr = await p.evaluate((ts) => ts.map((t) => { window.renderAt(t); return _cv.toDataURL("image/jpeg", 0.95).slice(23); }), ts); for (const q of fr) if (!ff.stdin.write(Buffer.from(q, "base64"))) await new Promise((r) => ff.stdin.once("drain", r)); }
    ff.stdin.end(); await new Promise((r) => ff.on("close", r)); await p.close(); }));
  const L = out + ".txt"; fs.writeFileSync(L, parts.filter(Boolean).map((f) => `file '${f}'`).join("\n")); await new Promise((r) => spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", L, "-c", "copy", out], { stdio: "inherit" }).on("close", r)); parts.filter(Boolean).forEach((f) => fs.unlinkSync(f)); fs.unlinkSync(L);
}
