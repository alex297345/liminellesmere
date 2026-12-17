// Server of the public notes site. Visitors read approved notes and send suggestions (status pending); only the owner sees and changes the rest.
// Secrets: OWNER_PASSWORD (sign-in), SYNC_KEY (map build tools, and signs the cookie), TURNSTILE_SECRET (bot check).
import { clean, LIMITS } from "./clean.js";

const enc = new TextEncoder(), hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
const sha = async s => hex(await crypto.subtle.digest("SHA-256", enc.encode(s)));
const hmac = async (key, s) => hex(await crypto.subtle.sign("HMAC", await crypto.subtle.importKey("raw", enc.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]), enc.encode(s)));
const same = async (a, b) => crypto.subtle.timingSafeEqual(enc.encode(await sha(a)), enc.encode(await sha(b)));
const random = n => hex(crypto.getRandomValues(new Uint8Array(n)));
const json = (o, status = 200, h = {}) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json", "cache-control": "no-store", "x-content-type-options": "nosniff", ...h } });
class Stop extends Error { constructor(status, msg) { super(msg); this.status = status } }

const COOKIE = "__Host-owner", DAYS = 60;
const seal = (env, exp) => hmac(env.SYNC_KEY + "|" + env.OWNER_PASSWORD, "owner." + exp);   // a new password signs everyone out
async function isOwner(req, env) {
  if (!env.SYNC_KEY || !env.OWNER_PASSWORD) return false;
  const a = req.headers.get("authorization");
  if (a) return a.startsWith("Bearer ") && same(a.slice(7), env.SYNC_KEY);
  const c = (req.headers.get("cookie") || "").split(/;\s*/).find(x => x.startsWith(COOKIE + "="));
  if (!c) return false;
  const [exp, sig] = c.slice(COOKIE.length + 1).split(".");
  return +exp > Date.now() && !!sig && same(sig, await seal(env, exp));
}

async function limit(req, env, what, max) {
  const hour = Math.floor(Date.now() / 36e5), k = what + ":" + hour + ":" + (await hmac(env.SYNC_KEY, what + hour + (req.headers.get("cf-connecting-ip") || "local"))).slice(0, 32);
  const r = await env.DB.prepare("INSERT INTO hits VALUES(?,?,1) ON CONFLICT(k) DO UPDATE SET n=n+1 RETURNING n").bind(k, hour).first();
  if (r.n === 1) await env.DB.prepare("DELETE FROM hits WHERE hour<?").bind(hour - 1).run();
  if (r.n > max) throw new Stop(429, "That is a lot in one hour. Please try again later.");
}

async function body(req, max = 60000) {
  const b = await req.arrayBuffer();
  if (b.byteLength > max) throw new Stop(413, "That is too big.");
  try { const o = JSON.parse(new TextDecoder().decode(b)); if (o && typeof o === "object" && !Array.isArray(o)) return o } catch {}
  throw new Stop(400, "That could not be read.");
}

const view = (r, owner) => { const d = JSON.parse(r.data), o = { ...d, id: r.id, num: r.num, done: !!r.done, reply: r.reply, name: r.name, visitor: !!r.visitor, made: r.made, status: r.status }; if (!owner) { delete o.getpos; delete o.oldpics } return o };
const bump = env => env.DB.prepare("UPDATE meta SET v=v+1 WHERE k='rev'");
const nextNum = async env => (await env.DB.prepare("UPDATE meta SET v=v+1 WHERE k='num' RETURNING v").first()).v;
const get = (env, id) => env.DB.prepare("SELECT * FROM notes WHERE id=?").bind(id).first();

async function bot(req, env, token) {
  if (!env.TURNSTILE_SITE_KEY) return;
  const f = new FormData(); f.set("secret", env.TURNSTILE_SECRET || ""); f.set("response", String(token || "")); const ip = req.headers.get("cf-connecting-ip"); if (ip) f.set("remoteip", ip);
  const r = await (await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: f })).json();
  if (!r.success) throw new Stop(403, "The check that you are a person did not pass. Please try again.");
}

async function api(req, env, url) {
  const m = req.method, p = url.pathname, owner = await isOwner(req, env);
  if (m !== "GET" && !req.headers.get("authorization") && req.headers.get("origin") !== url.origin) throw new Stop(403, "Not allowed from another site.");

  if (p === "/api/notes" && m === "GET") {
    const rev = (await env.DB.prepare("SELECT v FROM meta WHERE k='rev'").first()).v;
    if (url.searchParams.get("rev") === rev + (owner ? "o" : "v")) return new Response(null, { status: 204, headers: { "cache-control": "no-store" } });
    const { results } = await env.DB.prepare(`SELECT * FROM notes ${owner ? "" : "WHERE status='approved'"} ORDER BY num DESC`).all();
    return json({ rev: rev + (owner ? "o" : "v"), owner, check: env.TURNSTILE_SITE_KEY || "", notes: results.map(r => view(r, owner)) });
  }
  if (p === "/api/mine" && m === "POST") {       // a visitor's own suggestions, found by the secret keys their browser kept
    const k = ((await body(req)).keys || []); if (!Array.isArray(k)) throw new Stop(400, "That could not be read.");
    const h = await Promise.all(k.slice(0, 50).map(x => sha(String(x)))); if (!h.length) return json({ notes: [] });
    const { results } = await env.DB.prepare(`SELECT * FROM notes WHERE keyhash IN (${h.map(() => "?").join()})`).bind(...h).all();
    return json({ notes: results.map(r => ({ ...view(r, false), key: k[h.indexOf(r.keyhash)] })) });
  }
  if (p === "/api/suggest" && m === "POST") {
    const b = await body(req); if (b.website) return json({ ok: true });                 // a field people can't see: only bots fill it in
    const d = clean(b.note, false), name = String(b.name || "").replace(/[\p{C}\s]+/gu, " ").trim().slice(0, LIMITS.name);
    await limit(req, env, "suggest", LIMITS.perHour); await bot(req, env, b.token);
    if ((await env.DB.prepare("SELECT COUNT(*) n FROM notes WHERE status='pending'").first()).n >= LIMITS.waiting) throw new Stop(503, "A lot of suggestions are waiting already. Please try again in a few days.");
    const id = "v" + random(8), key = random(16), num = await nextNum(env), now = new Date().toISOString();
    await env.DB.batch([env.DB.prepare("INSERT INTO notes VALUES(?,?,'pending',1,?,?,0,'',?,?,?)").bind(id, num, name, JSON.stringify(d), now, now, await sha(key)), bump(env)]);
    return json({ ok: true, id, num, key });
  }
  if (p === "/api/withdraw" && m === "POST") {
    const r = await env.DB.prepare("DELETE FROM notes WHERE keyhash=? AND status='pending' RETURNING id").bind(await sha(String((await body(req)).key))).first();
    if (!r) throw new Stop(409, "That suggestion has already been looked at."); await bump(env).run(); return json({ ok: true });
  }
  if (p === "/api/login" && m === "POST") {
    await limit(req, env, "login", 10); const b = await body(req, 2000);
    if (!env.OWNER_PASSWORD || !env.SYNC_KEY || !await same(String(b.password || ""), env.OWNER_PASSWORD)) throw new Stop(403, "That password is not right.");
    const exp = Date.now() + DAYS * 864e5;
    return json({ ok: true }, 200, { "set-cookie": `${COOKIE}=${exp}.${await seal(env, exp)}; Path=/; Max-Age=${DAYS * 86400}; HttpOnly; Secure; SameSite=Strict` });
  }
  if (p === "/api/logout" && m === "POST") return json({ ok: true }, 200, { "set-cookie": `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Strict` });

  // ---- from here on: the owner only ----
  if (!owner) throw new Stop(p.startsWith("/api/") && m !== "GET" ? 403 : 404, "Please sign in first.");
  if (p === "/api/pics" && m === "POST") {
    const b = await req.arrayBuffer(), u = new Uint8Array(b);
    if (b.byteLength > 1.5e6) throw new Stop(413, "That photo is too big."); if (u[0] !== 0xff || u[1] !== 0xd8) throw new Stop(415, "That is not a JPEG photo.");
    const id = random(16); await env.DB.prepare("INSERT INTO pics VALUES(?,?,?)").bind(id, b, new Date().toISOString()).run(); return json({ id });
  }
  const q = p.match(/^\/api\/notes\/([a-z0-9]{4,40})$/); if (!q) throw new Stop(404, "Nothing here.");
  const id = q[1], old = await get(env, id), now = new Date().toISOString();
  if (m === "DELETE") { await env.DB.batch([env.DB.prepare("DELETE FROM notes WHERE id=?").bind(id), bump(env)]); return json({ ok: true }) }
  if (m === "PUT") {                              // the whole note, from the map editor or the importer
    const b = await body(req), d = clean(b, true), st = ["approved", "hidden", "pending", "denied"].includes(b.status) ? b.status : old?.status || "approved", done = b.done ? 1 : 0;
    if (old) await env.DB.batch([env.DB.prepare("UPDATE notes SET data=?,status=?,done=?,reply=?,edited=? WHERE id=?").bind(JSON.stringify(d), st, done, b.reply == null ? old.reply : String(b.reply).slice(0, LIMITS.reply), now, id), bump(env)]);
    else {
      let num = Number.isInteger(b.num) && b.num > 0 && !await env.DB.prepare("SELECT 1 FROM notes WHERE num=?").bind(b.num).first() ? b.num : 0;
      if (num) await env.DB.prepare("UPDATE meta SET v=MAX(v,?) WHERE k='num'").bind(num).run(); else num = await nextNum(env);
      await env.DB.batch([env.DB.prepare("INSERT INTO notes VALUES(?,?,?,?,?,?,?,?,?,?,NULL)").bind(id, num, st, b.visitor ? 1 : 0, b.visitor ? String(b.name || "").slice(0, LIMITS.name) : "", JSON.stringify(d), done, String(b.reply || "").slice(0, LIMITS.reply), b.made && !isNaN(Date.parse(b.made)) ? new Date(b.made).toISOString() : now, now), bump(env)]);
    }
    return json(view(await get(env, id), true));
  }
  if (m === "PATCH") {                            // approve, deny, reply, done
    if (!old) throw new Stop(404, "That note is gone."); const b = await body(req);
    const st = b.status === undefined ? old.status : b.status; if (!["approved", "denied", "pending", "hidden"].includes(st)) throw new Stop(400, "That could not be read.");
    await env.DB.batch([env.DB.prepare("UPDATE notes SET status=?,reply=?,done=?,edited=? WHERE id=?").bind(st, b.reply === undefined ? old.reply : String(b.reply).trim().slice(0, LIMITS.reply), b.done === undefined ? old.done : b.done ? 1 : 0, now, id), bump(env)]);
    return json(view(await get(env, id), true));
  }
  throw new Stop(405, "Nothing here.");
}

async function pic(req, env, url) {
  const id = url.pathname.slice(5); if (!/^[a-f0-9]{32}$/.test(id)) throw new Stop(404, "Nothing here.");
  const owner = await isOwner(req, env);
  if (!owner && !await env.DB.prepare("SELECT 1 FROM notes WHERE status='approved' AND instr(data,?)>0").bind(`"${id}"`).first()) throw new Stop(404, "Nothing here.");
  const r = await env.DB.prepare("SELECT body FROM pics WHERE id=?").bind(id).first(); if (!r) throw new Stop(404, "Nothing here.");
  return new Response(new Uint8Array(r.body), { headers: { "content-type": "image/jpeg", "cache-control": "private, max-age=300", "x-content-type-options": "nosniff" } });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (url.pathname.startsWith("/api/")) return await api(req, env, url);
      if (url.pathname.startsWith("/pic/")) return await pic(req, env, url);
      return env.ASSETS.fetch(req);
    } catch (e) {
      if (e.status) return json({ error: e.message }, e.status);
      console.error(e.stack || e); return json({ error: "Something went wrong here. Please try again." }, 500);
    }
  }
};
