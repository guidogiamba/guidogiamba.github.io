// Enlaces de ejemplo para la primera visita. No son datos reales de nadie.
if (!localStorage.getItem("guardado-links")) {
  const ago = (hours) => new Date(Date.now() - hours * 3600e3).toISOString();
  const link = (id, hours, url, title, summary, extra = {}) => ({
    id, url, title, summary, note: "", preview: "", image: "", done_at: null, position: null,
    drawer: "", spot: null, meta_at: ago(hours), created_at: ago(hours), ...extra,
  });
  localStorage.setItem("guardado-links", JSON.stringify([
    link("ej-1", 2, "https://www.youtube.com/watch?v=aqz-KE-bpKQ", "Big Buck Bunny", "Corto animado de Blender para mirar más tarde."),
    link("ej-2", 5, "https://www.nngroup.com/articles/ten-usability-heuristics/", "10 heurísticas de usabilidad", "El clásico de Nielsen para revisar una interfaz.", { note: "Releer antes de la próxima auditoría" }),
    link("ej-3", 26, "https://github.com/mdn/content", "mdn/content", "El repositorio con la documentación de MDN."),
    link("ej-4", 30, "https://www.google.com/maps/place/Teatro+Col%C3%B3n", "Teatro Colón", "Para la visita guiada."),
    link("ej-5", 75, "https://es.wikipedia.org/wiki/Arquitectura_de_la_informaci%C3%B3n", "Arquitectura de la información", "Una introducción al tema."),
    link("ej-6", 120, "https://www.gov.uk/guidance/content-design", "Content design en GOV.UK", "La guía de diseño de contenido del gobierno británico.", { done_at: ago(50) }),
  ]));
}
