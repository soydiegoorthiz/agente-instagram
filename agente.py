"""Agente de Instagram: descarga las métricas de tus últimos videos y pide a Claude
un análisis de marketing con 5 ideas nuevas de videos."""

import json
import os
import sys

import anthropic
import requests
from dotenv import load_dotenv

# API de Instagram con inicio de sesión de Instagram (sin página de Facebook).
GRAPH_API_URL = "https://graph.instagram.com/v23.0"
NUM_VIDEOS = 20
# claude-3-5-sonnet fue retirado por Anthropic; se usa el Sonnet actual.
MODELO_CLAUDE = "claude-sonnet-5-5"

PROMPT_SISTEMA = """Eres un estratega senior de marketing en redes sociales, especializado en \
Instagram Reels y contenido de video corto. Analizas datos reales de rendimiento y das \
recomendaciones concretas y accionables, nunca genéricas. Respondes siempre en español."""

PROMPT_ANALISIS = """Estos son los datos de mis últimos {n} videos de Instagram \
(texto de la publicación, likes y número de comentarios), del más reciente al más antiguo:

{datos}

Haz lo siguiente:

1. **Qué funcionó**: identifica los videos con mejor y peor rendimiento y explica qué \
patrones los diferencian (temas, tipo de gancho, longitud y estilo del texto, llamadas a \
la acción, formato). Apóyate en los números.
2. **Qué evitar**: patrones que se repiten en los videos con bajo rendimiento.
3. **5 ideas de nuevos videos**: para cada una incluye
   - Título de la idea
   - Gancho de alto impacto para los primeros 3 segundos (la frase exacta que diría o \
pondría en pantalla)
   - Estructura breve del video
   - Por qué debería funcionar, según los datos analizados
"""


def cargar_credenciales():
    load_dotenv()
    credenciales = {
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "INSTAGRAM_ACCOUNT_ID": os.getenv("INSTAGRAM_ACCOUNT_ID"),
        "META_ACCESS_TOKEN": os.getenv("META_ACCESS_TOKEN"),
    }
    faltantes = [nombre for nombre, valor in credenciales.items() if not valor]
    if faltantes:
        sys.exit(f"Faltan valores en el archivo .env: {', '.join(faltantes)}")
    return credenciales


def obtener_videos(account_id, access_token, cantidad=NUM_VIDEOS):
    """Recorre las publicaciones de la cuenta (más recientes primero) hasta reunir
    `cantidad` videos con su texto, likes y comentarios."""
    url = f"{GRAPH_API_URL}/{account_id}/media"
    params = {
        "fields": "id,caption,media_type,media_product_type,like_count,comments_count,timestamp,permalink",
        "limit": 50,
        "access_token": access_token,
    }
    videos = []
    while url and len(videos) < cantidad:
        respuesta = requests.get(url, params=params, timeout=30)
        datos = respuesta.json()
        if "error" in datos:
            sys.exit(f"Error de la API de Instagram: {datos['error'].get('message')}")

        for publicacion in datos.get("data", []):
            if publicacion.get("media_type") != "VIDEO":
                continue
            videos.append({
                "fecha": publicacion.get("timestamp"),
                "texto": publicacion.get("caption", ""),
                "likes": publicacion.get("like_count", 0),
                "comentarios": publicacion.get("comments_count", 0),
                "enlace": publicacion.get("permalink"),
            })
            if len(videos) == cantidad:
                break

        # La URL de la página siguiente ya incluye todos los parámetros.
        url = datos.get("paging", {}).get("next")
        params = None
    return videos


def analizar_con_claude(api_key, videos):
    cliente = anthropic.Anthropic(api_key=api_key)
    prompt = PROMPT_ANALISIS.format(
        n=len(videos),
        datos=json.dumps(videos, ensure_ascii=False, indent=2),
    )
    respuesta = cliente.beta.messages.create(
        model=MODELO_CLAUDE,
        max_tokens=16000,
        system=PROMPT_SISTEMA,
        messages=[{"role": "user", "content": prompt}],
        # Si el modelo rechaza la petición, la API reintenta con un modelo de respaldo.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if respuesta.stop_reason == "refusal":
        sys.exit("Claude rechazó la petición.")
    return "".join(bloque.text for bloque in respuesta.content if bloque.type == "text")


def main():
    credenciales = cargar_credenciales()

    print(f"Descargando tus últimos {NUM_VIDEOS} videos de Instagram...")
    videos = obtener_videos(credenciales["INSTAGRAM_ACCOUNT_ID"], credenciales["META_ACCESS_TOKEN"])
    if not videos:
        sys.exit("No se encontraron videos en la cuenta.")
    print(f"Se encontraron {len(videos)} videos. Analizando con Claude...\n")

    try:
        analisis = analizar_con_claude(credenciales["ANTHROPIC_API_KEY"], videos)
    except anthropic.AuthenticationError:
        sys.exit("La ANTHROPIC_API_KEY del archivo .env no es válida.")
    except anthropic.RateLimitError:
        sys.exit("Se superó el límite de peticiones de Anthropic. Inténtalo en unos minutos.")
    except anthropic.APIStatusError as error:
        sys.exit(f"Error de la API de Claude ({error.status_code}): {error.message}")
    except anthropic.APIConnectionError:
        sys.exit("No se pudo conectar con la API de Claude. Revisa tu conexión a internet.")

    print(analisis)
    with open("analisis.md", "w", encoding="utf-8") as archivo:
        archivo.write(analisis)
    print("\nEl análisis también se guardó en analisis.md")


if __name__ == "__main__":
    main()
