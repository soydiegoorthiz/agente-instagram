import json, math, re, sys
from datetime import date
from pathlib import Path

D = Path(sys.argv[1])
OUT = Path(sys.argv[2])
HOY = date(2026, 11, 16)

# --- base de Google Maps ---
base = {}
for f in ["base_1.txt", "base_2.txt", "base_3.txt"]:
    for line in (D / f).read_text(encoding="utf-8").splitlines():
        p = line.split("|")
        if len(p) < 7 or not p[0].startswith("b"):
            continue
        bid, cat, nom, est, res, tipo, tel = p[:7]
        base[bid] = {"id": bid, "cat": cat, "nombre": nom.strip(), "estrellas": est.replace(",", ".") or "",
                     "resenas": int(res or 0), "tipo": tipo.strip(), "tel": tel.strip()}

# --- actividad de Instagram verificada ---
ig = {}
for line in (D / "ig_act.txt").read_text(encoding="utf-8").splitlines()[1:]:
    p = line.split("|")
    if len(p) < 6:
        continue
    bid, u, pub, seg, rl, ult = p[:6]
    ig[bid] = {"u": u, "pub": int(pub or 0), "seg": int(seg or 0), "reels": rl, "ult": ult}

# --- datos propios (listas manuales) en extras.json de la carpeta de datos ---
X = json.loads((D / "extras.json").read_text(encoding="utf-8")) if (D / "extras.json").exists() else {}
SIN_PERFIL = X.get("sin_perfil", [])
POR_CONFIRMAR = X.get("por_confirmar", {})
ig.update(X.get("ig_extra", {}))
extras = [tuple(e) for e in X.get("extras", [])]
MSG_CUSTOM = X.get("msg_custom", {})
for pid, cat, nom, u, pub, seg, rl, ult in extras:
    base[pid] = {"id": pid, "cat": cat, "nombre": nom, "estrellas": "", "resenas": 0, "tipo": cat, "tel": ""}
    ig[pid] = {"u": u, "pub": pub, "seg": seg, "reels": rl, "ult": ult}

CADENAS = re.compile(X.get("cadenas") or r"(?!x)x", re.I)
MOTO = re.compile(r"moto|biker|yamaha|honda|akt|auteco|hero|suzuki|lujos", re.I)

HOOK = {
 "Autolavados y talleres": "un antes y después de un carro bien lavado es de los videos que más se comparten",
 "Bares y discotecas": "un reel del ambiente del fin de semana es lo que hace que la gente decida a dónde salir",
 "Belleza y barbería": "las transformaciones en video (antes y después) son lo que más atrae clientes nuevos",
 "Cafés y panaderías": "un video del pan saliendo del horno o de un postre bien grabado antoja a cualquiera",
 "Comidas rápidas": "un buen video de la comida, con el queso derretido y el producto real, es lo que más pedidos genera",
 "Restaurantes": "un buen video de los platos y la parrilla es lo que hoy llena las mesas",
 "Concesionarios": "los videos de entregas y las reseñas cortas de motos y carros generan mucha confianza para comprar",
 "Educación y academias": "mostrar en video cómo son las clases y los alumnos que aprueban genera nuevas matrículas",
 "Estética y spa": "los procesos y resultados en video generan confianza y llenan la agenda",
 "Eventos y regalos": "las sorpresas y montajes en video se comparten muchísimo, sobre todo en temporada",
 "Ferreterías y materiales": "videos cortos de productos, usos y obras de clientes los posicionan como la ferretería de referencia",
 "Ganadería y agro": "el contenido del campo llanero en video conecta muy bien con ganaderos y finqueros",
 "Gimnasios": "las transformaciones y el ambiente de entrenamiento en video atraen nuevos inscritos",
 "Hogar y muebles": "mostrar los muebles en espacios reales en video ayuda a vender mucho más",
 "Hoteles y turismo": "un recorrido en video de habitaciones y planes es lo que hoy decide una reserva",
 "Inmobiliaria y construcción": "los recorridos en video de proyectos e inmuebles venden mucho más que las fotos",
 "Lujo y joyería": "las joyas y fragancias lucen mucho más en video, con buena luz y detalle",
 "Petróleo y energía": "una presencia digital profesional muestra solidez ante clientes, contratistas y operadoras",
 "Repuestos y carros": "los videos de instalación, productos y clientes satisfechos generan confianza y ventas",
 "Repuestos y motos": "los videos de motos, repuestos e instalaciones conectan muy bien con la comunidad motera",
 "Ropa y calzado": "probarse los productos en video y mostrar novedades es lo que más vende hoy",
 "Salud y odontología": "el contenido educativo y los testimonios en video generan confianza para agendar citas",
 "Servicios profesionales": "videos cortos resolviendo dudas frecuentes los posicionan como expertos y atraen clientes",
 "Supermercados y licoreras": "las promociones y el ambiente en video aumentan los pedidos, sobre todo en temporada",
 "Tecnología": "los unboxings y reseñas cortas de productos son de los formatos que más venden",
 "Transporte": "una presencia digital seria muestra flota, seguridad y cumplimiento a las empresas contratantes",
 "Variedades y miscelánea": "los videos de \"lo que me alcanza con poca plata\" y las novedades con personas son de los que más se viralizan",
 "Veterinarias": "los videos de mascotas atendidas y los consejos de cuidado generan mucha cercanía",
}
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

def fmt_n(n):
    return f"{n:,}".replace(",", ".")

def wa(tel):
    d = re.sub(r"\D", "", tel)
    if len(d) == 10 and d.startswith("3"):
        return "57" + d
    return ""

out = []
for bid, b in base.items():
    g = ig.get(bid)
    estado_ig, dias = "sin verificar", None
    if g:
        if g["ult"]:
            y, m, dd = map(int, g["ult"].split("-"))
            dias = (HOY - date(y, m, dd)).days
        if not g["ult"] or g["pub"] == 0:
            estado_ig = "vacío"
        elif dias <= 45:
            estado_ig = "activo"
        elif dias <= 180:
            estado_ig = "poco activo"
        else:
            estado_ig = "inactivo"
    elif bid in SIN_PERFIL:
        estado_ig = "sin perfil"
    elif bid in POR_CONFIRMAR:
        estado_ig = "por confirmar"
    b["ig"] = (g or {}).get("u") or POR_CONFIRMAR.get(bid, "")
    b["igSeg"] = (g or {}).get("seg")
    b["igPub"] = (g or {}).get("pub")
    b["igReels"] = (g or {}).get("reels", "")
    b["igUlt"] = (g or {}).get("ult", "")
    b["igDias"] = dias
    b["igEstado"] = estado_ig
    b["wa"] = wa(b["tel"])

    # canal
    if estado_ig in ("activo", "poco activo"):
        canal = "Instagram"
    elif b["wa"]:
        canal = "WhatsApp"
    elif b["ig"]:
        canal = "Instagram"
    elif b["tel"]:
        canal = "Llamada"
    else:
        canal = "Visita"
    b["canal"] = canal

    # prioridad
    r = b["resenas"]
    score = math.log10(r + 1) * 2
    seg = b["igSeg"] or 0
    nota = ""
    if estado_ig in ("inactivo", "vacío", "sin perfil"):
        score += 2.2
    elif estado_ig == "poco activo":
        score += 1.6
    elif estado_ig == "activo":
        rl = b["igReels"].split("/")
        pocos_videos = len(rl) == 2 and rl[1] not in ("0", "") and int(rl[0]) < int(rl[1]) / 2
        if seg < 1500:
            score += 1.6
        elif pocos_videos:
            score += 1.0
        if seg >= 10000 and not pocos_videos:
            score -= 2.5
            nota = "Ya tiene buen manejo de redes"
    elif estado_ig == "sin verificar":
        score += 1.0
    if bid.startswith("p"):
        score += 2.5
    if MOTO.search(b["nombre"] + " " + b["cat"]):
        score += 0.8
    if canal == "Visita":
        score -= 1.5
    if CADENAS.search(b["nombre"]):
        score -= 4
        nota = "Cadena o empresa grande: las decisiones suelen tomarse fuera de Yopal"
    b["score"] = round(score, 2)
    b["prioridad"] = "Alta" if score >= 5.2 else ("Media" if score >= 3.2 else "Baja")
    b["nota"] = nota

    # diagnóstico
    if estado_ig == "activo":
        if seg < 1500:
            diag = f"Publican en Instagram, pero el alcance es bajo ({fmt_n(seg)} seguidores)."
        elif b["igReels"] and "/" in b["igReels"] and int(b["igReels"].split("/")[0]) < 6:
            diag = f"Buena comunidad ({fmt_n(seg)} seguidores) pero usan poco video ({b['igReels']} de sus últimas publicaciones son reels)."
        else:
            diag = f"Cuenta activa con {fmt_n(seg)} seguidores; se puede mejorar calidad y constancia de los videos."
    elif estado_ig == "poco activo":
        m = MESES[int(b["igUlt"][5:7]) - 1]
        diag = f"Instagram poco activo: última publicación en {m} ({dias} días)."
    elif estado_ig == "inactivo":
        y, mo = b["igUlt"][:4], MESES[int(b["igUlt"][5:7]) - 1]
        diag = f"Instagram abandonado: última publicación en {mo} de {y}."
    elif estado_ig == "vacío":
        diag = "Tiene un perfil de Instagram creado pero sin publicaciones."
    elif estado_ig == "sin perfil":
        diag = "No se encontró un perfil de Instagram del negocio."
    elif estado_ig == "por confirmar":
        diag = f"Posible Instagram @{b['ig']} (confirmar que sea el mismo negocio)."
    else:
        diag = "Instagram sin verificar; revisar antes de contactar."
    if estado_ig in ("inactivo", "poco activo") and (b["igPub"] or 0) >= 400:
        diag += " Tiene muchas publicaciones: confirma la fecha, puede tener publicaciones antiguas fijadas."
    b["diagnostico"] = diag

    # mensaje
    hook = HOOK.get(b["cat"], "el video es hoy lo que más clientes atrae en redes")
    rep = ""
    if r >= 20 and b["estrellas"]:
        rep = f"Vi que tienen {b['estrellas']} estrellas y {fmt_n(r)} reseñas en Google, se nota que los clientes los quieren. "
    if estado_ig == "activo" and seg < 1500:
        sit = f"También vi que publican en Instagram, pero el alcance todavía es bajo ({fmt_n(seg)} seguidores) y con una buena estrategia de video eso puede crecer mucho. "
    elif estado_ig == "activo":
        sit = f"Vi su Instagram (@{b['ig']}) y tienen una buena comunidad; con más videos bien hechos pueden llegar a mucha más gente de Yopal. "
    elif estado_ig == "poco activo":
        sit = f"Noté que su Instagram (@{b['ig']}) lleva un tiempo sin publicaciones nuevas. "
    elif estado_ig == "inactivo":
        sit = f"Noté que su Instagram (@{b['ig']}) no se actualiza hace bastante tiempo. "
    elif estado_ig == "vacío":
        sit = "Vi que crearon su cuenta de Instagram pero todavía no tiene publicaciones; es el mejor momento para arrancar bien. "
    elif estado_ig == "sin perfil":
        sit = "No encontré una cuenta de Instagram del negocio, y hoy es donde muchos clientes de Yopal buscan antes de comprar. "
    else:
        sit = "Esa reputación todavía no se ve reflejada en redes sociales. " if rep else ""
    oferta = ("Quiero hacerles un video de prueba totalmente gratis y sin compromiso. Solo necesito que me cuenten más o menos "
              "cómo se lo imaginan y, si quieren que aparezca alguien, que me pongan a disposición a una persona de su equipo o una modelo. "
              "Si les gusta el resultado, podemos llegar a un acuerdo para manejarles las redes sociales. ¿Les interesa?")
    intro = "Soy Diego Orthiz (@soydiegoorthiz), community manager y creador de contenido aquí en Yopal; mis reels han pasado las 170 mil visualizaciones."
    cuerpo = f"{rep}{sit}En su caso, {hook}."
    if canal == "WhatsApp" or canal == "Llamada":
        msg = f"Hola, buen día. ¿Hablo con {b['nombre']}? {intro}\n\n{cuerpo}\n\n{oferta}"
    else:
        msg = f"¡Hola, equipo de {b['nombre']}! {intro}\n\n{cuerpo}\n\n{oferta}"
    b["mensaje"] = MSG_CUSTOM.get(b["id"], msg)
    out.append(b)

out.sort(key=lambda x: (-x["score"]))
for i, b in enumerate(out):
    b["rank"] = i + 1
    b["semana"] = i < 60 and b["prioridad"] == "Alta"

OUT.write_text(json.dumps({"generado": "2026-11-16", "negocios": out}, ensure_ascii=False), encoding="utf-8")
from collections import Counter
print(len(out), Counter(b["prioridad"] for b in out), Counter(b["canal"] for b in out), Counter(b["igEstado"] for b in out))
print([ (b["nombre"], b["prioridad"], b["canal"], b["igEstado"]) for b in out[:12]])
