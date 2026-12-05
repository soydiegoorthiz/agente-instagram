# Agente de Instagram

Agente que descarga las métricas de los últimos vídeos de Instagram y pide a Claude un análisis de marketing con ideas nuevas de vídeos.

## Contenido
- `agente.py` — agente principal (métricas de Instagram + análisis con Claude).
- `frases/` — generador y planificador de frases para publicar.
- `informe/` — planes de crecimiento, estadísticas y CRM de prospectos.
- `informe/ejemplo/` — CRM con **datos ficticios** de ejemplo (los datos reales no se publican).

## CRM de prospectos
Genera `prospectos.json` a partir de la carpeta de datos y ábrelo con `crm_yopal.html`:

```
python informe/datos/build_prospectos.py informe/ejemplo/datos informe/ejemplo/prospectos.json
```

Luego abre `informe/ejemplo/crm_yopal.html`.

## Uso
1. Copia `.env.example` a `.env` y rellena tus claves.
2. `pip install anthropic requests python-dotenv`
3. `python agente.py`

## Licencia
MIT (ver `LICENSE`).
