"""Calendario de las 30 frases: día, fecha, imagen, título, copy, hashtags y audio.
Uso: python plan.py  -> escribe plan.json y mensajes/diaNN.txt
"""
import json
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).parent
INICIO = date(2026, 11, 26)
DIAS = "lunes martes miércoles jueves viernes sábado domingo".split()
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
HORA_IG = "3:00 p. m."
HORA_FB = "3:00 p. m."
HORA_TT = "6:00 p. m."

# Máximo 5 hashtags (límite de Instagram y TikTok)
BASE = "#moteros #motoscolombia #yopal"
AUD = {
    "pareja": "Algo Tú – Shakira & Beéle",
    "pareja2": "Coqueta – Fuerza Regida & Grupo Frontera",
    "humor": "MAL ANDREA – Bracko Baby & Jose Casadiego",
    "fe": "Ni Tengo Ni Necesito – Yeison Jiménez",
    "motiv": "La Llamada – Yeison Jiménez",
}

# (título, copy, hashtags extra, audio)
P = [
 ("¿Tu pareja sí se monta sin preguntar? 🏍️", "Etiqueta a esa persona que te dice \"¿a qué hora salimos?\" 👇❤️", "#parejamotera #amorenmoto", "pareja"),
 ("Moteros y la plata extra 🤡", "¿A quién más le pasa? Confiesa qué fue lo último que le compraste a la moto 👇😂", "#humormotero #memesmoteros", "humor"),
 ("La moto primero, yo después 🥲", "Etiqueta al que tiene la moto más arreglada que él mismo 😂👇", "#humormotero #vidabiker", "humor"),
 ("¿Tú le prestarías la moto a alguien? 🙅‍♂️", "Comenta SÍ o NO y sé sincero 👇😂", "#humormotero #memesmoteros", "humor"),
 ("Así se mira una moto bonita 👀", "Etiqueta a quien te mira así 👇🏍️", "#parejamotera #humormotero", "pareja2"),
 ("Dios en cada curva 🙏", "Escribe \"Amén\" si Dios también ha sido tu copiloto 🙏🏍️", "#fesobreruedas #diosesmiguia", "fe"),
 ("La bendición de mamá ❤️", "Etiqueta a tu mamá o compártele esto 🙏❤️", "#mamamotera #familia", "fe"),
 ("Cuota a cuota 💪", "Comenta qué moto estás buscando o con cuál empezaste 👇", "#motivacion #sueñosenmoto", "motiv"),
 ("El casco y el amor no se llevan 🤣", "Etiqueta a tu parcero o pareja de ruta que nunca te escucha 😂👇", "#humormotero #parejamotera", "humor"),
 ("Las dos estaciones de Yopal ☀️🌧️", "Los que ruedan en Casanare me entienden 😂 ¿Sol o aguacero hoy?", "#humormotero #llanero", "humor"),
 ("Plata invertida 💸", "Etiqueta al que siempre dice \"no tengo plata\" pero la moto está nueva 😂", "#humormotero #memesmoteros", "humor"),
 ("Rodar para olvidar 🛣️", "¿Qué ruta te despeja la mente? Te leo 👇", "#rodada #terapiaenmoto", "motiv"),
 ("Gasolina = felicidad ⛽", "Comenta ⛽ si estás de acuerdo 😌", "#humormotero #vidabiker", "humor"),
 ("Conversaciones a 60 km/h 🙏", "Escribe \"Amén\" si también hablas con Dios rodando 🙏", "#fesobreruedas #rodada", "fe"),
 ("Amor de motero ❤️", "Etiqueta a quien te dice \"agárrate fuerte\" ❤️👇", "#parejamotera #amorenmoto", "pareja"),
 ("Que te quieran con casco 😅", "Etiqueta a quien te quiere así, con olor a gasolina y todo 😂❤️", "#parejamotera #amorenmoto", "pareja2"),
 ("Domingo perfecto en el llano 🌅", "¿Cuál es tu plan perfecto de domingo en moto? 👇", "#rodada #llanero", "motiv"),
 ("Rodar sin destino 🏍️", "Comenta 🏍️ si eres de los que salen sin rumbo", "#rodada #vidabiker", "motiv"),
 ("\"¿Y la moto pa' qué?\" 🤡", "Etiqueta al que siempre te hace esa pregunta 😂👇", "#humormotero #memesmoteros", "humor"),
 ("Parcera de ruta 💪", "Etiqueta a tu parcera o parcero de ruta 👇🤝", "#parejamotera #rodada", "pareja"),
 ("Acelerar, pero con cabeza 🧠", "¿Qué te ha enseñado la moto? Te leo 👇", "#motivacion #ruedaconcabeza", "motiv"),
 ("Mi novia celosa de la moto 🤣", "Etiqueta a tu pareja celosa de la moto 😂👇", "#humormotero #parejamotera", "humor"),
 ("Amistades en kilómetros 🤝", "Etiqueta a ese parcero de mil rodadas 🤝🏍️", "#hermandadbiker #rodada", "motiv"),
 ("Un par de horas de paz 🎧", "¿A ti también te pasa? Comenta 🏍️", "#terapiaenmoto #vidabiker", "fe"),
 ("Domingo, 5 a. m. 🌄", "Etiqueta al que nunca falla a la rodada del domingo 👇", "#rodada #madrugada", "motiv"),
 ("Gracias por cada regreso 🙏", "Escribe \"Gracias Dios\" por cada kilómetro 🙏🌅", "#fesobreruedas #diosesmiguia", "fe"),
 ("No es la más cara 🏍️❤️", "Comenta a dónde te ha llevado tu moto 👇", "#mimoto #pueblear", "motiv"),
 ("Alguien te espera en casa 🙏", "Compártelo con quien te espera cuando sales a rodar ❤️", "#ruedaconcabeza #familia", "fe"),
 ("Si ves un motero varado, para 🤝", "Comparte para que más moteros lo lean 🤝🏍️", "#hermandadbiker #moterosunidos", "motiv"),
 ("Llegar a casa también es ganar 🏍️", "Comparte y rueda con cabeza, Casanare 🙏", "#ruedaconcabeza #seguridadvial", "fe"),
]
assert len(P) == 30

plan = []
for i, (tit, copy, tags, aud) in enumerate(P, 1):
    f = INICIO + timedelta(days=i - 1)
    fecha = f"{DIAS[f.weekday()].capitalize()} {f.day} de {MESES[f.month - 1]}"
    hashtags = f"{BASE} {tags}"
    plan.append({"dia": i, "fecha_iso": f.isoformat(), "fecha": fecha,
                 "imagen": f"imagenes/frase_{i:02d}.png", "titulo": tit,
                 "copy": f"{tit}\n{copy}\n\n{hashtags}", "descripcion_tt": f"{copy} {hashtags}",
                 "audio": AUD[aud]})

(AQUI / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")

# Mensaje de WhatsApp para publicar a mano en Instagram
for p in plan:
    p["msg_ig"] = (f"📅 DÍA {p['dia']} · {p['fecha']} · 📸 Instagram {HORA_IG}\n"
                   f"🖼️ Imagen: frase_{p['dia']:02d}\n"
                   f"🎵 Audio: {p['audio']}\n"
                   f"📍 Ubicación: Yopal, Casanare\n"
                   f"✍️ Copy 👇\n\n{p['copy']}")
(AQUI / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok", len(plan), plan[0]["fecha"], "->", plan[-1]["fecha"])
