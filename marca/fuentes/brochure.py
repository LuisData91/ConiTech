"""Brochure comercial ConiTech (A4 vertical, 7 páginas) para enviar a prospectos por correo/WhatsApp.

Salida en C:\\ConiTech\\marca\\brochure\\
  - brochure.html                 (fuente editable que imprime Edge)
  - ConiTech-Brochure.pdf         (PDF liviano, enlaces clicables)
  - paginas/pagina-N.png          (vista previa de cada página)
Contenido tomado de la web (Web_ConiTech/index.html). Uso: python -I brochure.py
"""
import os, shutil, subprocess, time
import fitz  # pymupdf
from PIL import Image

RAIZ = r"C:\ConiTech"
BASE = os.path.join(RAIZ, "marca", "brochure")
IMG = os.path.join(BASE, "img")
WEB_IMG = os.path.join(RAIZ, "Web_ConiTech", "assets", "img")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
os.makedirs(IMG, exist_ok=True)
os.makedirs(os.path.join(BASE, "paginas"), exist_ok=True)

NOMBRE = "Luis Angel Apaza Quispe"
CARGO = "Fundador"
TEL = "+51 941 393 854"
MAIL = "luis.apaza@conitechperu.com"
WEB = "www.conitechperu.com"
WA = "https://wa.me/51941393854?text=Hola%20ConiTech%2C%20vi%20su%20brochure%20y%20quiero%20contarles%20sobre%20un%20proceso%20de%20mi%20negocio."

# ---------------------------------------------------------------- imágenes livianas
for f in os.listdir(os.path.join(WEB_IMG, "capturas")):
    im = Image.open(os.path.join(WEB_IMG, "capturas", f)).convert("RGB")
    im.thumbnail((1200, 1200), Image.LANCZOS)
    im.save(os.path.join(IMG, f.replace(".webp", ".jpg")), quality=84, optimize=True, progressive=True)
for f in os.listdir(os.path.join(WEB_IMG, "clientes")):
    Image.open(os.path.join(WEB_IMG, "clientes", f)).convert("RGB").save(
        os.path.join(IMG, f.replace(".webp", ".jpg")), quality=90, optimize=True)


# ---------------------------------------------------------------- piezas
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


def logo(dark=False, gid="lg"):
    c1, c2 = ("#FFFFFF", "#60A5FA") if dark else ("#0B1E3F", "#1D4ED8")
    return (f'<div class="logo"><span class="ico">{icon(dark, gid)}</span>'
            f'<span class="wm" style="color:{c1}">Coni<span style="color:{c2}">Tech</span></span></div>')


# iconos de línea (24x24, trazo)
I = {
    "viaticos": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/><path d="M8 6V4h8v2"/>',
    "conciliacion": '<path d="M4 7h13l-3-3M20 17H7l3 3"/>',
    "matricula": '<path d="M3 9l9-5 9 5-9 5-9-5z"/><path d="M7 11v5c3 2 7 2 10 0v-5"/>',
    "whatsapp": '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7L4 20z"/><path d="M9 9.5c.5 2 2.5 4 4.5 4.5"/>',
    "inventario": '<path d="M3 8l9-5 9 5v8l-9 5-9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "bots": '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 16h6"/>',
    "bi": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "web": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M7 6.5h.01M10 6.5h.01"/>',
    "movil": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    "integra": '<path d="M9 7H6a4 4 0 0 0 0 8h3M15 7h3a4 4 0 0 1 0 8h-3M8 11h8"/>',
    "medida": '<path d="M14.5 4.5l5 5L9 20H4v-5L14.5 4.5z"/><path d="M12 7l5 5"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "x": '<path d="M7 7l10 10M17 7L7 17"/>',
    "tel": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
}


def ico(name, cls="i"):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{I[name]}</svg>')


def pie(n, dark=False):
    return (f'<div class="pie{" dk" if dark else ""}"><span>{logo(dark, f"pl{n}")}</span>'
            f'<span>{WEB}</span><span class="num">{n:02d}</span></div>')


def head(eyebrow, h2, intro=""):
    return (f'<div class="eyebrow">{eyebrow}</div><h2>{h2}</h2>'
            + (f'<p class="intro">{intro}</p>' if intro else ""))


SOLUCIONES = [
    ("viaticos", "Viáticos y rendiciones", "Solicitud de anticipos, registro de comprobantes y aprobación por niveles. Se acabó perseguir sobres y hojas de Excel."),
    ("conciliacion", "Conciliación bancaria", "Importa el extracto y cruza automáticamente con tus cobros y pagos. Revisas solo las diferencias."),
    ("matricula", "Registro de matrícula", "Matrícula en línea con control de vacantes, documentos, pagos y datos del apoderado."),
    ("whatsapp", "Mensajes masivos de WhatsApp", "Campañas personalizadas con el nombre, monto o fecha de cada contacto: cobranzas, avisos y promociones."),
    ("inventario", "Inventario y facturación electrónica", "Stock por almacén, alertas de reposición y facturas y boletas electrónicas validadas por SUNAT."),
    ("bots", "Bots y automatizaciones", "Robots que descargan reportes, registran datos y envían correos y avisos. Tareas que se hacen solas, 24/7."),
    ("bi", "Reportes en BI", "Tableros gerenciales con tus indicadores clave, actualizados automáticamente, para decidir con datos."),
    ("web", "Páginas web", "Sitios rápidos, adaptados a celulares y conectados a WhatsApp, catálogos, reservas o formularios."),
]

DESARROLLOS = [
    ("viaticos", "Viáticos y rendiciones", "Controla cada anticipo desde que se entrega hasta que se rinde y aprueba.",
     ["Registro de facturas, boletas y declaraciones juradas", "Aprobación: colaborador, jefe y contabilidad",
      "Cálculo automático de saldos a devolver o reembolsar", "Anticipos pendientes por colaborador"]),
    ("conciliacion", "Conciliación bancaria", "De días de revisión manual a minutos.",
     ["Importación del extracto bancario en Excel", "Cruce automático con cobros, pagos y planillas",
      "Detección de diferencias, comisiones e ITF", "Historial por cuenta y periodo"]),
    ("whatsapp", "Mensajes masivos de WhatsApp", "Comunicación directa y personalizada con cientos de contactos.",
     ["Variables por contacto: nombre, monto, fecha", "Listas de contactos y envíos programados",
      "Reporte de entregados, leídos y respuestas", "Ideal para cobranza, avisos y promociones"]),
    ("reportes-bi", "Reportes en BI", "La información de tu negocio, clara y en un solo tablero.",
     ["Indicadores clave para gerencia", "Filtros por periodo, sede y línea de negocio",
      "Actualización automática desde tus sistemas", "Comparativos contra metas y periodos anteriores"]),
    ("matricula", "Registro de matrícula", "Matrícula ordenada, sin colas ni fichas en papel.",
     ["Formulario por pasos: alumno, apoderado, grado y pago", "Control de vacantes por nivel y sección",
      "Checklist de documentos requeridos", "Seguimiento de pagos pendientes"]),
    ("inventario-facturacion", "Inventario y facturación electrónica", "Vende, factura y controla tu stock en un solo lugar.",
     ["Facturas y boletas electrónicas con envío a SUNAT", "PDF, XML y CDR descargables o por WhatsApp",
      "Stock por almacén con alertas de mínimo", "Indicadores de ventas del día"]),
    ("bots", "Bots y automatizaciones", "Tu equipo deja de copiar y pegar; el bot lo hace por ellos.",
     ["Descarga de reportes de portales web y bancos", "Registro automático en tu ERP o en Excel",
      "Envío de resúmenes por correo y WhatsApp", "Registro de cada ejecución y reintentos"]),
    ("paginas-web", "Páginas web", "Tu negocio presente en internet y generando contactos.",
     ["Diseño adaptable a celular, tablet y PC", "Botón de WhatsApp y formularios de contacto",
      "Catálogo, reservas o pagos en línea", "Optimizada para aparecer en Google"]),
]

PASOS = [
    ("Diagnóstico", "Nos reunimos con las áreas involucradas y mapeamos el proceso actual, sus tiempos y sus puntos de dolor."),
    ("Propuesta y diseño", "Te presentamos la solución, el alcance por etapas y las pantallas para que las valides antes de programar."),
    ("Desarrollo por etapas", "Entregas parciales y funcionales. Pruebas con tu equipo y ajustes sobre la marcha."),
    ("Implementación y soporte", "Puesta en marcha, capacitación a los usuarios y acompañamiento para seguir mejorando."),
]

FAQ = [
    ("¿Cuánto tiempo toma desarrollar una solución?", "Depende del alcance. Después del diagnóstico te entregamos un plan por etapas con plazos claros, para que empieces a usar las primeras funciones lo antes posible."),
    ("¿Puede integrarse con los sistemas que ya uso?", "Sí. Podemos conectarnos con tu ERP, hojas de Excel, bancos, SUNAT, WhatsApp y otras plataformas, o automatizar las tareas entre ellas."),
    ("¿Qué pasa si mi proceso cambia más adelante?", "La solución está hecha a tu medida, así que puede evolucionar. Ajustamos y agregamos módulos a medida que tu negocio lo necesita."),
    ("¿Capacitan a mi equipo?", "Sí. La implementación incluye capacitación a los usuarios de cada área y acompañamiento durante la puesta en marcha."),
    ("¿Trabajan solo con empresas grandes?", "No. Trabajamos con pymes, colegios, centros de formación y emprendedores. Lo importante es el proceso que quieres mejorar."),
]

CLIENTES = ["pamer", "colegio-alamo", "construaprende", "grupo-drassa"]


def captura(img, cls="cap"):
    return (f'<div class="{cls}"><div class="bar"><i></i><i></i><i></i></div>'
            f'<img src="img/{img}.jpg" alt=""></div>')


# ---------------------------------------------------------------- páginas
p1 = f"""
<section class="pg cover">
  <div class="glow"></div>
  <div class="ctop">{logo(True, "c1")}<span class="tag">Software &amp; Automation</span></div>
  <div class="eyebrow lt">Desarrollo a medida · Automatización</div>
  <h1>No vendemos un sistema.<br><span class="or">Construimos la solución</span><br>que tu negocio necesita.</h1>
  <p class="lead">Primero conocemos cómo trabaja cada área de tu empresa, sus procesos y sus problemas reales.
  Recién después diseñamos y desarrollamos la herramienta que encaja con tu forma de trabajar, no al revés.</p>
  <div class="shots">
    {captura("reportes-bi", "cap back")}
    {captura("viaticos", "cap front")}
    <div class="badge"><span class="bk">{ico("check")}</span><div><b>Hecho a tu medida</b><small>Cada módulo se adapta a tu proceso</small></div></div>
  </div>
  <div class="chips">
    <span><i></i>Análisis de procesos por área</span><span><i></i>Desarrollo por etapas</span><span><i></i>Capacitación y soporte</span>
  </div>
  <div class="cfoot"><span>{WEB}</span><span>WhatsApp {TEL}</span><span>{MAIL}</span></div>
</section>"""

p2 = f"""
<section class="pg">
  {head("Nuestro enfoque", "Cada negocio es una realidad distinta",
        "Un software genérico te obliga a cambiar tu forma de trabajar. Nosotros hacemos lo contrario: estudiamos tus procesos y construimos una solución que los ordena, los acelera y los automatiza.")}
  <div class="vs">
    <div class="col gen"><h3>Software genérico</h3><ul>
      <li>{ico("x")}Te adaptas al sistema, aunque no encaje con tu operación.</li>
      <li>{ico("x")}Pagas por funciones que nunca usarás.</li>
      <li>{ico("x")}Los procesos especiales siguen en Excel y papel.</li>
      <li>{ico("x")}Soporte lejano que no conoce tu negocio.</li></ul></div>
    <div class="col cono"><h3>Solución {logo(True, "vs")}</h3><ul>
      <li>{ico("check")}El sistema se adapta a tus procesos y a cada área.</li>
      <li>{ico("check")}Solo desarrollamos lo que realmente necesitas.</li>
      <li>{ico("check")}Automatizamos las tareas repetitivas de punta a punta.</li>
      <li>{ico("check")}Te acompañamos y el sistema crece con tu negocio.</li></ul></div>
  </div>
  <div class="pilares">
    <div><span class="n">01</span><h4>Entendemos tu proceso</h4><p>Conversamos con cada área: finanzas, operaciones, ventas, secretaría. Identificamos dónde se pierde tiempo y dinero.</p></div>
    <div><span class="n">02</span><h4>Diseñamos contigo</h4><p>Validas pantallas y flujos antes de programar. Así el resultado es lo que tu equipo usa de verdad.</p></div>
    <div><span class="n">03</span><h4>Evoluciona contigo</h4><p>Entregamos por etapas y seguimos mejorando el sistema a medida que tu negocio cambia y crece.</p></div>
  </div>
  <div class="quote"><span class="qbar"></span><p>El resultado: <b>procesos ordenados</b>, <b>menos tareas manuales</b> y <b>información a tiempo</b> para decidir.</p></div>
  {pie(2)}
</section>"""

tarjetas = "".join(f'<div class="sol"><span class="si">{ico(k)}</span><h4>{t}</h4><p>{d}</p></div>' for k, t, d in SOLUCIONES)
p3 = f"""
<section class="pg">
  {head("Soluciones", "Lo que podemos construir para tu empresa",
        "Módulos que ya hemos desarrollado e implementado. Cada uno se personaliza según las reglas, documentos y flujos de tu negocio.")}
  <div class="sols">{tarjetas}</div>
  <div class="tambien">
    <div class="tt">También desarrollamos</div>
    <div class="ti"><span>{ico("movil")}Aplicaciones móviles</span><span>{ico("medida")}Software a medida</span><span>{ico("integra")}Integraciones con ERP, bancos y SUNAT</span></div>
  </div>
  <div class="cta">
    <div><h4>¿Tu necesidad no está en la lista?</h4>
    <p>Todo lo que tu negocio necesite se puede implementar. Cuéntanos el proceso que hoy te quita tiempo y te proponemos cómo resolverlo.</p></div>
    <a class="btn" href="{WA}">{ico("whatsapp")}Escríbenos al 941 393 854</a>
  </div>
  {pie(3)}
</section>"""


def bloque_des(d):
    img, t, sub, items = d
    lis = "".join(f"<li>{ico('check')}{x}</li>" for x in items)
    return f'<div class="des">{captura(img)}<h4>{t}</h4><p class="sub">{sub}</p><ul>{lis}</ul></div>'


p4 = f"""
<section class="pg">
  {head("Desarrollos realizados", "Así se ven nuestras soluciones",
        "Pantallas de los módulos que hemos desarrollado. Los datos mostrados son de ejemplo para proteger la información de nuestros clientes.")}
  <div class="dess">{"".join(bloque_des(d) for d in DESARROLLOS[:4])}</div>
  {pie(4)}
</section>"""

p5 = f"""
<section class="pg">
  {head("Desarrollos realizados", "Más soluciones en marcha")}
  <div class="dess">{"".join(bloque_des(d) for d in DESARROLLOS[4:])}</div>
  {pie(5)}
</section>"""

pasos = "".join(f'<div class="paso"><span class="pn">{i + 1:02d}</span><div><h4>{t}</h4><p>{d}</p></div></div>'
                for i, (t, d) in enumerate(PASOS))
logos = "".join(f'<div class="cl"><img src="img/{c}.jpg" alt=""></div>' for c in CLIENTES)
p6 = f"""
<section class="pg">
  {head("Cómo trabajamos", "Del problema a la solución, paso a paso",
        "Un método claro para que sepas en todo momento qué se está construyendo y por qué.")}
  <div class="pasos">{pasos}</div>
  <div class="clientes">
    <div class="eyebrow">Clientes</div>
    <h3>Han confiado en nosotros</h3>
    <p class="intro sm">Colegios, centros de capacitación y empresas que hoy trabajan con soluciones hechas a su medida.</p>
    <div class="cls">{logos}</div>
  </div>
  {pie(6)}
</section>"""

faq = "".join(f'<div class="q"><h4>{q}</h4><p>{a}</p></div>' for q, a in FAQ)
p7 = f"""
<section class="pg last">
  <div class="top">
    {head("Preguntas frecuentes", "Antes de empezar")}
    <div class="faq">{faq}</div>
  </div>
  <div class="contacto">
    <div class="glow2"></div>
    <div class="cc">
      <div class="eyebrow lt">Contacto</div>
      <h2>Cuéntanos qué proceso<br>quieres mejorar</h2>
      <p class="lead sm">La primera conversación es para entender tu negocio. <b>Sin compromiso.</b></p>
      <div class="persona"><b>{NOMBRE}</b><span>{CARGO} · ConiTech</span></div>
      <div class="datos">
        <a href="{WA}">{ico("whatsapp")}<span><small>WhatsApp</small>{TEL}</span></a>
        <a href="mailto:{MAIL}">{ico("mail")}<span><small>Correo</small>{MAIL}</span></a>
        <a href="https://{WEB}">{ico("globe")}<span><small>Web</small>{WEB}</span></a>
      </div>
    </div>
    <div class="qrbox"><div class="qr" data-fg="#0B1E3F"></div><small>Escanea y escríbenos<br>por WhatsApp</small></div>
    <div class="cbrand">{logo(True, "c7")}<span>Software &amp; Automation · Soluciones a medida para tu negocio</span></div>
  </div>
</section>"""

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font-family: 'Inter', 'Segoe UI', Arial, sans-serif; color: #0B1E3F; font-size: 10pt; line-height: 1.5; }
h1, h2, h3, h4, .wm, .n, .pn { font-family: 'Space Grotesk', 'Segoe UI', sans-serif; }
a { color: inherit; text-decoration: none; }
.pg { width: 210mm; height: 297mm; position: relative; overflow: hidden; padding: 18mm 18mm 22mm; page-break-after: always; background: #fff; }
.pg:last-child { page-break-after: auto; }
.logo { display: inline-flex; align-items: center; gap: 2.2mm; }
.logo .ico svg { width: 9mm; height: 9mm; display: block; }
.wm { font-weight: 700; font-size: 17pt; letter-spacing: -.02em; line-height: 1; }
.eyebrow { font-size: 8.5pt; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: #1D4ED8; display: flex; align-items: center; gap: 3mm; }
.eyebrow::before { content: ""; width: 8mm; height: 2px; background: #F97316; }
.eyebrow.lt { color: #60A5FA; }
h2 { font-size: 24pt; line-height: 1.12; letter-spacing: -.02em; margin: 3mm 0 3mm; font-weight: 700; }
.intro { color: #475569; font-size: 10.5pt; max-width: 160mm; }
.intro.sm { font-size: 9.5pt; }
.i { width: 4.2mm; height: 4.2mm; flex: none; }
/* pie */
.pie { position: absolute; left: 18mm; right: 18mm; bottom: 10mm; display: flex; justify-content: space-between; align-items: center; border-top: 1px solid #E2E8F0; padding-top: 3.5mm; font-size: 8pt; color: #64748B; }
.pie .logo .ico svg { width: 5.5mm; height: 5.5mm; } .pie .wm { font-size: 10.5pt; }
.pie .num { font-family: 'Space Grotesk'; font-weight: 700; color: #F97316; font-size: 10pt; }
/* portada */
.cover { background: #0B1220; color: #fff; padding: 18mm 18mm 0; }
.cover .glow { position: absolute; inset: 0; background:
  radial-gradient(70% 45% at 85% 62%, rgba(29,78,216,.45), transparent 70%),
  radial-gradient(50% 35% at 0% 0%, rgba(59,130,246,.18), transparent 70%),
  linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px) 0 0/10mm 10mm,
  linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px) 0 0/10mm 10mm; }
.cover > * { position: relative; }
.ctop { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20mm; }
.ctop .logo .ico svg { width: 11mm; height: 11mm; } .ctop .wm { font-size: 21pt; }
.ctop .tag { font-size: 8.5pt; letter-spacing: .12em; text-transform: uppercase; color: #94A3B8; }
h1 { font-size: 37pt; line-height: 1.06; letter-spacing: -.03em; margin: 5mm 0 6mm; font-weight: 700; }
.or { color: #F97316; }
.lead { color: #CBD5E1; font-size: 11pt; max-width: 128mm; line-height: 1.6; }
.lead.sm { font-size: 10pt; }
.shots { position: relative; height: 92mm; margin-top: 11mm; }
.cap { border-radius: 2.2mm; overflow: hidden; background: #fff; box-shadow: 0 6mm 14mm rgba(0,0,0,.35); border: 1px solid rgba(255,255,255,.12); }
.cap .bar { height: 4.2mm; background: #E2E8F0; display: flex; align-items: center; gap: 1.2mm; padding-left: 2.5mm; }
.cap .bar i { width: 1.6mm; height: 1.6mm; border-radius: 50%; background: #F87171; }
.cap .bar i:nth-child(2) { background: #FBBF24; } .cap .bar i:nth-child(3) { background: #34D399; }
.cap img { display: block; width: 100%; }
.shots .back { position: absolute; right: 0; top: 0; width: 112mm; opacity: .85; }
.shots .front { position: absolute; left: 6mm; top: 22mm; width: 120mm; }
.badge { position: absolute; right: 4mm; bottom: -2mm; background: #fff; color: #0B1E3F; border-radius: 3mm; padding: 3.5mm 5mm; display: flex; gap: 3.5mm; align-items: center; box-shadow: 0 4mm 10mm rgba(0,0,0,.3); }
.badge .bk { width: 9mm; height: 9mm; border-radius: 2mm; background: #F97316; color: #fff; display: grid; place-items: center; }
.badge .bk .i { width: 5mm; height: 5mm; }
.badge b { display: block; font-size: 10.5pt; } .badge small { color: #475569; font-size: 8.5pt; }
.chips { display: flex; gap: 7mm; margin-top: 14mm; font-size: 9.5pt; color: #E2E8F0; }
.chips i { display: inline-block; width: 2mm; height: 2mm; background: #F97316; border-radius: .4mm; margin-right: 2mm; vertical-align: middle; }
.cfoot { position: absolute; left: 0; right: 0; bottom: 0; padding: 6mm 18mm; display: flex; justify-content: space-between; font-size: 9pt; color: #94A3B8; border-top: 1px solid rgba(255,255,255,.08); background: rgba(11,18,32,.6); }
/* enfoque */
.vs { display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; margin-top: 10mm; }
.col { border-radius: 3.5mm; padding: 7mm 7mm 6mm; }
.col h3 { font-size: 13.5pt; margin-bottom: 4mm; display: flex; align-items: center; gap: 2.5mm; }
.col.gen { background: #F1F5F9; color: #475569; } .col.gen h3 { color: #64748B; }
.col.cono { background: linear-gradient(140deg, #0B2A5B, #1E40AF); color: #fff; }
.col.cono .logo .ico svg { width: 6mm; height: 6mm; } .col.cono .wm { font-size: 13.5pt; }
.col ul { list-style: none; display: grid; gap: 3.2mm; font-size: 9.8pt; }
.col li { display: flex; gap: 2.5mm; align-items: flex-start; }
.col.gen .i { color: #94A3B8; margin-top: .4mm; } .col.cono .i { color: #F97316; margin-top: .4mm; }
.pilares { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6mm; margin-top: 12mm; }
.pilares > div { border-top: 2px solid #E2E8F0; padding-top: 5mm; }
.n { font-size: 20pt; font-weight: 700; color: #F97316; line-height: 1; }
.pilares h4 { font-size: 12pt; margin: 3mm 0 2mm; } .pilares p { color: #475569; font-size: 9.3pt; }
.quote { margin-top: 14mm; display: flex; gap: 5mm; align-items: center; background: #F8FAFC; border-radius: 3mm; padding: 7mm 8mm; }
.qbar { width: 1.2mm; align-self: stretch; background: #F97316; border-radius: 1mm; }
.quote p { font-family: 'Space Grotesk'; font-size: 14pt; line-height: 1.35; color: #0B1E3F; } .quote b { color: #1D4ED8; }
/* soluciones */
.sols { display: grid; grid-template-columns: repeat(2, 1fr); gap: 3.5mm; margin-top: 6mm; }
.sol { border: 1px solid #E2E8F0; border-radius: 3mm; padding: 3.6mm 4.5mm 3.6mm 17mm; position: relative; }
.sol .si { position: absolute; left: 4.5mm; top: 4mm; width: 9.5mm; height: 9.5mm; border-radius: 2.5mm; background: #EFF6FF; color: #1D4ED8; display: grid; place-items: center; }
.sol .si .i { width: 5.2mm; height: 5.2mm; }
.sol h4 { font-size: 11pt; margin-bottom: 1mm; } .sol p { font-size: 8.6pt; color: #475569; line-height: 1.45; }
.tambien { margin-top: 4.5mm; display: flex; align-items: center; gap: 6mm; padding: 4.5mm 6mm; border-radius: 3mm; background: #F8FAFC; }
.tt { font-size: 8.5pt; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #64748B; white-space: nowrap; }
.ti { display: flex; gap: 6mm; flex-wrap: wrap; font-size: 9.5pt; font-weight: 600; color: #0B1E3F; }
.ti span { display: inline-flex; align-items: center; gap: 1.8mm; } .ti .i { color: #F97316; }
.cta { margin-top: 4.5mm; display: flex; gap: 8mm; align-items: center; justify-content: space-between; border-radius: 3.5mm; padding: 5.5mm 7mm; background: linear-gradient(130deg, #0B2A5B, #1E40AF); color: #fff; }
.cta h4 { font-size: 14pt; margin-bottom: 1.5mm; } .cta p { font-size: 9.3pt; color: #CBD5E1; max-width: 100mm; }
.btn { background: #F97316; color: #fff; font-weight: 700; font-size: 10pt; border-radius: 2.5mm; padding: 3.8mm 5mm; display: inline-flex; gap: 2mm; align-items: center; white-space: nowrap; }
/* desarrollos */
.dess { display: grid; grid-template-columns: 1fr 1fr; gap: 7mm 8mm; margin-top: 6mm; }
.des .cap img { height: 46mm; object-fit: cover; object-position: left top; }
.des .cap { box-shadow: 0 2mm 6mm rgba(15,23,42,.12); border: 1px solid #E2E8F0; }
.des h4 { font-size: 12pt; margin: 3.5mm 0 .6mm; } .des .sub { color: #1D4ED8; font-size: 9pt; font-weight: 600; margin-bottom: 2.5mm; }
.des ul { list-style: none; display: grid; gap: 1.1mm; font-size: 8.6pt; color: #334155; }
.des li { display: flex; gap: 2mm; align-items: flex-start; } .des li .i { color: #F97316; width: 3.8mm; height: 3.8mm; margin-top: .4mm; }
/* cómo trabajamos */
.pasos { display: grid; gap: 0; margin-top: 9mm; position: relative; }
.pasos::before { content: ""; position: absolute; left: 7mm; top: 8mm; bottom: 8mm; width: 2px; background: #E2E8F0; }
.paso { display: flex; gap: 7mm; padding: 4mm 0; position: relative; }
.pn { width: 14mm; height: 14mm; flex: none; border-radius: 3.5mm; background: #0B2A5B; color: #fff; display: grid; place-items: center; font-weight: 700; font-size: 12pt; }
.paso:first-child .pn { background: #F97316; }
.paso h4 { font-size: 13pt; margin: 1mm 0 1mm; } .paso p { color: #475569; font-size: 9.6pt; max-width: 135mm; }
.clientes { margin-top: 11mm; border-top: 1px solid #E2E8F0; padding-top: 9mm; }
.clientes h3 { font-size: 17pt; margin: 2.5mm 0 1.5mm; }
.cls { display: grid; grid-template-columns: repeat(4, 1fr); gap: 5mm; margin-top: 6mm; }
.cl { height: 24mm; border: 1px solid #E2E8F0; border-radius: 3mm; display: grid; place-items: center; padding: 3mm; }
.cl img { max-width: 100%; max-height: 17mm; }
/* última */
.last { padding: 0; }
.last .top { padding: 18mm 18mm 0; height: 140mm; }
.faq { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm 9mm; margin-top: 6mm; }
.q h4 { font-size: 10.5pt; margin-bottom: 1mm; } .q p { font-size: 8.8pt; color: #475569; line-height: 1.45; }
.contacto { position: absolute; left: 0; right: 0; bottom: 0; height: 157mm; background: #0B1220; color: #fff; padding: 16mm 18mm; }
.glow2 { position: absolute; inset: 0; background: radial-gradient(60% 60% at 90% 30%, rgba(29,78,216,.5), transparent 70%),
  linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px) 0 0/10mm 10mm, linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px) 0 0/10mm 10mm; }
.contacto > * { position: relative; }
.contacto h2 { font-size: 26pt; color: #fff; margin: 4mm 0 3mm; }
.persona { margin-top: 8mm; display: flex; flex-direction: column; }
.persona b { font-family: 'Space Grotesk'; font-size: 14pt; } .persona span { color: #94A3B8; font-size: 9.5pt; }
.datos { display: grid; gap: 3.5mm; margin-top: 6mm; }
.datos a { display: flex; gap: 3.5mm; align-items: center; font-size: 11pt; font-weight: 600; }
.datos .i { width: 9mm; height: 9mm; padding: 2mm; border-radius: 2.2mm; background: rgba(255,255,255,.08); color: #F97316; }
.datos small { display: block; font-size: 7.5pt; font-weight: 500; color: #94A3B8; letter-spacing: .08em; text-transform: uppercase; }
.qrbox { position: absolute; right: 18mm; top: 40mm; width: 44mm; text-align: center; }
.qr { background: #fff; border-radius: 3mm; padding: 4mm; }
.qr svg { display: block; width: 100%; height: auto; }
.qrbox small { display: block; margin-top: 3mm; color: #CBD5E1; font-size: 8.5pt; line-height: 1.4; }
.cbrand { position: absolute; left: 18mm; right: 18mm; bottom: 10mm; display: flex; justify-content: space-between; align-items: center; border-top: 1px solid rgba(255,255,255,.1); padding-top: 4mm; font-size: 8.5pt; color: #94A3B8; }
.cbrand .logo .ico svg { width: 6.5mm; height: 6.5mm; } .cbrand .wm { font-size: 12pt; }
"""

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700'
         '&family=Inter:wght@400;500;600;700&display=block" rel="stylesheet">')
QRLIB = '<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcode-generator/1.4.4/qrcode.min.js"></script>'
QRJS = f"""<script>
document.querySelectorAll('.qr').forEach(function (el) {{
  var q = qrcode(0, 'M'); q.addData({WA!r}); q.make();
  el.innerHTML = q.createSvgTag({{cellSize: 4, margin: 0, scalable: true}});
  el.querySelectorAll('path').forEach(function (p) {{ if (p.getAttribute('fill') !== '#ffffff' && p.getAttribute('fill') !== 'white') p.setAttribute('fill', el.getAttribute('data-fg')); }});
}});
</script>"""

html = (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>ConiTech · Brochure</title>{FONTS}{QRLIB}'
        f'<style>{CSS}</style></head><body>{p1}{p2}{p3}{p4}{p5}{p6}{p7}{QRJS}</body></html>')
hp = os.path.join(BASE, "brochure.html")
with open(hp, "w", encoding="utf-8") as f:
    f.write(html)

pdf = os.path.join(BASE, "ConiTech-Brochure.pdf")
if os.path.exists(pdf):
    os.remove(pdf)
subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                f"--print-to-pdf={pdf}", "file:///" + hp.replace("\\", "/")], capture_output=True)
last, t0 = -1, time.time()
while time.time() - t0 < 90:
    if os.path.exists(pdf):
        s = os.path.getsize(pdf)
        if s > 0 and s == last:
            break
        last = s
    time.sleep(1.5)

d = fitz.open(pdf)
for i, pg in enumerate(d):
    pg.get_pixmap(dpi=80).save(os.path.join(BASE, "paginas", f"pagina-{i + 1}.png"))
print("paginas", len(d), "tamaño KB", os.path.getsize(pdf) // 1024)
