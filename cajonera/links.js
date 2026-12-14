// Funciones puras sobre links (sin DOM), para poder probarlas solas.

// Lo que comparte el iPhone a veces trae texto además del link.
export function extractUrl(text) {
  const trimmed = String(text).trim();
  let candidate = trimmed.match(/https?:\/\/\S+/i)?.[0];
  if (!candidate && /^[^\s/]+\.[a-z]{2,}(\/\S*)?$/i.test(trimmed)) candidate = `https://${trimmed}`;
  try { return new URL(candidate).href; } catch { return null; }
}

const isHost = (host, ...domains) => domains.some((d) => host === d || host.endsWith(`.${d}`));

// Dos enlaces son el mismo aunque cambien el "www", la barra final o los datos de seguimiento.
const TRACKING = /^(utm_\w+|fbclid|gclid|igsh|igshid|mc_cid|mc_eid|ref_src)$/;
export function linkKey(url) {
  const video = youtubeId(url);
  if (video) return `youtube:${video}`;
  const { hostname, pathname, searchParams, hash } = new URL(url);
  const host = hostname.replace(/^(www|m)\./, "");
  const social = isHost(host, "x.com", "twitter.com") ? ["s", "t"] : isHost(host, "spotify.com") ? ["si"] : [];
  const query = [...searchParams].filter(([name]) => !TRACKING.test(name) && !social.includes(name));
  query.sort(([a], [b]) => a.localeCompare(b));
  const anchor = /tracking_id=/.test(hash) ? "" : hash;
  return `${host}${pathname.replace(/\/+$/, "")}?${new URLSearchParams(query)}${anchor}`;
}

// Para buscar sin que importen mayúsculas ni tildes.
export const plain = (text) => String(text).normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();

export function youtubeId(url) {
  const { hostname, pathname, searchParams } = new URL(url);
  let id = null;
  if (isHost(hostname, "youtu.be")) id = pathname.split("/")[1];
  else if (isHost(hostname, "youtube.com")) {
    id = searchParams.get("v") ?? pathname.match(/^\/(?:shorts|live|embed)\/([^/]+)/)?.[1];
  }
  return /^[\w-]{11}$/.test(id ?? "") ? id : null;
}

// Cada tipo: [nombre del filtro, nombre de un solo link, ícono]
const TYPES = {
  short: ["Shorts", "Short de YouTube", "video"],
  youtube: ["YouTube", "Video de YouTube", "video"],
  reel: ["Reels", "Reel de Instagram", "instagram"],
  igpost: ["Posts de Instagram", "Post de Instagram", "instagram"],
  story: ["Historias", "Historia de Instagram", "instagram"],
  instagram: ["Instagram", "Enlace de Instagram", "instagram"],
  tiktok: ["TikTok", "Video de TikTok", "video"],
  video: ["Videos", "Video", "video"],
  tweet: ["Posts de X", "Post de X", "chat"],
  work: ["Trabajo", "Enlace de trabajo", "work"],
  podcast: ["Podcasts", "Podcast", "music"],
  music: ["Música", "Música", "music"],
  repo: ["Repos", "Repo de GitHub", "code"],
  map: ["Mapas", "Lugar en el mapa", "pin"],
  pdf: ["PDF", "PDF", "file"],
  image: ["Imágenes", "Imagen", "image"],
  doc: ["Documentos", "Documento", "file"],
  shop: ["Compras", "Producto", "bag"],
  note: ["Notas", "Nota", "file"],
  site: ["Sitios", "Sitio", "link"],
};

function typeKey(url) {
  const { hostname: host, pathname: path } = new URL(url);
  if (isHost(host, "youtube.com", "youtu.be")) return path.startsWith("/shorts/") ? "short" : "youtube";
  if (isHost(host, "instagram.com")) {
    if (/\/reels?\//.test(path)) return "reel";
    if (/\/p\//.test(path)) return "igpost";
    return path.startsWith("/stories/") ? "story" : "instagram";
  }
  if (isHost(host, "tiktok.com")) return "tiktok";
  if (isHost(host, "vimeo.com", "twitch.tv")) return "video";
  if (isHost(host, "x.com", "twitter.com")) return "tweet";
  if (isHost(host, "linkedin.com", "lnkd.in", "getonbrd.com") ||
      /(^|\.)(bumeran|zonajobs|computrabajo|indeed|glassdoor)\./.test(host)) return "work";
  if (isHost(host, "podcasts.apple.com") || (isHost(host, "spotify.com") && /\/(episode|show)\//.test(path))) return "podcast";
  if (isHost(host, "spotify.com", "music.apple.com", "soundcloud.com", "bandcamp.com")) return "music";
  if (isHost(host, "github.com")) return "repo";
  if (isHost(host, "maps.app.goo.gl", "maps.google.com", "maps.apple.com") ||
      (/(^|\.)google\.[a-z.]+$/.test(host) && path.startsWith("/maps"))) return "map";
  if (/\.pdf$/i.test(path)) return "pdf";
  if (/\.(png|jpe?g|gif|webp|avif)$/i.test(path)) return "image";
  if (isHost(host, "docs.google.com", "drive.google.com", "notion.so", "notion.site")) return "doc";
  if (isHost(host, "meli.la", "amzn.to", "a.co") ||
      /(^|\.)(mercadolibre|mercadolivre|amazon|ebay|etsy|aliexpress|shopee|temu|shein|fravega|garbarino|musimundo|falabella|dafiti|tiendamia|mitiendanube)\./.test(host) ||
      /\/(products?|productos)\/[^/]/.test(path)) return "shop";
  // Una página interna suele ser una nota; una portada, no.
  return path.length > 1 ? "note" : "site";
}

const type = (key) => {
  const [plural, singular, icon] = TYPES[key];
  return { key, plural, singular, icon };
};

export const typeOf = (url) => type(typeKey(url));

// Un cajón propio se guarda con su nombre.
const custom = (name) => ({ key: name, plural: name, singular: name, icon: "drawer" });

// Los cajones que armó cada uno, por nombre.
let own = [];
export const setOwnDrawers = (names) => { own = names; };
// Los que se arman solos según el tipo de enlace se pueden apagar desde Perfil.
let automatic = true;
export const setAutoDrawers = (on) => { automatic = on; };

const words = (text) => plain(text).split(/[^\p{L}\p{N}]+/u).filter(Boolean);
// "Recetas" también tiene que encontrar "receta".
const stem = (word) => (word.length > 4 ? word.replace(/(es|s)$/, "") : word);

// Un enlace va solo a un cajón propio si su título, su comentario o su dirección lo nombran.
function named(link) {
  const text = words(`${link.title ?? ""} ${link.note ?? ""} ${link.url}`);
  return own.find((name) => {
    const wanted = words(name).map(stem);
    return wanted.length && wanted.every((part) => text.some((word) => (part.length > 3 ? word.startsWith(part) : word === part)));
  });
}

// El cajón que ya viene armado con ese nombre, si lo hay.
export const builtIn = (name) => Object.keys(TYPES).map(type)
  .find((drawer) => [drawer.key, drawer.plural, drawer.singular].some((value) => plain(value) === plain(name)));

// Un cajón propio con el mismo nombre que uno armado ("Trabajo") se queda con sus enlaces.
const mine = (drawer) => {
  const name = own.find((item) => builtIn(item)?.key === drawer.key);
  return name ? custom(name) : drawer;
};
const none = (url) => ({ ...typeOf(url), key: "none", plural: "Sin cajón" });

// El cajón de un link: el elegido a mano; si no, uno propio que lo nombre; si no, el que sale de la dirección.
export function drawerOf(link) {
  if (link.drawer === "none") return none(link.url);
  if (link.drawer) return Object.hasOwn(TYPES, link.drawer) ? mine(type(link.drawer)) : custom(link.drawer);
  const name = named(link);
  if (name) return custom(name);
  const natural = mine(typeOf(link.url));
  return automatic || own.includes(natural.key) ? natural : none(link.url);
}

// Los que vienen armados más los propios, tengan o no enlaces.
export const drawers = (links = []) => [
  ...Object.keys(TYPES).map(type),
  ...[...new Set([...own, ...links.map((link) => link.drawer)])]
    .filter((name) => name && !Object.hasOwn(TYPES, name)).sort((a, b) => a.localeCompare(b, "es")).map(custom),
];

// Para elegir más rápido, agrupados.
export const DRAWER_GROUPS = [
  ["Videos", ["youtube", "short", "video", "tiktok"]],
  ["Redes", ["reel", "igpost", "story", "instagram", "tweet"]],
  ["Para leer", ["note", "site", "doc", "pdf", "repo", "work"]],
  ["Otros", ["shop", "map", "podcast", "music", "image"]],
];

export const hostOf = (url) => new URL(url).hostname.replace(/^(www|articulo|listado|m)\./, "");

// El nombre del producto suele venir escrito en la dirección: las tiendas muchas veces no dejan leer la página.
export function productName(url) {
  let best = [];
  for (const segment of new URL(url).pathname.split("/")) {
    let text = segment;
    try { text = decodeURIComponent(segment); } catch { /* queda como está */ }
    const words = text
      .replace(/\.html?$/i, "")
      .replace(/^M[A-Z]{2,3}-?\d+-/, "") // código de publicación de Mercado Libre
      .replace(/(_JM|-i\.\d+\.\d+).*$/i, "")
      .split(/[-_+\s]+/)
      .filter(Boolean);
    if (words.filter((word) => /\p{L}{2}/u.test(word)).length >= 2 && words.length > best.length) best = words;
  }
  const name = best.join(" ");
  return name && name[0].toUpperCase() + name.slice(1, 80);
}

// Título legible: en notas y sitios, la dirección dice más que el tipo.
export function describe(url) {
  const { key, singular } = typeOf(url);
  if (key === "shop") return productName(url) || singular;
  if (key !== "note" && key !== "site" && key !== "repo") return singular;
  const { pathname } = new URL(url);
  return `${hostOf(url)}${pathname === "/" ? "" : pathname}`;
}
