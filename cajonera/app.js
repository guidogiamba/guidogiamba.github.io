import { DRAWER_GROUPS, builtIn, describe, drawerOf, drawers, extractUrl, hostOf, linkKey, plain, setAutoDrawers, setOwnDrawers, youtubeId } from "./links.js";
import { icon } from "./icons.js";
import { createStore } from "./store.js";
import { SUPABASE_URL, SUPABASE_ANON_KEY } from "./config.js";

const $ = (selector) => document.querySelector(selector);
let store;
let links = [];
let own = []; // cajones propios
let auto = true; // cajones que se arman solos
let view = "pending"; // "pending" | "drawers" | "history" | "profile"
let renaming = null; // cajón propio al que se le está cambiando el nombre
let filter = "all";
let editing = null; // link al que se le está escribiendo el comentario
let query = ""; // lo que se está buscando
let searching = false; // el campo de búsqueda está abierto
let reordering = false; // muestra el agarre para ordenar a mano
let flashing = null; // tarjeta que se resalta un momento
let status = "loading"; // "loading" | "ready" | "failed": la primera carga de la lista
// Sin una vista elegida: cuadrícula en la compu, lista en el celular.
let layout = localStorage.getItem("guardado-vista") || (matchMedia("(min-width: 900px)").matches ? "grid" : "list");
let sort = localStorage.getItem("guardado-orden") || "mio"; // "mio" | "fecha" | "cajon"
const wideScreen = matchMedia("(min-width: 900px)"); // el modo libre es solo para pantallas grandes

function say(text) {
  $("#message").textContent = text;
  $("#message").hidden = !text;
}

// Aviso corto que se va solo. Con "undo" dura más y ofrece deshacer.
let toastTimer;
function toast(text, undo) {
  $("#toast span").textContent = text;
  $("#undo").hidden = !undo;
  $("#undo").onclick = undo && (() => { $("#toast").hidden = true; run(undo); });
  $("#toast").hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $("#toast").hidden = true; }, undo ? 6000 : 2500);
}

// Corre una acción y muestra el error en pantalla si falla.
async function run(action, report = say) {
  try { report(""); await action(); }
  catch (error) { console.error(error); report("Algo salió mal. Revisá tu conexión y probá de nuevo"); }
}

function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

function button(label, name, onclick, showLabel = false) {
  const text = showLabel === true ? label : showLabel;
  const node = el("button", { type: "button", title: label, onclick }, icon(name), ...(text ? [el("span", { className: "label", textContent: text })] : []));
  node.setAttribute("aria-label", label);
  return node;
}

const shortDate = (value) => new Date(value).toLocaleDateString("es-AR", { day: "numeric", month: "short", year: "numeric" }).replace(/ de /g, " ");
const time = (value) => new Date(value).toLocaleTimeString("es-AR", { hour: "2-digit", minute: "2-digit", hour12: false });

function dayName(value) {
  const day = new Date(value).toDateString();
  const yesterday = new Date();
  yesterday.setDate(yesterday.getDate() - 1);
  if (day === new Date().toDateString()) return "Hoy";
  return day === yesterday.toDateString() ? "Ayer" : shortDate(value);
}

// Fecha corta para la etiqueta; el año solo aparece si no es el actual.
function badgeDate(value) {
  const date = new Date(value);
  const year = date.getFullYear() === new Date().getFullYear() ? {} : { year: "numeric" };
  return date.toLocaleDateString("es-AR", { day: "numeric", month: "short", ...year }).replace(/ de /g, " ");
}

// Menú de los tres puntos.
function menu(link) {
  const item = (label, name, onclick, className = "") =>
    el("button", { type: "button", className, onclick }, icon(name), label);
  const summary = el("summary", { title: "Más opciones" }, icon("more"));
  summary.setAttribute("aria-label", "Más opciones");
  return el("details", { className: "menu" }, summary,
    el("div", {},
      item(link.note ? "Editar comentario" : "Agregar comentario", "comment", () => openComment(link)),
      item("Cambiar de cajón", "drawer", () => openDrawers(link)),
      item(link.preview ? "Cambiar imagen" : "Agregar imagen", "image", () => pickPreview(link)),
      item("Actualizar datos", "refresh", () => { failed.delete(link.id); noService = false; run(() => enrich(link)); }),
      ...(link.preview ? [item("Quitar imagen", "undo", () => run(async () => {
        await store.update(link.id, { preview: "" });
        await refresh();
      }))] : []),
      item("Eliminar", "trash", () => run(async () => {
        if (!confirm("¿Eliminar este enlace? No se puede deshacer.")) return;
        await store.remove(link.id);
        await refresh();
      }), "danger"),
    ),
  );
}

// Para los links sin imagen: el ícono de su tipo sobre el color de la marca.
function tile(link) {
  return el("span", { className: "tile" }, icon(drawerOf(link).icon), el("span", { textContent: hostOf(link.url) }));
}

// La imagen elegida a mano le gana a la buscada; si no hay ninguna, una tarjeta de color.
function media(link) {
  const id = youtubeId(link.url);
  const source = link.preview || link.image || (id && `https://i.ytimg.com/vi/${id}/mqdefault.jpg`);
  const box = el("a", { className: "media", href: link.url, target: "_blank", rel: "noopener noreferrer", tabIndex: -1 });
  box.setAttribute("aria-hidden", "true");
  if (source) box.append(el("img", { src: source, alt: "", loading: "lazy", onerror: () => box.replaceChildren(tile(link)) }));
  else box.append(tile(link));
  return box;
}

function card(link) {
  const done = Boolean(link.done_at);
  const node = el("li", { className: `card${done ? " done" : ""}${link.id === flashing ? " flash" : ""}` },
    media(link),
    el("a", { className: "entry", href: link.url, target: "_blank", rel: "noopener noreferrer" },
      el("span", { className: "title", textContent: link.title || describe(link.url) }),
      ...(fetching.has(link.id) ? [el("span", { className: "meta", textContent: "Buscando vista previa…" })] : []),
      ...(link.summary ? [el("span", { className: "summary", textContent: link.summary })] : []),
      ...(link.note ? [el("span", { className: "note", textContent: link.note })] : []),
      el("span", { className: "meta source", textContent: `${drawerOf(link).plural} · ${hostOf(link.url)}` }),
      ...(done ? [el("span", { className: "meta", textContent: `Guardado el ${shortDate(link.created_at)}` })] : []),
    ),
    el("time", { className: "date", dateTime: link.done_at ?? link.created_at, textContent: badgeDate(link.done_at ?? link.created_at),
      title: done ? `Visto el ${shortDate(link.done_at)}, ${time(link.done_at)}` : `Guardado el ${shortDate(link.created_at)}` }),
    el("div", { className: "actions" },
      button(done ? "Volver a Inicio" : "Marcar visto", done ? "undo" : "check", () => run(async () => {
        const previous = link.done_at ?? null;
        await store.update(link.id, { done_at: done ? null : new Date().toISOString() });
        await refresh();
        toast(done ? "Volvió a Inicio" : "Listo, quedó en tu historial", async () => {
          await store.update(link.id, { done_at: previous });
          await refresh();
        });
      }), done ? "Volver" : true),
      button("Copiar", "copy", () => run(async () => {
        await navigator.clipboard.writeText(link.url);
        toast("Enlace copiado");
      }), true),
      menu(link),
    ),
    ...(done || !(isFree() || (sort === "mio" && reordering)) ? [] : [grip(link)]),
  );
  node.dataset.id = link.id;
  // La tarjeta se agarra desde cualquier parte, menos desde sus botones.
  node.addEventListener("pointerdown", (event) => {
    if (event.target.closest("button, summary, .menu")) return;
    if (isFree() && !done) startFreeDrag(event, node, link);
    else holdToCarry(event, node, link);
  });
  // Sin el arrastre ni el menú propios del navegador, que cortan el gesto.
  node.addEventListener("dragstart", (event) => event.preventDefault());
  node.addEventListener("contextmenu", (event) => { if (dragging) event.preventDefault(); });
  return node;
}

// --- Modo libre: cada tarjeta donde la dejaste, como en un escritorio ---

const CARD = 240, GAP = 16;
const isFree = () => document.body.classList.contains("free");
const byDate = (a, b) => Date.parse(b.created_at) - Date.parse(a.created_at);

function setSpot(node, spot) {
  const width = $("#list").clientWidth;
  node.style.left = `${Math.max(0, Math.min(spot.x, width - CARD))}px`;
  node.style.top = `${Math.max(0, spot.y)}px`;
  node.style.zIndex = spot.z ?? 1;
}

const topZ = () => Math.max(1, ...links.map((link) => link.spot?.z ?? 1));

function fitCanvas() {
  const bottoms = [...$("#list").querySelectorAll("li.card")].map((node) => node.offsetTop + node.offsetHeight);
  $("#list").style.height = `${Math.max(window.innerHeight - 240, ...bottoms) + 80}px`;
}

async function saveSpot(link, spot) {
  link.spot = spot;
  await run(() => store.update(link.id, { spot }));
}

// Pone cada tarjeta en su lugar; a las que no tienen, les busca un hueco libre.
function placeFree() {
  const nodes = [...$("#list").querySelectorAll("li.card")];
  const width = $("#list").clientWidth;
  if (!width || !nodes.length) return;
  const height = Math.max(...nodes.map((node) => node.offsetHeight));
  const taken = links.filter((link) => !link.done_at && link.spot).map((link) => link.spot);
  const columns = Math.max(1, Math.floor((width + GAP) / (CARD + GAP)));
  const free = (x, y) => !taken.some((spot) => Math.abs(spot.x - x) < CARD && Math.abs(spot.y - y) < height);
  let slot = 0, warned = false;
  for (const node of nodes) {
    const link = links.find((item) => item.id === node.dataset.id);
    if (!link.spot) {
      let x, y;
      do {
        x = (slot % columns) * (CARD + GAP);
        y = Math.floor(slot / columns) * (height + GAP);
        slot++;
      } while (!free(x, y));
      const spot = { x, y, z: 1 };
      taken.push(spot);
      // Se guarda enseguida: así mover una no reacomoda a las demás.
      if (store.demo || link.spot !== undefined) saveSpot(link, spot);
      else { link.spot = spot; warned = true; }
    }
    setSpot(node, link.spot);
  }
  if (warned) say("En modo libre los lugares todavía no se guardan: falta correr supabase/actualizar.sql en Supabase");
  fitCanvas();
}

function startFreeDrag(event, card, link) {
  if (event.button !== 0 || dragging) return;
  const from = { x: event.clientX, y: event.clientY + window.scrollY, left: card.offsetLeft, top: card.offsetTop };
  let moved = false;
  const move = (e) => {
    const dx = e.clientX - from.x, dy = e.clientY + window.scrollY - from.y;
    if (!moved && Math.hypot(dx, dy) < 5) return; // un clic no es un arrastre
    if (!moved) { moved = true; dragging = card; card.classList.add("dragging"); card.style.zIndex = topZ() + 1; openTray(link, from.x, event.clientY); }
    card.style.left = `${Math.max(0, Math.min(from.left + dx, $("#list").clientWidth - CARD))}px`;
    card.style.top = `${Math.max(0, from.top + dy)}px`;
    if (!pointTray(e.clientX, e.clientY)) {
      if (e.clientY > window.innerHeight - 40) window.scrollBy(0, 12);
      else if (e.clientY < 40) window.scrollBy(0, -12);
    }
    fitCanvas();
  };
  const end = (e) => {
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
    if (!moved) return;
    dragging = null;
    card.classList.remove("dragging");
    swallowClick();
    const drawer = closeTray(e.type === "pointerup");
    // Si la soltaron en un cajón, la tarjeta vuelve a su lugar y cambia de cajón.
    if (drawer) { render(); return dropInDrawer(link, drawer); }
    nudge(card, link, { x: card.offsetLeft, y: card.offsetTop, z: Number(card.style.zIndex) });
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
}

function nudge(card, link, spot) {
  if (!store.demo && link.spot === undefined) say("Todavía no se guarda el lugar: falta correr supabase/actualizar.sql en Supabase");
  setSpot(card, spot);
  fitCanvas();
  if (store.demo || link.spot !== undefined) saveSpot(link, spot);
  else link.spot = spot;
}

// --- Llevar un enlace a otro cajón arrastrándolo ---

let tray = null; // { from, target } mientras está abierta la bandeja de cajones

// Los cajones donde se puede soltar: los propios primero y después los que ya tienen algo.
function openTray(link, x, y) {
  const current = drawerOf(link).key;
  const used = new Set(links.map((item) => drawerOf(item).key));
  const options = drawers(links).filter((drawer) => drawer.key !== current && (own.includes(drawer.key) || used.has(drawer.key)));
  options.sort((a, b) => own.includes(b.key) - own.includes(a.key));
  tray = { from: { x, y }, at: { x, y }, title: link.title || describe(link.url), options, target: null };
  $("#tray div").replaceChildren(...[...options, { key: "", plural: "Otro…", icon: "plus" }].map((drawer) => {
    const node = el("span", {}, icon(drawer.icon), drawer.plural);
    node.dataset.key = drawer.key;
    return node;
  }));
  // Aparece del lado contrario al dedo, para no quedar debajo apenas se abre.
  $("#tray").classList.toggle("top", y > window.innerHeight / 2);
  $("#tray").hidden = false;
}

// Marca el cajón que está debajo del dedo. Devuelve true si el dedo está sobre la bandeja.
function pointTray(x, y) {
  if (!tray) return false;
  tray.at = { x, y };
  const under = document.elementsFromPoint(x, y);
  // Sin haberse movido un poco no cuenta: así soltar sin querer no cambia nada.
  const moved = Math.hypot(x - tray.from.x, y - tray.from.y) > 24;
  tray.target = moved ? under.find((node) => node.matches("#tray span")) ?? null : null;
  for (const node of $("#tray div").children) node.classList.toggle("over", node === tray.target);
  return under.includes($("#tray"));
}

// Cierra la bandeja. Si se soltó sobre un cajón, lo devuelve.
function closeTray(dropped) {
  const target = dropped ? tray?.target : null;
  const { options, at, title } = tray ?? {};
  tray = null;
  const drawer = target && (options.find((item) => item.key === target.dataset.key) ?? { key: "" });
  if (drawer?.key && !still.matches) fallInto(target, at, title);
  else $("#tray").hidden = true;
  return drawer || null;
}

// El enlace se achica y cae en el cajón, que acusa el golpe como la caja del ícono.
function fallInto(target, at, title) {
  const ghost = $("#ghost"), box = target.getBoundingClientRect();
  ghost.textContent = title;
  ghost.hidden = false;
  ghost.style.translate = `${at.x}px ${at.y}px`;
  const end = `${box.left + box.width / 2}px ${box.top + box.height / 2 + 36}px`; // 36: el fantasma va por encima de su punto
  const fall = ghost.animate(
    [{ translate: `${at.x}px ${at.y}px`, scale: 1, rotate: "0deg", opacity: 1 }, { translate: end, scale: .2, rotate: "12deg", opacity: .3 }],
    { duration: 260, easing: "cubic-bezier(.55, 0, .9, .6)", fill: "forwards" });
  fall.onfinish = () => {
    fall.cancel();
    ghost.hidden = true;
    const squash = target.animate([{ scale: "1" }, { scale: "1.08 .86", offset: .4 }, { scale: "1" }], { duration: 220, easing: EASE });
    // Si ya se empezó a arrastrar otra, la bandeja es de esa.
    squash.onfinish = () => { if (!tray) $("#tray").hidden = true; };
  };
}

function dropInDrawer(link, drawer) {
  if (!drawer.key) return openDrawers(link); // "Otro…": la lista completa y crear uno nuevo
  run(async () => {
    if (!store.demo && link.drawer === undefined) return say("Todavía no se puede: falta correr supabase/actualizar.sql en Supabase");
    const previous = link.drawer;
    await store.update(link.id, { drawer: drawer.key === drawerOf({ ...link, drawer: "" }).key ? "" : drawer.key });
    await refresh();
    toast(`Listo, ahora está en ${drawer.plural}`, async () => {
      await store.update(link.id, { drawer: previous });
      await refresh();
    });
  });
}

// Soltar después de arrastrar no tiene que abrir el enlace.
function swallowClick() {
  const stop = (e) => { e.preventDefault(); e.stopPropagation(); };
  window.addEventListener("click", stop, { capture: true, once: true });
  setTimeout(() => window.removeEventListener("click", stop, { capture: true }), 100);
}

// Con el mouse se arrastra directo; con el dedo, después de mantener apretado (si no, es deslizar la página).
function holdToCarry(event, card, link) {
  if (event.button !== 0 || dragging) return;
  const from = { x: event.clientX, y: event.clientY };
  const byMouse = event.pointerType === "mouse";
  const ghost = $("#ghost");
  let active = false;
  const follow = (x, y) => { ghost.style.translate = `${x}px ${y}px`; };
  const start = () => {
    card.classList.remove("holding");
    active = true;
    dragging = card;
    card.classList.add("carried");
    ghost.textContent = link.title || describe(link.url);
    ghost.hidden = false;
    follow(from.x, from.y);
    openTray(link, from.x, from.y);
  };
  if (!byMouse) card.classList.add("holding");
  const timer = byMouse ? 0 : setTimeout(start, 350);
  const move = (e) => {
    const far = Math.hypot(e.clientX - from.x, e.clientY - from.y) > 8;
    if (!active) {
      if (!far) return;
      if (!byMouse) return end(e);
      start();
    }
    follow(e.clientX, e.clientY);
    pointTray(e.clientX, e.clientY);
  };
  const end = (e) => {
    card.classList.remove("holding");
    clearTimeout(timer);
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
    if (!active) return;
    dragging = null;
    card.classList.remove("carried");
    ghost.hidden = true;
    swallowClick();
    const drawer = closeTray(e.type === "pointerup");
    render();
    if (drawer) dropInDrawer(link, drawer);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
}

// Mientras se arrastra, el dedo no desliza la página.
window.addEventListener("touchmove", (event) => { if (dragging) event.preventDefault(); }, { passive: false });

// --- Orden a mano ---

let dragging = null;
// El de número más alto va arriba; sin orden propio, manda la fecha en que se guardó.
const sortKey = (link) => link.position ?? Date.parse(link.created_at);

// Guarda el lugar nuevo de una tarjeta según las que le quedaron al lado.
async function saveOrder(card) {
  const cards = [...$("#list").querySelectorAll("li.card")];
  const index = cards.indexOf(card);
  const find = (node) => links.find((link) => link.id === node?.dataset.id);
  const link = find(card), above = find(cards[index - 1]), below = find(cards[index + 1]);
  if (!above && !below) return render();
  if (!store.demo && link.position === undefined) {
    say("Todavía no se puede guardar el orden: falta correr supabase/actualizar.sql en Supabase");
    return render();
  }
  const position = above && below ? (sortKey(above) + sortKey(below)) / 2
    : above ? sortKey(above) - 1000 : sortKey(below) + 1000;
  link.position = position;
  links.sort((a, b) => sortKey(b) - sortKey(a));
  render();
  await run(() => store.update(link.id, { position }));
}

// Lleva la tarjeta al lugar de otra moviendo las demás, sin sacar de la página la que se arrastra.
function moveTo(card, target) {
  const cards = [...$("#list").querySelectorAll("li.card")];
  const from = cards.indexOf(card), to = cards.indexOf(target);
  animateList(() => {
    if (to > from) card.before(...cards.slice(from + 1, to + 1));
    else if (to < from) card.after(...cards.slice(to, from));
  });
}

function startDrag(event, card, link) {
  if (event.button !== 0 || dragging) return;
  event.preventDefault();
  dragging = card;
  card.classList.add("dragging");
  const before = [...$("#list").querySelectorAll("li.card")].indexOf(card);
  let x = event.clientX, y = event.clientY, frame, tx = 0, ty = 0;
  const start = card.getBoundingClientRect();
  const grabX = x - start.left, grabY = y - start.top;
  const origin = { x, y };
  let overTray = false;
  const step = () => {
    // Cerca de los bordes, la página se desliza sola.
    if (!overTray) {
      if (y < 90) window.scrollBy(0, -10);
      else if (y > window.innerHeight - 150) window.scrollBy(0, 10);
    }
    const target = overTray ? null : document.elementFromPoint(x, y)?.closest("li.card");
    // Una tarjeta que todavía se está deslizando no cuenta: si no, rebota entre dos lugares.
    if (target && target !== card && !target.getAnimations().length) moveTo(card, target);
    // La tarjeta agarrada sigue al dedo, esté donde esté su lugar en la lista.
    const box = card.getBoundingClientRect();
    tx = x - grabX - (box.left - tx);
    ty = y - grabY - (box.top - ty);
    card.style.translate = `${tx}px ${ty}px`;
    frame = requestAnimationFrame(step);
  };
  const move = (e) => {
    x = e.clientX; y = e.clientY;
    if ($("#tray").hidden && Math.hypot(x - origin.x, y - origin.y) > 8) openTray(link, origin.x, origin.y);
    overTray = pointTray(x, y);
  };
  const end = (e) => {
    cancelAnimationFrame(frame);
    window.removeEventListener("pointermove", move);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
    card.classList.remove("dragging");
    dragging = null;
    const drawer = closeTray(e.type === "pointerup");
    if (drawer) { render(); return dropInDrawer(link, drawer); }
    const after = [...$("#list").querySelectorAll("li.card")].indexOf(card);
    if (e.type === "pointercancel" || after === before) render();
    else saveOrder(card);
  };
  window.addEventListener("pointermove", move);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
  frame = requestAnimationFrame(step);
}

function grip(link) {
  const node = button("Arrastrar para ordenar", "grip", null);
  node.className = "grip";
  node.addEventListener("pointerdown", (event) => {
    if (isFree()) startFreeDrag(event, node.closest("li"), link);
    else startDrag(event, node.closest("li"), link);
  });
  // Con teclado, las flechas mueven de a un lugar.
  node.addEventListener("keydown", (event) => {
    const step = { ArrowUp: -1, ArrowLeft: -1, ArrowDown: 1, ArrowRight: 1 }[event.key];
    if (!step) return;
    event.preventDefault();
    if (isFree()) {
      const li = node.closest("li"), horizontal = event.key === "ArrowLeft" || event.key === "ArrowRight";
      return nudge(li, link, { x: li.offsetLeft + (horizontal ? step * 24 : 0), y: li.offsetTop + (horizontal ? 0 : step * 24), z: topZ() + 1 });
    }
    const card = node.closest("li"), cards = [...$("#list").querySelectorAll("li.card")];
    const target = cards[cards.indexOf(card) + step];
    if (!target) return;
    moveTo(card, target);
    saveOrder(card).then(() => $(`li[data-id="${link.id}"] .grip`)?.focus());
  });
  return node;
}

// --- Claro u oscuro ---

function paintTheme() {
  const dark = document.documentElement.dataset.theme === "dark";
  $("#theme").replaceChildren(icon(dark ? "sun" : "moon"));
  $("#theme").title = dark ? "Usar modo claro" : "Usar modo oscuro";
  $("#theme").setAttribute("aria-label", $("#theme").title);
  $('meta[name="theme-color"]').content = dark ? "#151a16" : "#f1f4ef";
}

function chip(label, count, pressed, onclick) {
  const node = el("button", { type: "button", onclick },
    el("span", { className: "label", textContent: label }), el("span", { className: "count", textContent: count }));
  node.setAttribute("aria-pressed", String(pressed));
  return node;
}

// Las tarjetas se deslizan de donde estaban a donde quedan, y las nuevas aparecen de a poco.
const still = matchMedia("(prefers-reduced-motion: reduce)");
const EASE = "cubic-bezier(.23, 1, .32, 1)";

function animateList(change) {
  const cards = () => [...$("#list").querySelectorAll("li.card, li.front")];
  const before = new Map(cards().map((card) => [card.dataset.id, card.getBoundingClientRect()]));
  change();
  if (still.matches) return;
  for (const card of cards()) {
    if (card === dragging) continue; // esa sigue al dedo
    const old = before.get(card.dataset.id);
    const now = card.getBoundingClientRect();
    if (!now.width) continue;
    if (!old?.width) {
      card.animate([{ opacity: 0, transform: "scale(.94)" }, { opacity: 1, transform: "none" }], { duration: 250, easing: EASE });
    } else if (Math.abs(old.left - now.left) > 1 || Math.abs(old.top - now.top) > 1) {
      card.animate([{ transform: `translate(${old.left - now.left}px, ${old.top - now.top}px)` }, { transform: "none" }], { duration: 250, easing: EASE });
    }
  }
}

function render() {
  if (!dragging) animateList(draw); // no redibujar mientras se arrastra
}

// "Mis cajones" es para editarlos: crear, cambiar el nombre y eliminar. Los enlaces se ven en Inicio.
function drawShelf(all) {
  document.body.classList.remove("free", "wide");
  const count = (key) => all.filter((link) => drawerOf(link).key === key).length;
  const front = ({ key, plural: name }, ...actions) => {
    const amount = count(key);
    const slot = el("li", { className: "front" },
      el("span", { className: "handle" }),
      el("span", { className: "name", textContent: name }),
      el("span", { className: "amount", textContent: amount === 1 ? "1 enlace" : `${amount} enlaces` }),
      ...(actions.length ? [el("div", { className: "edit" }, ...actions)] : []));
    slot.dataset.id = `front:${key}`;
    return slot;
  };
  const action = (label, name, onclick, className = "") => {
    const node = el("button", { type: "button", className: `ghost ${className}`, title: label, onclick }, icon(name));
    node.setAttribute("aria-label", label);
    return node;
  };
  const items = [];
  if (status === "ready") {
    const every = drawers(links);
    const mine = every.filter((drawer) => own.includes(drawer.key));
    const automatic = every.filter((drawer) => !own.includes(drawer.key) && count(drawer.key));
    const add = el("button", { type: "button", onclick: openNewDrawer }, icon("plus"), "Nuevo cajón");
    items.push(
      el("li", { className: "shelf-note", textContent: "Acá editás tus cajones: creá uno nuevo, cambiale el nombre o eliminalo. Los enlaces los ves en Inicio." }),
      ...mine.map((drawer) => front(drawer,
        action(`Cambiar el nombre de ${drawer.plural}`, "pencil", () => openRename(drawer.key)),
        action(`Eliminar el cajón ${drawer.plural}`, "trash", () => removeDrawer(drawer.key), "danger"))),
      el("li", { className: "front new" }, add),
    );
    items.push(
      ...(auto || automatic.length ? [el("li", { className: "day" }, el("h2", { textContent: auto ? "Cajones automáticos" : "De la app" }))] : []),
      el("li", { className: "shelf-note" },
        el("p", { textContent: auto
          ? "Estos cajones se hicieron solos según el tipo de enlace, por eso no se pueden editar ni eliminar. Si no querés cajones automáticos, apagalos en Perfil."
          : automatic.length
            ? "Tenés los cajones automáticos apagados. Estos tienen enlaces que pasaste a mano. Podés prenderlos en Perfil."
            : "Tenés los cajones automáticos apagados. Podés prenderlos en Perfil." })),
      ...automatic.map((drawer) => front(drawer)),
    );
  }
  $("#list").className = "shelf";
  $("#list").style.height = "";
  $("#list").replaceChildren(...items);
  $("#empty").hidden = status === "ready";
  $("#emptyText").textContent = status === "loading" ? "Cargando tus enlaces…" : "No pudimos cargar tus enlaces. Siguen guardados";
  $("#elsewhere").hidden = status !== "failed";
  $("#elsewhere").textContent = "Reintentar";
}

// Se busca en el título, el comentario, la bajada, la dirección y el cajón.
function matches(link) {
  const text = plain([link.title || describe(link.url), link.note, link.summary, link.url, drawerOf(link).plural].join(" "));
  return plain(query).split(/\s+/).every((word) => text.includes(word));
}

function draw() {
  const all = links.filter((link) => Boolean(link.done_at) === (view === "history"));
  const inView = query ? all.filter(matches) : all;

  [...$("#menu").children].forEach((item, index) => {
    const active = item.dataset.view === view;
    if (active) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
    // La pestaña elegida usa el ícono relleno, y la burbuja de vidrio se desliza hasta ella.
    item.querySelector("svg").replaceWith(icon(active ? `${item.dataset.icon}Fill` : item.dataset.icon));
    if (active) $("#menu").style.setProperty("--tab", index);
  });
  $("#viewTitle").hidden = view === "pending";
  $("#viewNote").hidden = view !== "history";
  $("#viewTitle").textContent = view === "profile" ? "Perfil" : view === "drawers" ? "Mis cajones" : "Historial";
  const profile = view === "profile";
  $("#autoDrawers").checked = auto;
  const canSearch = (view === "pending" || view === "history") && status === "ready" && all.length > 0;
  $("#searchToggle").hidden = !canSearch;
  $("#searchToggle").setAttribute("aria-expanded", String(searching));
  $("#search").hidden = !(canSearch && searching);
  $("#profile").hidden = !profile;
  $(".toolbar").hidden = profile || view === "drawers" || status === "loading";
  $("#empty").classList.toggle("loading", status === "loading");
  $("#list").hidden = profile;
  $("#fab").hidden = profile || $("#app").hidden;
  if (profile) { document.body.classList.remove("free"); $("#empty").hidden = true; return; }

  if (view === "drawers") return drawShelf(all);

  // Los filtros salen de lo que hay guardado: un tipo aparece recién cuando tiene un link.
  // Los propios van primero y se ven aunque estén vacíos.
  const types = new Map([...own.map((name) => [name, name]),
    ...inView.map((link) => { const type = drawerOf(link); return [type.key, type.plural]; })]);
  types.delete("none"); // los que no tienen cajón quedan en "Todos"
  if (!types.has(filter)) filter = "all";
  $(".drawerbar").hidden = status !== "ready";
  const scrolled = $("#filters").scrollLeft;
  const count = (key) => key === "all" ? inView.length : inView.filter((link) => drawerOf(link).key === key).length;
  $("#filters").replaceChildren(...[["all", "Todos"], ...types].map(([key, label]) =>
    chip(label, count(key), key === filter, () => { filter = key; render(); })));
  $("#filters").scrollLeft = scrolled;

  const visible = inView.filter((link) => filter === "all" || drawerOf(link).key === filter);
  // En el celular o en el historial, el modo libre se ve como cuadrícula.
  const shown = layout !== "free" ? layout : wideScreen.matches && view === "pending" && !profile ? "free" : "grid";
  $("#list").className = shown === "free" ? "grid free" : shown;
  $("#list").style.height = "";
  document.body.classList.toggle("wide", shown !== "list");
  document.body.classList.toggle("free", shown === "free");
  for (const item of $("#layout").children) item.setAttribute("aria-pressed", String(item.dataset.layout === (layout === "free" ? shown : layout)));
  for (const item of $("#sort").children) item.setAttribute("aria-pressed", String(item.dataset.sort === sort));
  $("#sort").style.visibility = view === "pending" && shown !== "free" ? "" : "hidden";
  const canReorder = view === "pending" && shown !== "free" && sort === "mio" && visible.length > 1;
  if (!canReorder) reordering = false;
  $("#reorder").hidden = !canReorder;
  $("#reorder").setAttribute("aria-pressed", String(reordering));
  labelReorder();
  if (view === "history") {
    visible.sort((a, b) => new Date(b.done_at) - new Date(a.done_at));
    const items = [];
    let lastDay;
    for (const link of visible) {
      const day = dayName(link.done_at);
      if (day !== lastDay) items.push(el("li", { className: "day", textContent: day }));
      lastDay = day;
      items.push(card(link));
    }
    $("#list").replaceChildren(...items);
  } else if (shown === "free") {
    $("#list").replaceChildren(...visible.map(card));
    placeFree();
  } else if (sort === "cajon") {
    const items = [];
    for (const drawer of [...drawers(visible), { key: "none", plural: "Sin cajón" }]) {
      const group = visible.filter((link) => drawerOf(link).key === drawer.key).sort(byDate);
      if (group.length) items.push(el("li", { className: "day", textContent: drawer.plural }), ...group.map(card));
    }
    $("#list").replaceChildren(...items);
  } else {
    if (sort === "fecha") visible.sort(byDate);
    $("#list").replaceChildren(...visible.map(card));
  }
  $("#empty").hidden = visible.length > 0;
  $("#emptyText").textContent = status === "loading" ? "Cargando tus enlaces…"
    : status === "failed" ? "No pudimos cargar tus enlaces. Siguen guardados"
    : query ? `No encontramos nada con “${query}”`
    : filter !== "all" ? "Este cajón está vacío. Pasá enlaces desde los tres puntos"
    : view === "history" ? "Lo que marques como visto va a aparecer acá" : "Tu cajonera está vacía. Agregá tu primer enlace";
  // Si no está acá pero sí en la otra pestaña, se ofrece ir.
  const there = query ? links.filter((link) => Boolean(link.done_at) !== (view === "history") && matches(link)).length : 0;
  $("#elsewhere").hidden = !there && status !== "failed";
  $("#elsewhere").textContent = status === "failed" ? "Reintentar" : `Ver ${there} en ${view === "history" ? "Inicio" : "Historial"}`;
}

const OFFLINE = "Sin conexión: estás viendo lo último que se guardó en este dispositivo";

async function refresh() {
  try {
    const [list, names, automatic] = await Promise.all([store.list(), store.drawers().catch(() => own), store.auto().catch(() => auto)]);
    auto = automatic;
    setAutoDrawers(auto);
    links = list;
    own = names;
    setOwnDrawers(own);
  } catch (error) {
    if (status !== "ready") { status = "failed"; render(); }
    throw error;
  }
  status = "ready";
  links.sort((a, b) => sortKey(b) - sortKey(a));
  render();
  if (store.offline) return say(OFFLINE);
  if ($("#message").textContent === OFFLINE) say("");
  fillIn();
}

// --- Título, bajada e imagen (los busca server.py en la compu o la función de Vercel) ---

const fetching = new Set();
const failed = new Set(); // no se reintentan hasta volver a abrir la app
let noService = true; // portfolio: no hay servidor que busque vistas previas
let filling = false;

async function enrich(link) {
  if (fetching.has(link.id)) return;
  fetching.add(link.id);
  render();
  try {
    const token = await store.token();
    const response = await fetch("api/describe", {
      method: "POST",
      headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
      body: JSON.stringify({ url: link.url }),
    });
    if ([404, 405, 501].includes(response.status)) { noService = true; return; }
    if (!response.ok) throw new Error(`respuesta ${response.status}`);
    const { title, summary, image } = await response.json();
    const fields = { meta_at: new Date().toISOString() };
    if (title) fields.title = title;
    if (summary) fields.summary = summary;
    if (image) {
      // Se guarda una copia chica: los enlaces a imágenes de redes vencen o se bloquean.
      fields.image = await fetch(image).then((r) => r.blob()).then((blob) => shrink(blob, 640)).catch(() => "");
    }
    await store.update(link.id, fields);
    Object.assign(links.find((item) => item.id === link.id) ?? {}, fields);
  } catch {
    failed.add(link.id);
  } finally {
    fetching.delete(link.id);
    render();
  }
}

// Completa de a uno los links sin datos, por ejemplo los que llegan desde el Atajo.
async function fillIn() {
  if (filling) return;
  if (!store.demo && links.some((link) => link.meta_at === undefined)) {
    return say("Todavía no hay vistas previas: falta correr supabase/actualizar.sql en Supabase");
  }
  filling = true;
  let next;
  while (!noService && (next = links.find((link) => !link.meta_at && !failed.has(link.id) && !fetching.has(link.id)))) {
    await enrich(next);
  }
  filling = false;
}

// --- Hoja para agregar un link, editar su comentario o cambiarlo de cajón ---

const sheet = $("#sheet");

let closing = null;
function closeSheet() {
  if (!sheet.open || closing) return;
  if (still.matches) return sheet.close();
  closing = sheet.animate([{ transform: "none", opacity: 1 }, { transform: "translateY(100%)", opacity: 0 }],
    { duration: 200, easing: "cubic-bezier(.32, .72, 0, 1)", fill: "forwards" });
  closing.onfinish = endClosing;
}
// Termina el cierre ya: también cuando hay que volver a abrir la hoja enseguida.
function endClosing() {
  if (!closing) return;
  const animation = closing;
  closing = null;
  sheet.close();
  animation.cancel();
}
sheet.addEventListener("cancel", (event) => { event.preventDefault(); closeSheet(); }); // Escape

function sheetError(text) {
  $("#sheetError").textContent = text;
  $("#sheetError").hidden = !text;
  const input = $("#add").url;
  // En el paso de agregar, el error va pegado al campo.
  if (!$("#add").hidden) input.after($("#sheetError"));
  else sheet.append($("#sheetError"));
  input.setAttribute("aria-invalid", String(Boolean(text) && !$("#add").hidden));
}

function showStep(step, title) {
  endClosing();
  $("#add").hidden = step !== "add";
  $("#comment").hidden = step !== "comment";
  $("#drawers").hidden = step !== "drawers";
  $("#newDrawer").hidden = step !== "newDrawer";
  $("#sheetTitle").textContent = title;
  sheetError("");
}

function openAdd() {
  $("#add").reset();
  showStep("add", "Guardar un enlace");
  sheet.showModal();
}

function openComment(link) {
  document.querySelectorAll(".menu[open]").forEach((node) => { node.open = false; });
  editing = link;
  $("#comment").note.value = link.note ?? "";
  showStep("comment", "Comentario");
  $("#commentUrl").textContent = describe(link.url);
  sheet.showModal();
}

// Mover un link a otro cajón, o a uno nuevo.
function openDrawers(link) {
  document.querySelectorAll(".menu[open]").forEach((node) => { node.open = false; });
  const all = drawers(links);
  const current = drawerOf(link).key;
  const option = (drawer) => {
    const node = el("button", { type: "button", onclick: () => moveToDrawer(link, drawer) }, icon(drawer.icon), drawer.plural);
    node.setAttribute("aria-pressed", String(drawer.key === current));
    return node;
  };
  const builtIn = new Set(DRAWER_GROUPS.flatMap(([, keys]) => keys));
  const tuyos = ["Tuyos", all.filter((drawer) => !builtIn.has(drawer.key))];
  // Apagados los automáticos, solo se ofrecen los propios (y dejarlo suelto).
  const groups = auto
    ? [tuyos, ...DRAWER_GROUPS.map(([name, keys]) => [name, keys.map((key) => all.find((drawer) => drawer.key === key))])]
    : [tuyos, ["Sin cajón", [{ key: "none", plural: "Sin cajón", icon: "link" }]]];
  const name = el("input", { placeholder: "Nombre del cajón nuevo", maxLength: 30, autocomplete: "off" });
  name.setAttribute("aria-label", "Nombre del cajón nuevo");
  const create = el("form", {}, name, el("button", { className: "ghost", textContent: "Crear" }));
  create.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = name.value.trim();
    if (!text) return name.focus();
    // Si ya hay uno con ese nombre, se usa ese.
    const same = all.find((drawer) => plain(drawer.plural) === plain(text)) ?? builtIn(text);
    run(async () => {
      if (!same) await saveDrawers((names) => [...names, text]);
      moveToDrawer(link, same ?? { key: text, plural: text });
    }, sheetError);
  });
  $("#drawers").replaceChildren(
    ...groups.filter(([, items]) => items.length).flatMap(([title, items]) =>
      [el("h3", { textContent: title }), el("div", { className: "group" }, ...items.map(option))]),
    el("h3", { textContent: "Nuevo" }), create);
  showStep("drawers", "Cambiar de cajón");
  sheet.showModal();
}

function moveToDrawer(link, drawer) {
  run(async () => {
    if (!store.demo && link.drawer === undefined) return sheetError("Todavía no se puede: falta correr supabase/actualizar.sql en Supabase");
    // Si es el cajón que le toca solo, no hace falta guardar una elección.
    await store.update(link.id, { drawer: drawer.key === drawerOf({ ...link, drawer: "" }).key ? "" : drawer.key });
    closeSheet();
    await refresh();
    toast(`Listo, ahora está en ${drawer.plural}`);
  }, sheetError);
}

// El buscador se abre con la lupa y al cerrarlo se borra lo escrito.
function setSearch(open) {
  searching = open;
  if (!open) clearSearch();
  render();
  // Dentro del mismo toque: si no, el iPhone no abre el teclado.
  if (open) $("#search").focus();
}
$("#searchToggle").append(icon("search"));
$("#searchToggle").title = "Buscar";
$("#searchToggle").setAttribute("aria-label", "Buscar en tus enlaces");
$("#searchToggle").addEventListener("click", () => setSearch(!searching));
$("#search").addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  event.preventDefault();
  setSearch(false);
  $("#searchToggle").focus();
});

$("#autoDrawers").addEventListener("change", (event) => {
  const on = event.target.checked;
  run(async () => {
    try { await store.saveAuto(on); }
    catch (error) { event.target.checked = auto; throw error; }
    auto = on;
    setAutoDrawers(on);
    filter = "all";
    render();
    toast(on ? "Cajones automáticos prendidos" : "Cajones automáticos apagados");
  });
});

$("#addDrawer").append(icon("plus"));
$("#addDrawer").title = "Crear un cajón";
$("#addDrawer").setAttribute("aria-label", "Crear un cajón");
$("#addDrawer").addEventListener("click", openNewDrawer);

function clearSearch() {
  searching = false;
  query = "";
  $("#search").value = "";
}

// El enlace ya estaba: en vez de repetirlo, se muestra dónde quedó.
let flashTimer;
function reveal(link) {
  closeSheet();
  view = link.done_at ? "history" : "pending";
  filter = "all";
  clearSearch();
  flashing = link.id;
  render();
  $(`li[data-id="${link.id}"]`)?.scrollIntoView({ block: "center" });
  toast(link.done_at ? "Ya lo tenías: está en Historial" : "Ya lo tenías guardado");
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { flashing = null; render(); }, 2500);
}

// --- Cajones propios ---

// Parte de la lista guardada, para no pisar lo creado desde otro dispositivo.
async function saveDrawers(change) {
  const names = change(await store.drawers());
  await store.saveDrawers(names);
  own = names;
  setOwnDrawers(own);
}

function openNewDrawer() {
  renaming = null;
  $("#newDrawer").reset();
  $("#newDrawer button").textContent = "Crear cajón";
  showStep("newDrawer", "Nuevo cajón");
  sheet.showModal();
  $("#newDrawer").drawer.focus();
}

function openRename(name) {
  openNewDrawer();
  renaming = name;
  $("#newDrawer").drawer.value = name;
  $("#newDrawer button").textContent = "Guardar nombre";
  $("#sheetTitle").textContent = "Cambiar nombre";
}

// Los enlaces que estaban en el cajón se quedan en él con el nombre nuevo.
async function renameDrawer(before, after) {
  const inside = links.filter((link) => drawerOf(link).key === before);
  await saveDrawers((names) => names.map((name) => (name === before ? after : name)));
  for (const link of inside) await store.update(link.id, { drawer: after });
}

$("#newDrawer").addEventListener("submit", (event) => {
  event.preventDefault();
  const name = event.target.drawer.value.trim();
  if (!name) return sheetError("Ponele un nombre al cajón");
  if (["all", "cajones", "todos", "sin cajon"].includes(plain(name)) || (auto && builtIn(name))) return sheetError("Ese cajón ya existe y se llena solo. Probá con otro nombre");
  const same = own.find((item) => item !== renaming && plain(item) === plain(name));
  if (renaming && same) return sheetError("Ya tenés un cajón con ese nombre");
  run(async () => {
    if (renaming && name !== renaming) await renameDrawer(renaming, name);
    else if (!renaming && !same) await saveDrawers((names) => [...names, name]);
    if (view !== "drawers") filter = same ?? name;
    closeSheet();
    if (renaming) await refresh();
    else render();
    toast(renaming ? "Nombre cambiado" : same ? "Ese cajón ya lo tenías" : `Creaste el cajón “${name}”`);
  }, sheetError);
});

const removeDrawer = (name) => run(async () => {
  if (!confirm(`¿Eliminar el cajón “${name}”? Los enlaces no se borran: ${auto ? "vuelven al cajón que les toca solos" : "quedan sin cajón"}.`)) return;
  for (const link of links.filter((item) => item.drawer === name)) await store.update(link.id, { drawer: "" });
  await saveDrawers((names) => names.filter((item) => item !== name));
  if (filter === name) filter = "all";
  await refresh();
});

let saving = false;
async function save(text) {
  const url = extractUrl(text);
  if (!url) return sheetError("Eso no parece un enlace. Revisá que esté completo");
  const same = links.find((link) => linkKey(link.url) === linkKey(url));
  if (same) return reveal(same);
  if (saving) return;
  saving = true;
  await run(async () => {
    await store.add({ url });
    view = "pending";
    filter = "all";
    clearSearch();
    closeSheet();
    await refresh();
    toast("¡Enlace guardado!");
  }, sheetError);
  saving = false;
}

for (const item of $("#menu").children) {
  item.prepend(icon(item.dataset.icon));
  item.addEventListener("click", () => {
    view = item.dataset.view;
    filter = "all";
    reordering = false;
    clearSearch();
    render();
    window.scrollTo(0, 0);
  });
}
for (const item of $("#sort").children) {
  item.addEventListener("click", () => {
    sort = item.dataset.sort;
    localStorage.setItem("guardado-orden", sort);
    render();
  });
}
$("#search").addEventListener("input", (event) => {
  query = event.target.value.trim();
  if (!dragging) draw(); // escribiendo, el resultado va al instante
});
// "Buscar" en el teclado lo esconde, para ver los resultados.
$("#search").addEventListener("keydown", (event) => { if (event.key === "Enter") event.target.blur(); });
$("#elsewhere").addEventListener("click", () => {
  if (status === "failed") { status = "loading"; render(); return run(refresh); }
  view = view === "history" ? "pending" : "history";
  filter = "all";
  render();
});
$("#reorder").append(icon("grip"));
$("#reorder").addEventListener("click", () => {
  reordering = !reordering;
  render();
  toast(reordering ? "Arrastrá desde los puntos para ordenar" : "Orden guardado");
});
function labelReorder() {
  const label = reordering ? "Terminar de ordenar" : "Ordenar a mano";
  $("#reorder").title = label;
  $("#reorder").setAttribute("aria-label", label);
}
wideScreen.addEventListener("change", () => render());
window.addEventListener("resize", () => { if (isFree() && !dragging) render(); });
for (const item of $("#layout").children) {
  item.append(icon(item.dataset.layout));
  item.addEventListener("click", () => {
    layout = item.dataset.layout;
    localStorage.setItem("guardado-vista", layout);
    render();
    if (layout === "free" && isFree()) toast("Modo libre: arrastrá cada tarjeta adonde quieras");
  });
}
$("#theme").addEventListener("click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("guardado-tema", theme);
  paintTheme();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", (event) => {
  if (localStorage.getItem("guardado-tema")) return;
  document.documentElement.dataset.theme = event.matches ? "dark" : "light";
  paintTheme();
});
paintTheme();
$("#fab").addEventListener("click", openAdd);
// Con el mouse encima del ícono, se anima; al salir termina la vuelta que venía haciendo.
for (const logo of document.querySelectorAll(".box-icon.hoverable")) {
  logo.addEventListener("pointerenter", (event) => { if (event.pointerType === "mouse") logo.classList.add("play"); });
  logo.addEventListener("animationiteration", () => { if (!logo.matches(":hover")) logo.classList.remove("play"); });
}
$("#close").addEventListener("click", () => closeSheet());
// Tocar fuera de la hoja la cierra.
sheet.addEventListener("click", (event) => { if (event.target === sheet) closeSheet(); });

$("#paste").addEventListener("click", async () => {
  try {
    const text = await navigator.clipboard.readText();
    $("#add").url.value = text;
    await save(text);
  } catch {
    $("#add").url.focus();
    sheetError("No pudimos leer el portapapeles. Pegá el enlace en el campo");
  }
});

$("#add").addEventListener("submit", (event) => {
  event.preventDefault();
  save(event.target.url.value);
});

$("#comment").addEventListener("submit", (event) => {
  event.preventDefault();
  const note = event.target.note.value.trim();
  run(async () => {
    await store.update(editing.id, { note });
    closeSheet();
    await refresh();
  }, sheetError);
});

// --- Preview elegido a mano ---

let previewLink = null;

function pickPreview(link) {
  previewLink = link;
  document.querySelectorAll(".menu[open]").forEach((node) => { node.open = false; });
  $("#previewFile").value = "";
  $("#previewFile").click();
}

// Achica la foto antes de guardarla, para que no ocupe de más.
async function shrink(file, max = 800) {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, max / Math.max(bitmap.width, bitmap.height));
  const canvas = el("canvas", { width: Math.round(bitmap.width * scale), height: Math.round(bitmap.height * scale) });
  const context = canvas.getContext("2d");
  context.fillStyle = "#fff";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.75);
}

$("#previewFile").addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (!file) return;
  run(async () => {
    await store.update(previewLink.id, { preview: await shrink(file) });
    await refresh();
  });
});

// El menú se cierra al tocar afuera o con Escape.
document.addEventListener("click", (event) => {
  document.querySelectorAll(".menu[open]").forEach((node) => { if (!node.contains(event.target)) node.open = false; });
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") document.querySelectorAll(".menu[open]").forEach((node) => { node.open = false; });
});

// --- Sesión ---

async function show() {
  const loggedIn = await store.isLoggedIn();
  $("#login").hidden = loggedIn;
  document.body.classList.toggle("auth", !loggedIn);
  $("#app").hidden = !loggedIn;
  $("#fab").hidden = !loggedIn;
  $("#menu").hidden = !loggedIn;
  if (!loggedIn) { clearSearch(); $("#searchToggle").hidden = true; }
  $("#logout").hidden = !loggedIn || store.demo;
  $("#shortcut").hidden = store.demo;
  if (!loggedIn) view = "pending";
  else $("#account").textContent = (await store.email()) || "Modo de prueba: sin cuenta";
  if (!loggedIn) { status = "loading"; return; }
  render(); // muestra "Cargando…" mientras llega la lista
  await run(refresh);
}

function loginError(text) {
  $("#loginError").textContent = text;
  $("#loginError").hidden = !text;
}

$("#login").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.target;
  const email = form.email.value.trim();
  if (!email) { loginError("Escribí tu email"); return form.email.focus(); }
  if (!form.email.validity.valid) { loginError("Revisá el email: parece incompleto"); return form.email.focus(); }
  if (!form.password.value) { loginError("Escribí tu contraseña"); return form.password.focus(); }
  loginError("");
  $("#enter").disabled = true;
  $("#enter").textContent = "Ingresando…";
  try {
    await store.login(email, form.password.value);
    form.reset();
    await show();
  } catch (error) {
    console.error(error);
    loginError(/invalid login/i.test(error.message)
      ? "El email o la contraseña no coinciden. Revisalos y probá de nuevo"
      : "No pudimos conectarnos. Revisá tu internet y probá de nuevo");
  } finally {
    $("#enter").disabled = false;
    $("#enter").textContent = "Iniciar sesión";
  }
});

$("#reveal").addEventListener("click", () => {
  const show = $("#password").type === "password";
  $("#password").type = show ? "text" : "password";
  $("#reveal").textContent = show ? "Ocultar" : "Mostrar";
  $("#reveal").setAttribute("aria-pressed", String(show));
});

const copy = (text, done) => run(async () => { await navigator.clipboard.writeText(text); toast(done); });
$("#copyUrl").addEventListener("click", () => copy(`${SUPABASE_URL}/rest/v1/rpc/save_link`, "Dirección copiada"));
$("#copyKey").addEventListener("click", () => copy(SUPABASE_ANON_KEY, "Apikey copiada"));

// Al bajar, el botón de agregar se corre para no tapar; al subir vuelve.
let lastScroll = 0;
window.addEventListener("scroll", () => {
  const now = window.scrollY;
  if (Math.abs(now - lastScroll) < 8) return;
  $("#fab").classList.toggle("tucked", now > lastScroll && now > 80);
  lastScroll = now;
}, { passive: true });

$("#logout").addEventListener("click", () => run(async () => { await store.logout(); await show(); }));
$("#copyToken").addEventListener("click", () => run(async () => {
  await navigator.clipboard.writeText(await store.shortcutToken());
  toast("Clave copiada");
}));

// Al volver a la app, traer lo que se guardó desde el otro dispositivo.
document.addEventListener("visibilitychange", () => {
  if (!document.hidden && store && !$("#app").hidden) run(refresh);
});

window.addEventListener("online", () => { if (store && !$("#app").hidden) run(refresh); });
window.addEventListener("offline", () => { if (store && !$("#app").hidden) run(refresh); });

// La primera vez, el service worker todavía no vio pasar los archivos: se guardan a mano.
async function keepForOffline() {
  if (!("caches" in window)) return;
  const cache = await caches.open("guardado-v1");
  const ours = /^https:\/\/(cdn\.jsdelivr\.net|fonts\.(googleapis|gstatic)\.com)\//;
  const used = performance.getEntriesByType("resource").map((entry) => entry.name)
    .filter((url) => ours.test(url) || (url.startsWith(location.origin) && !url.includes("/api/")));
  await Promise.allSettled([location.href, ...used].map((url) => cache.add(url)));
}

run(async () => {
  store = await createStore();
  $("#demo").hidden = !store.demo;
  await show();
  keepForOffline().catch(console.error);
});

// Sin service worker en la versión del portfolio: siempre se ve la última publicada.

// Portfolio: las dos pantallas de la demo comparten navegador; cuando una guarda, la otra se actualiza.
addEventListener("storage", (event) => { if (event.key?.startsWith("guardado-")) run(refresh); });
