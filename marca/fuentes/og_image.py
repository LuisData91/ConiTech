"""Genera la imagen de vista previa para redes (Open Graph, 1200x630) de ConiTech.

Salidas:
  - marca/fuentes/og-image.html                    (fuente editable)
  - Web_ConiTech/assets/img/marca/og-image.jpg     (la que usa la web; < 300 KB)

Uso: python -I og_image.py   (requiere Microsoft Edge y Pillow)
"""
import os, subprocess, time
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
HTML = os.path.join(HERE, "og-image.html")
PNG = os.path.join(HERE, "_og-image.png")
JPG = os.path.join(ROOT, "Web_ConiTech", "assets", "img", "marca", "og-image.jpg")

ORANGE, LIGHT_A, LIGHT_B, TECH_DARK = '#F97316', '#3B82F6', '#1D4ED8', '#60A5FA'

def icon(a=LIGHT_A, b=LIGHT_B, gid='g'):
    blocks = ''.join(f'<rect x="{x}" y="{y}" width="46" height="46" rx="12"/>' for x, y in
                     [(30,30),(85,30),(140,30),(30,85),(30,140),(85,140),(140,140)])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient></defs><g fill="url(#{gid})">{blocks}</g>'
            f'<rect x="150" y="85" width="46" height="46" rx="12" fill="{ORANGE}" transform="rotate(14 173 108)"/>'
            f'<rect x="128" y="104" width="12" height="6" rx="3" fill="{ORANGE}" opacity=".55"/>'
            f'<rect x="112" y="104" width="8" height="6" rx="3" fill="{ORANGE}" opacity=".3"/></svg>')

# Mismos iconos que la sección "Soluciones" de la web (index.html)
ICONS = {
 'wallet': '<rect x="3" y="6" width="18" height="14" rx="2.5"/><path d="M3 10h18M16 15h2"/><path d="M6 6V5a2 2 0 0 1 2-2h8"/>',
 'bank':   '<path d="m3 9 9-5 9 5H3Z"/><path d="M5 9v9M10 9v9M14 9v9M19 9v9M3 21h18"/>',
 'school': '<path d="M2 9 12 4l10 5-10 5L2 9Z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
 'chat':   '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.9A8 8 0 1 1 21 12Z"/><path d="M8.5 10.5h7M8.5 13.5h4.5"/>',
 'box':    '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m4 7.5 8 4.5 8-4.5M12 12v9"/>',
 'bot':    '<rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M2 13v2M22 13v2"/>',
 'chart':  '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
 'globe':  '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/>',
}
SERVICES = [('wallet', 'Viáticos'), ('bank', 'Conciliación'), ('school', 'Matrícula'), ('chat', 'WhatsApp'),
            ('box', 'Facturación'), ('bot', 'Bots'), ('chart', 'Reportes BI'), ('globe', 'Páginas web')]

def tile(key, label):
    svg = (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
           f'stroke-linejoin="round" stroke-linecap="round">{ICONS[key]}</svg>')
    return f'<div class="t"><span class="ic">{svg}</span><span class="lb">{label}</span></div>'

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=Inter:wght@500;600&display=block" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
.c{{position:relative;width:1200px;height:630px;box-sizing:border-box;padding:56px 64px;color:#fff;font-family:Inter,sans-serif;
  background:radial-gradient(900px 600px at 85% 20%,#13306b 0%,rgba(11,18,32,0) 60%),#0B1220;}}
.c::before{{content:"";position:absolute;inset:0;opacity:.35;
  background-image:linear-gradient(rgba(96,165,250,.09) 1px,transparent 1px),linear-gradient(90deg,rgba(96,165,250,.09) 1px,transparent 1px);
  background-size:48px 48px}}
.in{{position:relative;display:flex;height:100%;gap:56px}}
.l{{flex:1;display:flex;flex-direction:column}}
.logo{{display:flex;align-items:center;gap:16px}}
.logo svg{{width:72px;height:72px;transform:translateX(-8px)}}
.logo .n{{font:700 46px 'Space Grotesk';letter-spacing:-1.5px;margin-left:-8px}}
.logo .n span{{color:{TECH_DARK}}}
.eb{{margin-top:58px;display:flex;align-items:center;gap:14px;color:{TECH_DARK};font:600 17px Inter;letter-spacing:2.5px;text-transform:uppercase}}
.eb::before{{content:"";width:40px;height:3px;border-radius:2px;background:{ORANGE}}}
h1{{margin:18px 0 0;font:700 58px/1.06 'Space Grotesk';letter-spacing:-1.8px}}
h1 em{{font-style:normal;color:{ORANGE}}}
.url{{margin-top:auto;font:600 22px Inter;color:#CBD5E1;letter-spacing:.3px}}
.r{{width:500px;display:grid;grid-template-columns:repeat(2,1fr);gap:14px;align-content:center}}
.t{{display:flex;align-items:center;gap:14px;padding:16px 16px;border-radius:16px;
  background:rgba(30,64,175,.22);border:1px solid rgba(96,165,250,.28)}}
.ic{{flex:none;display:grid;place-items:center;width:58px;height:58px;border-radius:14px;
  background:linear-gradient(135deg,{LIGHT_A},{LIGHT_B});color:#fff}}
.ic svg{{width:32px;height:32px}}
.lb{{font:600 21px Inter;white-space:nowrap;color:#fff;letter-spacing:-.2px}}
</style></head><body><div class="c"><div class="in">
 <div class="l">
  <div class="logo">{icon()}<div class="n">Coni<span>Tech</span></div></div>
  <div class="eb">Software &amp; Automation</div>
  <h1>Software a medida<br>y <em>automatización</em><br>para tu empresa</h1>
  <div class="url">conitechperu.com</div>
 </div>
 <div class="r">{''.join(tile(k, l) for k, l in SERVICES)}</div>
</div></div></body></html>'''

open(HTML, 'w', encoding='utf8').write(html)

if os.path.exists(PNG):
    os.remove(PNG)
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                "--window-size=1200,630", "--virtual-time-budget=15000", f"--screenshot={PNG}",
                "file:///" + HTML.replace("\\", "/")], check=True)
for _ in range(60):  # Edge puede escribir el archivo desde un proceso hijo
    if os.path.exists(PNG) and os.path.getsize(PNG) > 0:
        break
    time.sleep(0.5)
time.sleep(1)

img = Image.open(PNG).convert("RGB").crop((0, 0, 1200, 630))
for q in (90, 85, 80, 75):
    img.save(JPG, "JPEG", quality=q, optimize=True, progressive=True)
    if os.path.getsize(JPG) < 300 * 1024:
        break
os.remove(PNG)
print(JPG, img.size, f"{os.path.getsize(JPG)//1024} KB")
