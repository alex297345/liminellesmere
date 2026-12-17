// Takes a note from a browser and keeps only what a note may hold. Throws {status:400} on anything that does not fit.
export const LIMITS = { name: 40, text: 1000, reply: 1000, perHour: 12, waiting: 300, points: 400 };
const KINDS = ["Colour or texture", "Wrong shape or size", "Wrong place", "Something missing", "Remove this", "Idea or question"];
const FIXED = { door: "Add a door", nodoor: "Remove a door", wall: "Add a wall", nowall: "Remove a wall" };
const GAMES = ["cs2", "tf2", "koth", "cp"];
const bad = m => Object.assign(new Error(m), { status: 400 });
const num = (v, a, b) => { if (typeof v !== "number" || !Number.isFinite(v) || v < a || v > b) throw bad("That spot is not on the map."); return Math.round(v) };

export function clean(n, owner) {
  if (!n || typeof n !== "object") throw bad("That could not be read.");
  if (!["pin", "area", "draw", "photo", ...Object.keys(FIXED)].includes(n.t)) throw bad("That could not be read.");
  if (!Array.isArray(n.pts) || !n.pts.length || n.pts.length > LIMITS.points) throw bad("Mark a spot on the map first.");
  const two = ["area", "wall", "nowall"].includes(n.t), o = { t: n.t, pts: n.pts.map(p => Array.isArray(p) ? [num(p[0], -8000, 8000), num(p[1], -9500, 7500)] : (() => { throw bad("That could not be read.") })()) };
  if (two && o.pts.length < 2) throw bad("That could not be read."); if (n.t !== "draw") o.pts = o.pts.slice(0, two ? 2 : 1);
  o.text = String(n.text ?? "").replace(/\r\n?/g, "\n").replace(/[^\P{C}\n]/gu, "").trim().slice(0, owner ? 4000 : LIMITS.text);
  o.kind = FIXED[n.t] || (KINDS.includes(n.kind) ? n.kind : KINDS[0]);
  o.layer = ["roofs", "inside"].includes(n.layer) ? n.layer : "roofs"; o.pics = [];
  if (FIXED[n.t]) { o.dir = n.dir ? 1 : 0; o.w = num(n.w || 0, 0, 400) }
  if (n.photo != null) { o.photo = num(n.photo, 0, 999); if (!Array.isArray(n.uv) || n.uv.length !== 2 || !n.uv.every(v => typeof v === "number" && v >= 0 && v <= 1)) throw bad("That spot is not on the picture."); o.uv = n.uv.map(v => Math.round(v * 1000) / 1000) }
  if (n.game) { if (!GAMES.includes(n.game)) throw bad("That could not be read."); o.game = n.game }       // left out = both games
  if (owner) {
    o.pics = (Array.isArray(n.pics) ? n.pics : []).filter(x => /^[a-f0-9]{32}$/.test(x)).slice(0, 12);
    if (n.getpos) o.getpos = String(n.getpos).slice(0, 160); if (n.oldpics > 0) o.oldpics = num(n.oldpics, 0, 50);
  }
  if (!o.text && !o.pics.length) throw bad("Write a few words first.");
  return o;
}
