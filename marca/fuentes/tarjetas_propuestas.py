"""Genera 5 propuestas de tarjeta de presentación ConiTech + presentación.

Salida en C:\\ConiTech\\marca\\tarjeta\\propuestas\\
  - pN-imprenta.pdf      (anverso y reverso, 96 x 56 mm = 90 x 50 + 3 mm de sangrado)
  - pN-anverso.png / pN-reverso.png  (diseño plano recortado, 300 dpi)
  - presentacion.html / ConiTech-propuestas-tarjeta.pdf (análisis + 5 láminas)
Uso: python -I tarjetas_propuestas.py   (requiere pymupdf y Microsoft Edge)
"""
import os, subprocess, time
import fitz  # pymupdf

BASE = r"C:\ConiTech\marca\tarjeta\propuestas"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
os.makedirs(BASE, exist_ok=True)

# ---------------------------------------------------------------- datos
NOMBRE = "Luis Angel Apaza Quispe"
CARGO = "Fundador"
CARGO2 = "Desarrollador Full-Stack"
TEL = "+51 941 393 854"
MAIL = "luis.apaza@conitechperu.com"
WEB = "www.conitechperu.com"
SERVICIOS = ["Aplicaciones móviles", "Desarrollo web", "Software a medida", "Automatización y datos"]
VCARD = ("BEGIN:VCARD\nVERSION:3.0\nN:Apaza Quispe;Luis Angel;;;\nFN:Luis Angel Apaza Quispe\n"
         "ORG:ConiTech\nTITLE:Fundador\nTEL;TYPE=CELL:+51941393854\nEMAIL:luis.apaza@conitechperu.com\n"
         "URL:https://www.conitechperu.com\nEND:VCARD")

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700'
         '&family=Inter:wght@400;500;600;700&display=block" rel="stylesheet">')
QRLIB = '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js"></script>'


def icon(dark=False, gid="g"):
    a, b = ("#3B82F6", "#1D4ED8") if dark else ("#0B2A5B", "#1E40AF")
    blocks = "".join(f'<rect x="{x}" y="{y}" width="46" height="46" rx="12"/>' for x, y in
                     [(30, 30), (85, 30), (140, 30), (30, 85), (30, 140), (85, 140), (140, 140)])
    return (f'<svg viewBox="0 0 200 200"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs>'
            f'<g fill="url(#{gid})">{blocks}</g>'
            '<rect x="150" y="85" width="46" height="46" rx="12" fill="#F97316" transform="rotate(14 173 108)"/>'
            '<rect x="128" y="104" width="12" height="6" rx="3" fill="#F97316" opacity=".55"/>'
            '<rect x="112" y="104" width="8" height="6" rx="3" fill="#F97316" opacity=".3"/></svg>')


def wm(c1, c2):
    return f'<span class="wm" style="color:{c1}">Coni<span style="color:{c2}">Tech</span></span>'


ICO = {
    "tel": '<svg viewBox="0 0 24 24"><path fill="currentColor" d="M12.04 2a9.9 9.9 0 0 0-8.45 15.06L2 22l5.07-1.55A9.9 9.9 0 1 0 12.04 2Zm0 18.1a8.2 8.2 0 0 1-4.18-1.15l-.3-.18-3.01.92.94-2.93-.2-.31a8.2 8.2 0 1 1 6.75 3.65Zm4.5-6.14c-.25-.12-1.46-.72-1.69-.8-.23-.09-.39-.13-.56.12-.16.25-.64.8-.79.97-.14.16-.29.18-.54.06a6.7 6.7 0 0 1-3.32-2.9c-.25-.43.25-.4.71-1.33.08-.16.04-.3-.02-.43l-.76-1.83c-.2-.48-.4-.41-.56-.42h-.47a.9.9 0 0 0-.66.31 2.77 2.77 0 0 0-.86 2.06 4.8 4.8 0 0 0 1 2.55 11 11 0 0 0 4.2 3.71c1.57.68 2.18.73 2.97.62.48-.07 1.46-.6 1.67-1.18.2-.58.2-1.07.14-1.18-.06-.1-.22-.16-.47-.28Z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="m3.5 7 8.5 6.5L20.5 7"/></svg>',
    "web": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3.2 2.8 14.8 0 18M12 3c-2.8 3.2-2.8 14.8 0 18"/></svg>',
}


def contactos(cls="ct", iconos=True):
    filas = [("tel", TEL), ("mail", MAIL), ("web", WEB)]
    return f'<div class="{cls}">' + "".join(
        f'<div class="row">{ICO[k] if iconos else ""}<span>{v}</span></div>' for k, v in filas) + "</div>"


BASE_CSS = """
@page { size: 96mm 56mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Inter, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.sheet { width: 96mm; height: 56mm; position: relative; overflow: hidden; page-break-after: always; }
.sheet:last-child { page-break-after: auto; }
.a { position: absolute; }
.wm { font-family: 'Space Grotesk', sans-serif; font-weight: 700; letter-spacing: -0.035em; line-height: 1; white-space: nowrap; }
.sg { font-family: 'Space Grotesk', sans-serif; }
svg { display: block; }
.ct .row { display: flex; align-items: center; gap: 1.5mm; white-space: nowrap; }
.ct svg { width: 2.7mm; height: 2.7mm; flex: none; }
.qr svg { width: 100%; height: 100%; }
"""

# ---------------------------------------------------------------- propuestas
P = []

# 1. Corporativa premium ------------------------------------------------
P.append(dict(
    slug="p1", nombre="Corporativa premium",
    concepto="Sobria y ejecutiva: azul marino de autoridad en el anverso y un reverso blanco ordenado para leer rápido.",
    css="""
.p1f { background: #0B1E3F; }
.p1f .c { left: 3mm; top: 3mm; width: 90mm; height: 50mm; display: flex; flex-direction: column; align-items: center; justify-content: center; padding-bottom: 5mm; }
.p1f .ic svg { width: 10mm; height: 10mm; }
.p1f .wm { font-size: 17pt; margin-top: 2.2mm; }
.p1f .sub { margin-top: 1.4mm; font: 600 4.9pt Inter; letter-spacing: .34em; color: #CBD5E1; text-transform: uppercase; padding-left: .34em; }
.p1f .ln { width: 7mm; height: .45mm; background: #F97316; border-radius: .3mm; margin-top: 2.6mm; }
.p1f .sv { left: 7mm; right: 7mm; bottom: 7.2mm; text-align: center; font: 500 5.3pt Inter; color: #94A3B8; letter-spacing: .03em; }
.p1f .sv b { color: #F97316; font-weight: 700; margin: 0 1.1mm; }
.p1b { background: #fff; }
.p1b .band { left: 0; right: 0; bottom: 0; height: 5.2mm; background: linear-gradient(90deg, #0B2A5B, #1E40AF 84%, #F97316 84%); }
.p1b .lg { left: 7mm; top: 7.6mm; display: flex; align-items: center; gap: 1.4mm; }
.p1b .lg svg { width: 5.2mm; height: 5.2mm; }
.p1b .lg .wm { font-size: 9.2pt; }
.p1b .who { left: 7mm; top: 17mm; }
.p1b .nm { font: 700 10.4pt 'Space Grotesk'; color: #0B1E3F; letter-spacing: -.01em; }
.p1b .cg { font: 600 5.8pt Inter; color: #1D4ED8; margin-top: .7mm; }
.p1b .cg span { color: #64748B; font-weight: 500; }
.p1b .rl { width: 6mm; height: .4mm; background: #F97316; margin: 2mm 0 2mm; }
.p1b .ct { font: 500 5.9pt Inter; color: #1E293B; display: grid; gap: 1.05mm; }
.p1b .ct svg { color: #1D4ED8; }
.p1b .qrw { right: 7mm; top: 13mm; width: 16.5mm; text-align: center; }
.p1b .qr { width: 16.5mm; height: 16.5mm; }
.p1b .qc { margin-top: 1mm; font: 500 4.4pt Inter; color: #64748B; }
""",
    front=f"""<div class="a c"><div class="ic">{icon(True,'g1')}</div>{wm('#FFFFFF','#60A5FA')}
<div class="sub">Software &amp; Automation</div><div class="ln"></div></div>
<div class="a sv">Aplicaciones móviles<b>·</b>Desarrollo web<b>·</b>Software a medida<b>·</b>Automatización</div>""",
    back=f"""<div class="a lg">{icon(False,'g1b')}{wm('#0B1E3F','#1D4ED8')}</div>
<div class="a who"><div class="nm">{NOMBRE}</div><div class="cg">{CARGO} <span>· {CARGO2}</span></div><div class="rl"></div>{contactos()}</div>
<div class="a qrw"><div class="qr" data-fg="#0B1E3F"></div><div class="qc">Guarda mi contacto</div></div>
<div class="a band"></div>""",
    paleta=[("Marino tinta", "#0B1E3F"), ("Azul intenso", "#1E40AF"), ("Azul cielo", "#60A5FA"), ("Naranja ConiTech", "#F97316"), ("Blanco", "#FFFFFF")],
    fuentes="Space Grotesk Bold (marca y nombre) · Inter SemiBold/Medium (cargo y datos)",
    razones=[
        "Color: el marino transmite solidez y confianza, clave para vender software a gerentes y dueños de empresa; el naranja se reserva para dos acentos, como pide la guía de marca.",
        "Distribución: anverso con el logo apilado centrado y los servicios abajo; reverso en dos columnas, datos a la izquierda y QR a la derecha, para leerlo en 3 segundos.",
        "Elementos: la franja inferior repite el bloque naranja del logo y cierra la composición sin decorar de más.",
    ],
    acabados="Couché 350 g con laminado mate soft-touch en ambas caras. Barniz UV sectorizado sobre el logo del anverso para que brille sobre el mate.",
))

# 2. Minimalista moderna -----------------------------------------------
P.append(dict(
    slug="p2", nombre="Minimalista moderna",
    concepto="Mucho espacio en blanco y solo lo esencial: el logo respira y los datos se leen sin esfuerzo.",
    css="""
.p2f { background: #FFFFFF; }
.p2f .c { left: 3mm; top: 3mm; width: 90mm; height: 50mm; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.p2f .ic svg { width: 12.5mm; height: 12.5mm; }
.p2f .wm { font-size: 10.5pt; margin-top: 2.4mm; }
.p2f .dot { right: 8mm; bottom: 8mm; width: 1.6mm; height: 1.6mm; border-radius: .4mm; background: #F97316; transform: rotate(14deg); }
.p2b { background: #FFFFFF; }
.p2b .nm { left: 8mm; top: 8mm; font: 700 10pt 'Space Grotesk'; color: #0B1E3F; letter-spacing: -.01em; }
.p2b .cg { left: 8mm; top: 13.4mm; font: 600 4.9pt Inter; color: #64748B; letter-spacing: .2em; text-transform: uppercase; }
.p2b .sv { right: 8mm; top: 8.4mm; text-align: right; font: 500 5.4pt Inter; color: #1D4ED8; line-height: 1.62; }
.p2b .ct { left: 8mm; bottom: 8mm; font: 500 5.9pt Inter; color: #1E293B; display: grid; gap: .9mm; }
.p2b .ct svg { color: #94A3B8; width: 2.4mm; height: 2.4mm; }
.p2b .ic { right: 8mm; bottom: 8mm; }
.p2b .ic svg { width: 6mm; height: 6mm; }
""",
    front=f"""<div class="a c"><div class="ic">{icon(False,'g2')}</div>{wm('#0B1E3F','#1D4ED8')}</div><div class="a dot"></div>""",
    back=f"""<div class="a nm">{NOMBRE}</div><div class="a cg">{CARGO} · {CARGO2}</div>
<div class="a sv">{'<br>'.join(SERVICIOS)}</div>{contactos('a ct')}<div class="a ic">{icon(False,'g2b')}</div>""",
    paleta=[("Blanco", "#FFFFFF"), ("Marino tinta", "#0B1E3F"), ("Azul Tech", "#1D4ED8"), ("Gris pizarra", "#64748B"), ("Naranja ConiTech", "#F97316")],
    fuentes="Space Grotesk Bold (nombre y marca) · Inter Medium (datos) · Inter SemiBold con espaciado amplio (cargo)",
    razones=[
        "Color: blanco dominante con azul solo en el logo y los servicios; transmite orden y claridad, valores que un cliente espera de un sistema bien hecho.",
        "Distribución: cuatro esquinas con función propia (nombre, servicios, contactos y marca) y el centro vacío; el espacio negativo es el protagonista.",
        "Elementos: el único detalle es el pequeño bloque naranja girado del anverso, una cita directa al bloque que llega en el logo.",
    ],
    acabados="Cartulina sin estucar texturizada de 350–400 g (tipo algodón o lino), sin laminado, impresión offset. El tacto del papel da la calidad, no los efectos.",
))

# 3. Innovadora y tecnológica ------------------------------------------
P.append(dict(
    slug="p3", nombre="Innovadora y tecnológica",
    concepto="Personalidad digital: fondo noche con líneas de luz azul, inspirada en tu referencia, pero con la marca ConiTech.",
    css="""
.p3f, .p3b { background: radial-gradient(130% 150% at 15% 0%, #16294F 0%, #0B1220 58%); }
.glow { position: absolute; background: #7DB4FF; border-radius: 1mm; box-shadow: 0 0 .8mm #60A5FA, 0 0 3mm rgba(59,130,246,.85), 0 0 8mm rgba(29,78,216,.6); }
.p3f .g1 { left: -2mm; top: 10mm; width: 26mm; height: .7mm; }
.p3f .g2 { right: -2mm; bottom: 10mm; width: 34mm; height: .7mm; }
.p3f .c { left: 3mm; top: 3mm; width: 90mm; height: 50mm; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.p3f .lg { display: flex; align-items: center; gap: 2mm; }
.p3f .lg svg { width: 9.5mm; height: 9.5mm; }
.p3f .wm { font-size: 18pt; }
.p3f .bar { width: .35mm; height: 6.4mm; background: #F97316; }
.p3f .sub { font: 600 5.8pt Inter; color: #CBD5E1; line-height: 1.2; }
.p3f .sv { margin-top: 4mm; font: 500 5.4pt Inter; color: #CBD5E1; letter-spacing: .04em; }
.p3f .sv b { color: #60A5FA; margin: 0 1mm; }
.p3b .g3 { left: 2.2mm; top: 12mm; width: .7mm; height: 32mm; }
.p3b .g4 { right: -2mm; top: 8.5mm; width: 24mm; height: .7mm; }
.p3b .who { left: 9mm; top: 10.5mm; }
.p3b .nm { font: 700 10.4pt 'Space Grotesk'; color: #FFFFFF; letter-spacing: -.01em; }
.p3b .cg { font: 600 5.8pt Inter; color: #60A5FA; margin-top: .8mm; }
.p3b .cg span { color: #94A3B8; font-weight: 500; }
.p3b .ct { margin-top: 4.2mm; font: 500 5.9pt Inter; color: #E2E8F0; display: grid; gap: 1.2mm; }
.p3b .ct svg { color: #60A5FA; }
.p3b .qrw { right: 7.5mm; top: 14mm; text-align: center; }
.p3b .qbox { width: 17mm; height: 17mm; background: #fff; border-radius: 1.2mm; padding: 1.1mm; box-shadow: 0 0 3mm rgba(59,130,246,.45); }
.p3b .qr { width: 100%; height: 100%; }
.p3b .qc { margin-top: 1.1mm; font: 500 4.4pt Inter; color: #94A3B8; }
""",
    front=f"""<div class="glow g1"></div><div class="glow g2"></div>
<div class="a c"><div class="lg">{icon(True,'g3')}{wm('#FFFFFF','#60A5FA')}<div class="bar"></div><div class="sub">Software &amp;<br>Automation</div></div>
<div class="sv">Apps móviles<b>/</b>Web<b>/</b>Software a medida<b>/</b>Automatización</div></div>""",
    back=f"""<div class="glow g3"></div><div class="glow g4"></div>
<div class="a who"><div class="nm">{NOMBRE}</div><div class="cg">{CARGO} <span>· {CARGO2}</span></div>{contactos()}</div>
<div class="a qrw"><div class="qbox"><div class="qr" data-fg="#0B1220"></div></div><div class="qc">Guarda mi contacto</div></div>""",
    paleta=[("Noche", "#0B1220"), ("Azul profundo", "#16294F"), ("Luz azul", "#60A5FA"), ("Azul intenso", "#1D4ED8"), ("Naranja ConiTech", "#F97316")],
    fuentes="Space Grotesk Bold (marca y nombre) · Inter SemiBold/Medium (datos); separadores “/” como guiño al código",
    razones=[
        "Color: el fondo noche con luces azules comunica tecnología actual y producto digital, ideal para vender apps móviles y web.",
        "Distribución: las líneas de luz entran por los bordes y guían la mirada al logo; en el reverso enmarcan los datos sin tapar nada.",
        "Elementos: solo dos líneas de luz por cara; más que eso se vuelve ruido y le quita seriedad.",
    ],
    acabados="Couché 350 g con laminado mate y barniz UV sectorizado solo sobre las líneas de luz y el logo: en la mano brillan como en pantalla.",
))

# 4. Exclusiva y de lujo ----------------------------------------------
P.append(dict(
    slug="p4", nombre="Exclusiva y de lujo",
    concepto="Percepción de alto valor: casi negro, detalles en plata y canto naranja; se reconoce de lado en una pila de tarjetas.",
    css="""
.p4f, .p4b { background: #0A0F1C; }
.p4f .c { left: 3mm; top: 3mm; width: 90mm; height: 50mm; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.p4f .ic svg { width: 8.5mm; height: 8.5mm; }
.p4f .wm { font-size: 14pt; margin-top: 2.6mm; }
.p4f .ln { width: 11mm; height: .2mm; background: #C3CAD5; margin-top: 2.6mm; }
.p4f .sub { margin-top: 2.2mm; font: 600 4.6pt Inter; letter-spacing: .42em; padding-left: .42em; color: #AEB7C4; text-transform: uppercase; }
.p4b .ic { right: 8mm; top: 8mm; }
.p4b .ic svg { width: 5.5mm; height: 5.5mm; }
.p4b .nm { left: 8mm; top: 9mm; font: 600 8pt 'Space Grotesk'; color: #E5E9F0; letter-spacing: .16em; text-transform: uppercase; }
.p4b .cg { left: 8mm; top: 13.6mm; font: 500 4.8pt Inter; color: #AEB7C4; letter-spacing: .26em; text-transform: uppercase; }
.p4b .ln { left: 8mm; top: 18.4mm; width: 9mm; height: .2mm; background: #C3CAD5; }
.p4b .ct { left: 8mm; bottom: 8.5mm; font: 500 5.7pt Inter; color: #D5DBE4; display: grid; gap: 1.1mm; letter-spacing: .02em; }
.p4b .ct svg { color: #AEB7C4; width: 2.4mm; height: 2.4mm; }
.p4b .sv { right: 8mm; bottom: 8.5mm; text-align: right; font: 500 4.9pt Inter; color: #8B95A5; line-height: 1.7; letter-spacing: .04em; }
""",
    front=f"""<div class="a c"><div class="ic">{icon(True,'g4')}</div>{wm('#E5E9F0','#60A5FA')}<div class="ln"></div><div class="sub">Software &amp; Automation</div></div>""",
    back=f"""<div class="a ic">{icon(True,'g4b')}</div><div class="a nm">{NOMBRE}</div><div class="a cg">{CARGO} · {CARGO2}</div><div class="a ln"></div>
{contactos('a ct')}<div class="a sv">{'<br>'.join(SERVICIOS)}</div>""",
    paleta=[("Negro azulado", "#0A0F1C"), ("Plata (hot foil)", "#C3CAD5"), ("Plata clara", "#E5E9F0"), ("Azul cielo", "#60A5FA"), ("Canto naranja", "#F97316")],
    fuentes="Space Grotesk SemiBold en mayúsculas espaciadas (nombre) · Inter Medium con tracking amplio (cargo y datos)",
    razones=[
        "Color: el casi negro con plata se asocia a exclusividad; el logo mantiene sus colores oficiales y el naranja vive solo en el canto.",
        "Distribución: nombre arriba, datos abajo y servicios en la esquina contraria; todo alineado a un margen generoso de 8 mm.",
        "Elementos: sin QR a propósito; en una pieza de lujo el QR abarata. Para el contacto rápido usa la tarjeta digital o la propuesta 1.",
    ],
    acabados="Cartulina dúplex de 600–700 g, laminado soft-touch, hot stamping plata en nombre y líneas, canto pintado naranja. Es la más cara: úsala con clientes clave.",
))

# 5. Creativa y diferenciadora -----------------------------------------
P.append(dict(
    slug="p5", nombre="Creativa y diferenciadora",
    concepto="El logo como protagonista: los bloques salen de la tarjeta y, en el reverso, cada servicio es un bloque; el naranja es “tu proyecto”.",
    css="""
.p5f { background: #FFFFFF; }
.p5f .big { left: -10mm; top: 1mm; width: 54mm; height: 54mm; }
.p5f .big svg { width: 100%; height: 100%; }
.p5f .tx { left: 50mm; top: 3mm; width: 37mm; height: 50mm; display: flex; flex-direction: column; justify-content: center; }
.p5f .wm { font-size: 15pt; }
.p5f .sub { margin-top: 1.3mm; font: 600 5.2pt Inter; color: #475569; letter-spacing: .04em; }
.p5f .ln { width: 6mm; height: .45mm; background: #F97316; margin: 3mm 0 2.6mm; }
.p5f .tg { font: 500 5.7pt Inter; color: #0B1E3F; line-height: 1.45; }
.p5f .tg b { color: #1D4ED8; }
.p5b { background: #0B1E3F; }
.p5b .who { left: 8mm; top: 9mm; }
.p5b .nm { font: 700 10pt 'Space Grotesk'; color: #FFFFFF; letter-spacing: -.01em; }
.p5b .cg { font: 600 5.6pt Inter; color: #60A5FA; margin-top: .8mm; }
.p5b .cg span { color: #94A3B8; font-weight: 500; }
.p5b .ct { left: 8mm; bottom: 8.5mm; font: 500 5.7pt Inter; color: #E2E8F0; display: grid; gap: 1.1mm; }
.p5b .ct svg { color: #60A5FA; }
.p5b .grid { right: 7.5mm; top: 50%; transform: translateY(-50%); display: grid; grid-template-columns: 16.5mm 16.5mm; gap: 1.4mm; }
.p5b .chip { height: 6.4mm; border-radius: 1.5mm; background: rgba(59,130,246,.16); border: .15mm solid rgba(96,165,250,.55); color: #DBEAFE; font: 600 4.8pt Inter; display: flex; align-items: center; justify-content: center; text-align: center; line-height: 1.1; }
.p5b .chip.or { background: #F97316; border-color: #F97316; color: #fff; transform: rotate(7deg) translate(.6mm, .3mm); }
""",
    front=f"""<div class="a big">{icon(False,'g5')}</div>
<div class="a tx">{wm('#0B1E3F','#1D4ED8')}<div class="sub">Software &amp; Automation</div><div class="ln"></div>
<div class="tg">No vendemos un sistema.<br><b>Construimos la solución</b><br>que tu negocio necesita.</div></div>""",
    back=f"""<div class="a who"><div class="nm">{NOMBRE}</div><div class="cg">{CARGO} <span>· {CARGO2}</span></div></div>{contactos('a ct')}
<div class="a grid"><div class="chip">Apps<br>móviles</div><div class="chip">Páginas<br>web</div><div class="chip">Software<br>a medida</div>
<div class="chip">Automatización</div><div class="chip">Reportes<br>y BI</div><div class="chip or">Tu proyecto</div></div>""",
    paleta=[("Blanco", "#FFFFFF"), ("Marino tinta", "#0B1E3F"), ("Azul intenso", "#1E40AF"), ("Azul cielo", "#60A5FA"), ("Naranja ConiTech", "#F97316")],
    fuentes="Space Grotesk Bold (marca y nombre) · Inter SemiBold en los bloques de servicio",
    razones=[
        "Concepto: lleva la idea del logo (bloques que se arman solos) a toda la tarjeta; quien la recibe entiende la marca sin leer.",
        "Distribución: anverso dividido en dos tercios de gráfica y un tercio de texto; reverso con datos a la izquierda y la cuadrícula de servicios a la derecha.",
        "Diferenciación: el bloque naranja “Tu proyecto” invita a conversar; es la tarjeta que el cliente comenta y guarda.",
    ],
    acabados="Couché 350 g, laminado mate, barniz UV sectorizado sobre los bloques del anverso y esquinas redondeadas de 3 mm que repiten el radio de los bloques.",
))


# ---------------------------------------------------------------- utilidades
def print_pdf(html_path, pdf_path, wait=12):
    if os.path.exists(pdf_path):
        os.remove(pdf_path)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=10000", f"--print-to-pdf={pdf_path}",
                    "file:///" + html_path.replace("\\", "/")], capture_output=True)
    # Edge escribe el PDF en un proceso hijo: esperar a que exista y su tamaño se estabilice
    last, t0 = -1, time.time()
    while time.time() - t0 < 60:
        if os.path.exists(pdf_path):
            size = os.path.getsize(pdf_path)
            if size > 0 and size == last:
                return
            last = size
        time.sleep(wait / 12)
    raise RuntimeError("Edge no generó " + pdf_path)


QR_JS = """<script>
var V = %s;
document.querySelectorAll('.qr').forEach(function (el) {
  var q = qrcode(0, 'M'); q.addData(V); q.make();
  el.innerHTML = q.createSvgTag({cellSize: 4, margin: 0, scalable: true});
  var fg = el.getAttribute('data-fg') || '#000';
  el.querySelectorAll('path').forEach(function (p) { if (p.getAttribute('fill') !== '#ffffff' && p.getAttribute('fill') !== 'white') p.setAttribute('fill', fg); });
});
</script>""" % repr(VCARD).replace("'", '"')

MM = 72 / 25.4
for p in P:
    s = p["slug"]
    html = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>ConiTech {p["nombre"]}</title>{FONTS}{QRLIB}'
            f'<style>{BASE_CSS}{p["css"]}</style></head><body>'
            f'<section class="sheet {s}f">{p["front"]}</section><section class="sheet {s}b">{p["back"]}</section>'
            f'{QR_JS}</body></html>')
    hp = os.path.join(BASE, f"{s}-imprenta.html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(html)
    pdf = os.path.join(BASE, f"{s}-imprenta.pdf")
    print_pdf(hp, pdf)
    d = fitz.open(pdf)
    for i, cara in enumerate(["anverso", "reverso"]):
        pg = d[i]
        clip = fitz.Rect(3 * MM, 3 * MM, pg.rect.width - 3 * MM, pg.rect.height - 3 * MM)
        pg.get_pixmap(dpi=300, clip=clip).save(os.path.join(BASE, f"{s}-{cara}.png"))
    d.close()
    print("ok", s)


# ---------------------------------------------------------------- presentación
def cmyk(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    k = 1 - max(r, g, b)
    if k >= 1:
        return "0 / 0 / 0 / 100"
    c, m, y = ((1 - x - k) / (1 - k) for x in (r, g, b))
    return " / ".join(str(round(v * 100)) for v in (c, m, y, k))


PCSS = """
@page { size: 297mm 210mm; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Inter, sans-serif; color: #0F172A; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.pg { width: 297mm; height: 210mm; padding: 12mm 14mm; position: relative; page-break-after: always; overflow: hidden; background: #F8FAFC; }
.pg:last-child { page-break-after: auto; }
.kick { font: 700 7pt Inter; letter-spacing: .2em; color: #F97316; text-transform: uppercase; }
h1 { font: 700 22pt 'Space Grotesk'; letter-spacing: -.02em; color: #0B1E3F; margin-top: 1mm; }
.lead { font: 400 9.5pt Inter; color: #475569; margin-top: 1.5mm; max-width: 220mm; }
.grid { display: grid; grid-template-columns: 104mm 1fr; gap: 10mm; margin-top: 7mm; }
.lab { font: 600 6.5pt Inter; letter-spacing: .14em; color: #64748B; text-transform: uppercase; margin: 0 0 1.6mm; }
.flat img { width: 100mm; height: 55.56mm; display: block; border-radius: .8mm; box-shadow: 0 0 0 .2mm #E2E8F0, 0 1.5mm 4mm rgba(15,23,42,.12); }
.flat + .flat { margin-top: 6mm; }
.mock { position: relative; height: 80mm; border-radius: 3mm; overflow: hidden; background: radial-gradient(120% 100% at 25% 15%, #334155 0%, #0F172A 70%); }
.mock .shade { position: absolute; inset: 0; background: linear-gradient(115deg, rgba(255,255,255,.06) 0 30%, transparent 30% 100%); }
.card { position: absolute; width: 68mm; height: 37.78mm; background-size: cover; border-radius: .7mm; }
.card.c1 { left: 11mm; top: 11mm; transform: rotate(-8deg); }
.card.c2 { left: 74mm; top: 33mm; transform: rotate(6deg); }
.info { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 5mm; }
.sw { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.4mm; }
.sw i { display: block; height: 8mm; border-radius: 1mm; box-shadow: inset 0 0 0 .2mm rgba(15,23,42,.14); }
.sw b { display: block; font: 600 5.6pt Inter; margin-top: 1mm; line-height: 1.2; }
.sw small { display: block; font: 500 5pt Inter; color: #64748B; line-height: 1.3; margin-top: .4mm; }
.txt { font: 400 7.6pt Inter; color: #334155; line-height: 1.45; }
.txt p + p { margin-top: 1.6mm; }
.txt b { color: #0B1E3F; }
ul.r { list-style: none; font: 400 7.4pt Inter; color: #334155; line-height: 1.42; }
ul.r li { padding-left: 3mm; position: relative; }
ul.r li + li { margin-top: 1.4mm; }
ul.r li::before { content: ""; position: absolute; left: 0; top: 1.6mm; width: 1.3mm; height: 1.3mm; border-radius: .3mm; background: #1D4ED8; }
.foot { position: absolute; left: 14mm; right: 14mm; bottom: 8mm; display: flex; justify-content: space-between; font: 500 6.5pt Inter; color: #94A3B8; }
.cover { background: #0B1220; color: #E2E8F0; }
.cover h1 { color: #fff; font-size: 30pt; }
.cover .lead { color: #CBD5E1; }
.cols { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8mm; margin-top: 9mm; }
.box { background: rgba(255,255,255,.04); border: .2mm solid rgba(148,163,184,.25); border-radius: 2mm; padding: 5mm; }
.box h3 { font: 700 10pt 'Space Grotesk'; color: #fff; margin-bottom: 2.4mm; }
.box ul { list-style: none; font: 400 7.6pt Inter; color: #CBD5E1; line-height: 1.5; }
.box li + li { margin-top: 1.4mm; }
.box b { color: #fff; }
.box em { color: #F97316; font-style: normal; font-weight: 600; }
.thumbs { display: grid; grid-template-columns: repeat(5, 1fr); gap: 4mm; margin-top: 8mm; }
.thumbs img { width: 100%; border-radius: .6mm; display: block; }
.thumbs span { display: block; font: 600 6.5pt Inter; color: #94A3B8; margin-top: 1.4mm; }
"""

def edge_color(slug):
    return "#F97316" if slug == "p4" else "#E2E8F0"

pages = []
cover = f"""<section class="pg cover">
<div class="kick">ConiTech · Identidad corporativa</div>
<h1>Tarjeta de presentación: 5 propuestas</h1>
<p class="lead">Todas usan el logo, los colores y las tipografías oficiales de la marca. Formato 90 × 50 mm, con 3 mm de sangrado y 4 mm de margen de seguridad.</p>
<div class="cols">
<div class="box"><h3>Análisis estratégico</h3><ul>
<li><b>Rubro:</b> consultoría de software a medida, apps móviles, web, automatización y datos.</li>
<li><b>Representante:</b> fundador y desarrollador full-stack; vende conocimiento técnico y confianza.</li>
<li><b>Público:</b> dueños y gerentes de pymes y medianas empresas, áreas de finanzas, operaciones y ventas.</li>
<li><b>Personalidad:</b> resolutiva, cercana y técnica sin ser complicada.</li></ul></div>
<div class="box"><h3>Posicionamiento</h3><ul>
<li>No es “un proveedor de sistemas”: es el aliado que <b>construye la solución exacta</b> para cada proceso.</li>
<li><b>Diferenciador visual:</b> el bloque naranja que llega a su lugar = automatización. Todas las propuestas lo usan con moderación.</li>
<li><b>Mensaje clave:</b> apps móviles, web, software a medida y automatización, sin saturar la tarjeta.</li></ul></div>
<div class="box"><h3>Recomendación del director creativo</h3><ul>
<li><em>Imprimir:</em> la <b>01 Corporativa premium</b>; es la que mejor vende confianza a empresas y funciona en cualquier reunión.</li>
<li><em>Digital:</em> la <b>03 Tecnológica</b> para WhatsApp, LinkedIn y la firma de correo.</li>
<li>Correo y web usan el mismo dominio: <b>conitechperu.com</b>.</li>
<li>El QR guarda tu contacto completo (vCard) en el celular del cliente.</li></ul></div>
</div>
<div class="thumbs">""" + "".join(
    f'<div><img src="{p["slug"]}-anverso.png"><span>{i + 1:02d} · {p["nombre"]}</span></div>' for i, p in enumerate(P)) + """</div>
<div class="foot"><span>ConiTech · Software &amp; Automation</span><span>www.conitechperu.com</span></div></section>"""
pages.append(cover)

for i, p in enumerate(P):
    s = p["slug"]
    ec = edge_color(s)
    thick = ", ".join(f"{0.12 * (k + 1):.2f}mm {0.18 * (k + 1):.2f}mm 0 {ec}" for k in range(4))
    sw = "".join(f'<div><i style="background:{h}"></i><b>{n}</b><small>{h}<br>CMYK {cmyk(h)}</small></div>' for n, h in p["paleta"])
    razones = "".join(f"<li>{r}</li>" for r in p["razones"])
    pages.append(f"""<section class="pg">
<div class="kick">Propuesta {i + 1:02d}</div><h1>{p['nombre']}</h1><p class="lead">{p['concepto']}</p>
<div class="grid">
<div><div class="flat"><div class="lab">Anverso · diseño plano</div><img src="{s}-anverso.png"></div>
<div class="flat"><div class="lab">Reverso · diseño plano</div><img src="{s}-reverso.png"></div></div>
<div><div class="lab">Mockup ilustrativo</div>
<div class="mock"><div class="card c1" style="background-image:url({s}-reverso.png);box-shadow:{thick},0 6mm 8mm rgba(0,0,0,.55)"></div>
<div class="card c2" style="background-image:url({s}-anverso.png);box-shadow:{thick},0 6mm 8mm rgba(0,0,0,.55)"></div><div class="shade"></div></div>
<div class="info"><div><div class="lab">Paleta</div><div class="sw">{sw}</div>
<div class="lab" style="margin-top:4mm">Tipografías</div><div class="txt"><p>{p['fuentes']}</p></div></div>
<div><div class="lab">Justificación</div><ul class="r">{razones}</ul>
<div class="lab" style="margin-top:4mm">Papel y acabados</div><div class="txt"><p>{p['acabados']}</p></div></div></div>
</div></div>
<div class="foot"><span>ConiTech · Propuesta {i + 1:02d} de 05</span><span>Archivo de imprenta: {s}-imprenta.pdf</span></div></section>""")

ph = os.path.join(BASE, "presentacion.html")
with open(ph, "w", encoding="utf-8") as f:
    f.write(f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>ConiTech – Propuestas de tarjeta</title>{FONTS}'
            f'<style>{PCSS}</style></head><body>{"".join(pages)}</body></html>')
ppdf = os.path.join(BASE, "ConiTech-propuestas-tarjeta.pdf")
print_pdf(ph, ppdf)
d = fitz.open(ppdf)
for i, pg in enumerate(d):
    pg.get_pixmap(dpi=110).save(os.path.join(BASE, f"lamina-{i:02d}.png"))
print("presentacion", len(d), "paginas")
