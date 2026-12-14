import { SUPABASE_URL, SUPABASE_ANON_KEY } from "./config.js";

const KEY = "guardado-links";
const DRAWERS = "guardado-cajones";
const AUTO = "guardado-automaticos";

function localStore() {
  const read = () => JSON.parse(localStorage.getItem(KEY) ?? "[]");
  const write = (links) => localStorage.setItem(KEY, JSON.stringify(links));
  return {
    demo: true,
    async isLoggedIn() { return true; },
    async token() { return null; },
    async email() { return ""; },
    async drawers() { return JSON.parse(localStorage.getItem(DRAWERS) ?? "[]"); },
    async saveDrawers(names) { localStorage.setItem(DRAWERS, JSON.stringify(names)); },
    async auto() { return localStorage.getItem(AUTO) !== "no"; },
    async saveAuto(on) { localStorage.setItem(AUTO, on ? "si" : "no"); },
    async list() { return read(); },
    async add(link) {
      const row = { note: "", summary: "", preview: "", done_at: null, title: "", image: "", meta_at: null, position: null, drawer: "", spot: null, ...link, id: crypto.randomUUID(), created_at: new Date().toISOString() };
      write([row, ...read()]);
      return row;
    },
    async update(id, fields) { write(read().map((l) => (l.id === id ? { ...l, ...fields } : l))); },
    async remove(id) { write(read().filter((l) => l.id !== id)); },
  };
}

async function supabaseStore() {
  const { createClient } = await import("https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2/+esm");
  const db = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
  const check = ({ data, error }) => { if (error) throw error; return data; };
  const session = async () => (await db.auth.getSession()).data.session;
  // Copia de la última lista en este dispositivo, para poder verla sin conexión. Se borra al cerrar sesión.
  const SAVED = "/_mi-lista";
  const recall = async () => {
    try { return (await (await (await caches.open("cajonera-datos")).match(SAVED))?.json()) ?? null; } catch { return null; }
  };
  // De a un cambio por vez: la lista y los cajones llegan juntos y no tienen que pisarse.
  let writing = Promise.resolve();
  const remember = (changes) => (writing = writing.then(async () => {
    try { await (await caches.open("cajonera-datos")).put(SAVED, new Response(JSON.stringify({ ...(await recall()), ...changes }))); } catch { /* sin lugar: se sigue igual */ }
  }));
  const forget = async () => { try { await caches.delete("cajonera-datos"); } catch { /* nada que borrar */ } };
  return {
    demo: false,
    offline: false, // true cuando la lista que se ve es la copia
    async isLoggedIn() {
      const { data, error } = await db.auth.getSession();
      if (data.session) return true;
      // La sesión venció y no hay red para renovarla: se puede seguir mirando la copia.
      const noNetwork = error?.name === "AuthRetryableFetchError" || !navigator.onLine;
      return noNetwork && Boolean(await recall());
    },
    async token() { return (await session())?.access_token; },
    async email() {
      return (await session())?.user.email ?? (await recall())?.email ?? "";
    },
    async login(email, password) {
      check(await db.auth.signInWithPassword({ email, password }));
      await forget(); // que no quede la copia de otra cuenta
    },
    async logout() {
      check(await db.auth.signOut());
      await forget();
    },
    async list() {
      // Siempre se intenta pedirla: navigator.onLine a veces dice "sin conexión" cuando sí hay.
      try {
        const links = check(await db.from("links").select("*").order("created_at", { ascending: false }));
        this.offline = false;
        await remember({ email: (await session())?.user.email ?? "", links });
        return links;
      } catch (error) {
        const saved = await recall();
        if (!saved?.links) throw error;
        this.offline = true;
        return saved.links;
      }
    },
    // Los cajones propios viajan con la cuenta (datos del usuario), así se ven igual en todos los dispositivos.
    async drawers() {
      try {
        const names = check(await db.auth.getUser()).user.user_metadata.cajones ?? [];
        await remember({ drawers: names });
        return names;
      } catch (error) {
        const saved = await recall();
        if (!saved?.drawers) throw error;
        return saved.drawers;
      }
    },
    async saveDrawers(names) {
      check(await db.auth.updateUser({ data: { cajones: names } }));
      await remember({ drawers: names });
    },
    // Igual que los cajones: la elección viaja con la cuenta.
    async auto() {
      try {
        const auto = check(await db.auth.getUser()).user.user_metadata.cajones_automaticos !== false;
        await remember({ auto });
        return auto;
      } catch {
        return (await recall())?.auto ?? true;
      }
    },
    async saveAuto(on) {
      check(await db.auth.updateUser({ data: { cajones_automaticos: on } }));
      await remember({ auto: on });
    },
    async add(link) { return check(await db.from("links").insert(link).select().single()); },
    async update(id, fields) { check(await db.from("links").update(fields).eq("id", id)); },
    async remove(id) { check(await db.from("links").delete().eq("id", id)); },
    async shortcutToken() {
      const row = check(await db.from("shortcut_tokens").select("token").maybeSingle());
      return (row ?? check(await db.from("shortcut_tokens").insert({}).select("token").single())).token;
    },
  };
}

export const createStore = async () => (SUPABASE_URL && SUPABASE_ANON_KEY ? supabaseStore() : localStore());
