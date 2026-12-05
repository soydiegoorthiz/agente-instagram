"""Genera imágenes tipo tweet (1080x1080) con el usuario de Diego.
Uso: python generar.py frases.txt   (una frase por línea; las líneas vacías o con # se ignoran)
Salida: carpeta imagenes/ con frase_01.png, frase_02.png, ...
"""
import base64, html, subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).parent
NOMBRE = "Diego Orthiz | Creador Biker"
# Bandera de Colombia dibujada (Chrome en Windows no muestra el emoji 🇨🇴)
BANDERA = ('<svg width="54" height="36" viewBox="0 0 3 2" style="border-radius:5px;margin-left:12px;'
           'vertical-align:-4px"><rect width="3" height="1" fill="#FCD116"/>'
           '<rect y="1" width="3" height=".5" fill="#003893"/><rect y="1.5" width="3" height=".5" fill="#CE1126"/></svg>')
USUARIO = "@soydiegoorthiz"
CHROME = next(p for p in [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
] if Path(p).exists())

avatar = base64.b64encode((AQUI / "avatar.jpg").read_bytes()).decode()

PLANTILLA = """<!doctype html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:1080px;height:1080px;background:#fff}}
body{{display:flex;align-items:center;font-family:"Segoe UI",Arial,sans-serif;color:#0f1419}}
.t{{padding:0 56px;width:100%;box-sizing:border-box}}
.h{{display:flex;align-items:center;gap:26px;margin-bottom:58px}}
.h img{{width:122px;height:122px;border-radius:50%;object-fit:cover}}
.n{{font-size:46px;font-weight:700;line-height:1.15}}
.u{{font-size:42px;color:#536471;line-height:1.2}}
.x{{font-size:{tam}px;line-height:1.3;white-space:pre-wrap}}
</style></head><body><div class="t">
<div class="h"><img src="data:image/jpeg;base64,{avatar}"><div><div class="n">{nombre}{bandera}</div><div class="u">{usuario}</div></div></div>
<div class="x">{texto}</div></div></body></html>"""


def tam_letra(texto):
    n = len(texto)
    return 62 if n <= 160 else 56 if n <= 220 else 50 if n <= 290 else 44


def main():
    archivo = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "frases.txt"
    frases = [l.strip() for l in archivo.read_text(encoding="utf-8").splitlines()
              if l.strip() and not l.startswith("#")]
    salida = AQUI / "imagenes"
    salida.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    for i, f in enumerate(frases, 1):
        pagina = tmp / f"f{i}.html"
        pagina.write_text(PLANTILLA.format(avatar=avatar, nombre=NOMBRE, bandera=BANDERA, usuario=USUARIO,
                                           texto=html.escape(f), tam=tam_letra(f)), encoding="utf-8")
        png = salida / f"frase_{i:02d}.png"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1080,1080",
                        f"--screenshot={png}", pagina.as_uri()], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("ok", png.name)


if __name__ == "__main__":
    main()
