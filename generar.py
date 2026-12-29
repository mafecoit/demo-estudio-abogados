"""Crea la web completa a partir de datos.json.

Uso:  python generar.py
      python generar.py otro-cliente.json carpeta-de-salida

No necesita instalar nada aparte de Python 3.8 o superior.
"""
import json
import shutil
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).resolve().parent
ICONO_WA = (
    '<svg class="whatsapp-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3.516 3.516c4.686-4.686 '
    "12.284-4.686 16.97 0s4.686 12.283 0 16.97a12 12 0 0 1-13.754 2.299l-5.814.735a.392.392 0 0 1-.438-.44"
    "l.748-5.788A12 12 0 0 1 3.517 3.517zm3.61 17.043.3.158a9.85 9.85 0 0 0 11.534-1.758c3.843-3.843 3.843"
    "-10.074 0-13.918s-10.075-3.843-13.918 0a9.85 9.85 0 0 0-1.747 11.554l.16.303-.51 3.942a.196.196 0 0 0 "
    ".219.22zm6.534-7.003-.933 1.164a9.84 9.84 0 0 1-3.497-3.495l1.166-.933a.79.79 0 0 0 .23-.94L9.561 6.96"
    "a.79.79 0 0 0-.924-.445l-2.023.524a.797.797 0 0 0-.588.88 11.754 11.754 0 0 0 10.005 10.005.797.797 0 "
    '0 0 .88-.587l.525-2.023a.79.79 0 0 0-.445-.923L14.6 13.327a.79.79 0 0 0-.94.23z"/></svg>'
)


def leer_datos(ruta):
    try:
        return json.loads(ruta.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"No encuentro el archivo {ruta}")
    except json.JSONDecodeError as error:
        sys.exit(
            f"Hay un error de escritura en {ruta.name}, línea {error.lineno}. "
            "Suele ser una coma o una comilla que falta ahí o en la línea anterior."
        )


def rgb(color):
    c = color.lstrip("#")
    if len(c) != 6:
        sys.exit(f'El color "{color}" debe tener el formato #RRGGBB')
    return [int(c[i : i + 2], 16) for i in (0, 2, 4)]


def mezclar(color, otro, parte):
    return "#" + "".join(f"{round(a * (1 - parte) + b * parte):02X}" for a, b in zip(rgb(color), rgb(otro)))


def contraste_con_blanco(color):
    v = [x / 255 for x in rgb(color)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 1.05 / (0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2] + 0.05)


class Sitio:
    def __init__(self, datos, salida):
        self.d = datos
        self.salida = salida
        self.e = datos["estudio"]
        self.a = datos["abogado"]
        self.c = datos["contacto"]
        self.areas = datos["areas"]
        self.demo = bool(datos.get("demo"))
        self.nombre = f'{self.e["nombre"]} {self.e["complemento"]}'.strip()
        self.wa = "".join(x for x in self.c["whatsapp"] if x.isdigit())
        if len(self.wa) == 9:  # celular peruano sin código de país
            self.wa = "51" + self.wa
        self.dominio = self.e["dominio"].strip().rstrip("/")
        if self.dominio and not self.dominio.startswith("http"):
            self.dominio = "https://" + self.dominio
        self.paginas = []

    # ---------- piezas ----------
    def enlace_wa(self, texto="Hola, quisiera hacer una consulta legal."):
        return f"https://wa.me/{self.wa}?text={quote(texto)}"

    def marca(self, r):
        if self.e["logo"]:
            return f'<img src="{r}imagenes/{escape(self.e["logo"])}" alt="{escape(self.nombre)}">'
        return (
            f'<span class="wordmark"><b aria-hidden="true">{escape(self.e["iniciales"])}</b>'
            f'<span>{escape(self.e["nombre"])}<small>{escape(self.e["complemento"])}</small></span></span>'
        )

    def preguntas(self, lista):
        filas = "".join(
            f'<div class="faq-item"><button class="faq-question" type="button"><span>{escape(p)}</span><b aria-hidden="true">+</b></button>'
            f'<div class="faq-answer"><p>{escape(x)}</p></div></div>\n'
            for p, x in lista
        )
        return f'<div class="faq-list reveal">\n{filas}</div>'

    def tarjetas(self):
        filas = []
        for n, area in enumerate(self.areas, 1):
            filas.append(
                f'<a class="card area-card reveal" href="areas/{area["archivo"]}.html">'
                f'<span class="area-card-media"><img src="imagenes/{escape(area["imagen"])}" alt="" width="1408" height="768" loading="lazy" decoding="async"></span>'
                f'<div class="area-card-body"><span class="card-index">{n:02d}</span><div class="card-content"><h3>{escape(area["nombre"])}</h3>'
                f'<p>{escape(area["resumen"])}</p></div><span class="card-link">Ver servicios →</span></div></a>'
            )
        return '<div class="cards">\n' + "\n".join(filas) + "\n</div>"

    def llamada(self, r=""):
        return (
            '<section class="section white"><div class="container"><div class="cta reveal"><div><h2>¿Necesitas orientación legal?</h2>'
            f'<p>{escape(self.c["respuesta"])}</p></div><a class="btn btn-light" href="{r}contacto.html">Solicitar consulta →</a></div></div></section>'
        )

    def ficha(self):
        """Foto del abogado o, si todavía no hay, una ficha con sus datos."""
        a = self.a
        if a["foto_perfil"]:
            return f'<div class="profile-page-photo reveal"><img src="imagenes/{escape(a["foto_perfil"])}" alt="{escape(a["nombre"])}" loading="lazy" decoding="async"></div>'
        siglas = "".join(x[0] for x in a["nombre"].split() if not x.endswith("."))[:2].upper()
        datos = "".join(f"<li>{escape(x)}</li>" for x in (a["colegiatura"], a["experiencia"]) if x)
        nota = "<small>Este espacio es para la fotografía profesional del abogado.</small>" if self.demo else ""
        return f'<div class="ficha reveal"><b aria-hidden="true">{escape(siglas)}</b><div><strong>{escape(a["nombre"])}</strong><ul>{datos}</ul></div>{nota}</div>'

    def datos_google(self):
        info = {
            "@context": "https://schema.org",
            "@type": "LegalService",
            "name": self.nombre,
            "telephone": self.c["telefono"],
            "email": self.c["correo"],
            "address": {
                "@type": "PostalAddress",
                "streetAddress": self.c["direccion"],
                "addressLocality": self.e["ciudad"],
                "addressRegion": self.e["region"],
                "addressCountry": "PE",
            },
            "knowsAbout": [x["nombre"] for x in self.areas],
        }
        if self.dominio:
            info["url"] = self.dominio
        texto = json.dumps(info, ensure_ascii=False).replace("<", "\\u003c")
        return f'<script type="application/ld+json">{texto}</script>'

    # ---------- página completa ----------
    def pagina(self, archivo, titulo, descripcion, cuerpo, extra=""):
        r = "../" * archivo.count("/")
        menu = [("index.html", "Inicio"), ("areas.html", "Áreas de práctica"), ("estudio.html", "El estudio"), ("preguntas.html", "Preguntas frecuentes")]
        actual = "areas.html" if archivo.startswith("areas/") else archivo
        enlaces = "".join(
            f'<a href="{r}{f}"' + (' class="active" aria-current="page"' if f == actual else "") + f">{t}</a>" for f, t in menu
        )
        t, desc = escape(titulo), escape(descripcion)
        url = f'{self.dominio}/{"" if archivo == "index.html" else archivo}'
        imagen = f"{self.dominio}/imagenes/vista-previa.jpg" if self.dominio else f"{r}imagenes/vista-previa.jpg"
        meta = ""
        if self.dominio:
            meta += f'<link rel="canonical" href="{escape(url)}">\n<meta property="og:url" content="{escape(url)}">\n'
        if self.demo:
            meta += '<meta name="robots" content="noindex">\n'
        barra = ""
        if self.demo:
            autor = self.d["autor_web"]
            num = "".join(x for x in autor["whatsapp"] if x.isdigit())
            num = "51" + num if len(num) == 9 else num
            if num:
                mensaje = quote("Hola, vi la web de demostración y quiero una para mi estudio.")
                der = f'<a class="autor" href="https://wa.me/{num}?text={mensaje}" target="_blank" rel="noopener">Quiero una web así</a>'
            else:
                der = f'<span class="autor">Diseño web: {escape(autor["nombre"])}</span>'
            barra = f'<div class="demo-bar"><div class="container"><span>Web de demostración, datos ficticios</span>{der}</div></div>'
        areas_pie = "".join(f'<a href="{r}areas/{x["archivo"]}.html">{escape(x["nombre"])}</a>' for x in self.areas)
        registro = f'<span>{escape(self.a["nombre"])}, {escape(self.a["colegiatura"])}</span>' if self.a["colegiatura"] else ""
        html = f"""<!doctype html>
<html lang="es-PE">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="{self.d["colores"]["principal"]}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{desc}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_PE">
<meta property="og:image" content="{escape(imagen)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
{meta}<link rel="icon" href="{r}imagenes/icono.svg" type="image/svg+xml">
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="{r}css/colores.css"><link rel="stylesheet" href="{r}css/styles.css">
{extra}</head>
<body>
<header class="site-header">{barra}
<div class="container header-inner">
<a class="brand" href="{r}index.html" aria-label="{escape(self.nombre)}, inicio">{self.marca(r)}</a>
<nav class="nav" id="primary-nav" aria-label="Navegación principal">{enlaces}<a class="btn btn-primary" href="{r}contacto.html">Solicitar consulta</a></nav>
<button class="menu-toggle" type="button" aria-label="Abrir menú" aria-controls="primary-nav" aria-expanded="false"><span></span></button>
</div></header>
<main>
{cuerpo}
</main>
<footer class="footer"><div class="container"><div class="footer-grid">
<div class="footer-brand"><strong>{escape(self.e["nombre"].upper())}</strong><span>{escape(self.e["complemento"].upper())}</span><p>{escape(self.e["presentacion"])}</p></div>
<div><h4>Navegación</h4><div class="footer-links">{"".join(f'<a href="{r}{f}">{x}</a>' for f, x in menu)}</div></div>
<div><h4>Áreas</h4><div class="footer-links">{areas_pie}</div></div>
<div><h4>Contacto</h4><div class="footer-links"><span>{escape(self.c["direccion"])}</span><span>{escape(self.c["telefono"])}</span><a href="{r}contacto.html">Solicitar consulta</a></div></div>
</div><div class="footer-bottom"><span>© {escape(self.nombre)}</span>{registro}</div></div></footer>
<a class="whatsapp" href="{self.enlace_wa()}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">{ICONO_WA}</a>
<script src="{r}js/main.js"></script>
</body></html>
"""
        destino = self.salida / archivo
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(html, encoding="utf-8")
        self.paginas.append(archivo)

    # ---------- páginas ----------
    def inicio(self):
        a, e = self.a, self.e
        foto = a["foto_inicio"] or "despacho.webp"
        alt = a["nombre"] if a["foto_inicio"] else "Escritorio de un despacho de abogados"
        pos = "center 30%" if a["foto_inicio"] else "27% center"
        confianza = [(a["colegiatura"] or a["experiencia"], "habilitación profesional que puedes verificar" if a["colegiatura"] else "en la práctica legal"),
                     ("Trato directo", "hablas con quien lleva tu caso"),
                     ("Presencial y virtual", f'en {e["ciudad"]} y a distancia')]
        datos = "".join(f'<div class="trust-stat"><strong>{escape(x)}</strong><span>{escape(y)}</span></div>' for x, y in confianza)
        resenas = ""
        if self.d["resenas"]:
            filas = "".join(f'<blockquote class="resena reveal"><p>{escape(x["texto"])}</p><footer>{escape(x["autor"])}</footer></blockquote>' for x in self.d["resenas"])
            resenas = f'<section class="section white"><div class="container"><div class="section-head reveal"><h2 class="title">Lo que dicen nuestros clientes</h2></div><div class="resenas">{filas}</div></div></section>'
        cuerpo = f"""<section class="hero"><div class="container hero-grid">
<div class="hero-copy reveal"><span class="eyebrow">Abogados en {escape(e["ciudad"])}</span><h1 class="display">{escape(e["titular"])}</h1><p>{escape(e["presentacion"])}</p>
<div class="actions"><a class="btn btn-primary" href="contacto.html">Solicitar consulta →</a><a class="btn btn-outline" href="areas.html">Ver áreas de práctica</a></div></div>
<div class="hero-photo reveal"><figure><img src="imagenes/{escape(foto)}" alt="{escape(alt)}" style="--foto-pos:{pos}" fetchpriority="high" decoding="async">
<figcaption class="hero-badge"><small>Atención directa</small><strong>{escape(a["nombre"])}</strong></figcaption></figure></div>
</div></section>
<section class="white"><div class="container trust-stats reveal">{datos}</div></section>
<section class="section"><div class="container">
<div class="section-head reveal"><h2 class="title">¿En qué podemos ayudarte?</h2><p class="lead">Elige el tema más cercano a tu situación. Si tienes dudas, escríbenos y te orientamos.</p></div>
{self.tarjetas()}
<div class="area-guidance reveal"><div><h3>¿No sabes qué área corresponde a tu caso?</h3><p>Cuéntanos brevemente lo que pasó y te indicamos el siguiente paso.</p></div><a class="btn btn-outline" href="contacto.html">Consultar mi caso →</a></div>
</div></section>
<section class="section white"><div class="container split">{self.ficha()}
<div class="copy reveal"><span class="eyebrow">El estudio</span><h2 class="title">Atención directa y seguimiento personal.</h2><p>{escape(a["biografia"][-1])}</p><a class="btn btn-outline" href="estudio.html">Conocer el estudio →</a></div>
</div></section>
{resenas}
<section class="section soft"><div class="container"><div class="section-head reveal"><h2 class="title">Antes de solicitar una consulta</h2></div>
{self.preguntas(self.d["preguntas"][:4])}
<a class="faq-more" href="preguntas.html">Ver todas las preguntas frecuentes →</a></div></section>
{self.llamada()}"""
        temas = ", ".join(x["nombre"].replace("Derecho de ", "").replace("Derecho ", "").lower() for x in self.areas)
        self.pagina("index.html", f'{self.nombre} | Abogados en {e["ciudad"]}', f'Abogados en {e["ciudad"]}. Áreas: {temas}. {self.c["modalidad"]}.', cuerpo, self.datos_google() + "\n")

    def lista_areas(self):
        cuerpo = f"""<section class="page-hero"><div class="container"><span class="eyebrow">Áreas de práctica</span><h1 class="display">Encuentra el servicio que necesitas.</h1><p class="lead">Cada área explica los casos que atendemos y responde las dudas más comunes.</p></div></section>
<section class="section"><div class="container">{self.tarjetas()}</div></section>
{self.llamada()}"""
        self.pagina("areas.html", f"Áreas de práctica | {self.nombre}", f'Servicios legales de {self.nombre} en {self.e["ciudad"]}: ' + " ".join(x["resumen"] for x in self.areas)[:110].rsplit(" ", 1)[0] + "…", cuerpo)

    def cada_area(self, area):
        servicios = "".join(f'<div class="servicio"><h3>{escape(n)}</h3><p>{escape(t)}</p></div>' for n, t in area["servicios"])
        mensaje = f'Hola, quisiera hacer una consulta sobre {area["nombre"]}.'
        cuerpo = f"""<section class="area-hero" style="--area-image:url(../imagenes/{escape(area["imagen"])})"><div class="container"><span class="eyebrow">Área de práctica</span><h1 class="display">{escape(area["nombre"])}</h1><p class="lead">{escape(area["introduccion"])}</p>
<div class="actions"><a class="btn btn-light" href="{escape(self.enlace_wa(mensaje))}" target="_blank" rel="noopener">Consultar por WhatsApp →</a></div></div></section>
<section class="section white"><div class="container"><div class="section-head reveal"><h2 class="title">Casos que atendemos</h2></div><div class="servicios reveal">{servicios}</div></div></section>
<section class="section soft"><div class="container"><div class="section-head reveal"><h2 class="title">Dudas comunes</h2></div>{self.preguntas(area["preguntas"])}</div></section>
{self.llamada("../")}"""
        self.pagina(f'areas/{area["archivo"]}.html', f'{area["titulo_google"]} | {self.e["nombre"]}', f'{area["resumen"]} {area["introduccion"]}', cuerpo)

    def el_estudio(self):
        a = self.a
        bio = "".join(f"<p>{escape(x)}</p>" for x in a["biografia"])
        lista = "".join(f"<li>{escape(x)}</li>" for x in (a["colegiatura"], a["experiencia"], self.c["modalidad"]) if x)
        pasos = [("Escuchar", "Conocemos los hechos, el contexto y lo que buscas lograr."),
                 ("Evaluar", "Revisamos riesgos y alternativas, y te las explicamos con claridad."),
                 ("Actuar", "Ejecutamos la estrategia y te informamos de cada avance.")]
        filas = "".join(f'<article class="work-step reveal"><span class="work-step-number">{n:02d}</span><div><h3>{x}</h3><p>{y}</p></div></article>' for n, (x, y) in enumerate(pasos, 1))
        cuerpo = f"""<section class="page-hero"><div class="container"><span class="eyebrow">El estudio</span><h1 class="display">{escape(a["nombre"])}</h1><p class="lead">{escape(self.e["presentacion"])}</p></div></section>
<section class="section white"><div class="container two-col">{self.ficha()}
<div class="copy reveal"><h2 class="title">Experiencia jurídica con atención directa.</h2>{bio}<ul class="profile-list">{lista}</ul><div class="actions"><a class="btn btn-primary" href="contacto.html">Solicitar consulta</a><a class="btn btn-outline" href="areas.html">Ver áreas de práctica</a></div></div></div></section>
<section class="section"><div class="container"><div class="section-head reveal"><h2 class="title">Claridad en cada etapa</h2><p class="lead">Así trabajamos desde la primera conversación.</p></div><div class="work-process">{filas}</div></div></section>
{self.llamada()}"""
        self.pagina("estudio.html", f'{a["nombre"]} | {self.nombre}', f'Conoce a {a["nombre"]} y la forma de trabajo de {self.nombre} en {self.e["ciudad"]}.', cuerpo)

    def preguntas_frecuentes(self):
        cuerpo = f"""<section class="page-hero"><div class="container"><span class="eyebrow">Preguntas frecuentes</span><h1 class="display">Lo que suelen preguntarnos.</h1><p class="lead">Respuestas breves antes de coordinar tu consulta.</p></div></section>
<section class="section white"><div class="container">{self.preguntas([["¿Cuál es el horario de atención?", self.c["horario"]]] + self.d["preguntas"])}</div></section>
{self.llamada()}"""
        self.pagina("preguntas.html", f"Preguntas frecuentes | {self.nombre}", f"Horario, modalidad, documentos y confidencialidad de las consultas en {self.nombre}.", cuerpo)

    def contacto(self):
        c = self.c
        filas = []

        def dato(titulo, texto, enlace=""):
            if not texto:
                return
            t = f"<strong>{titulo}</strong><span>{escape(texto)}</span>"
            if enlace and not self.demo:
                ext = ' target="_blank" rel="noopener"' if enlace.startswith("http") else ""
                filas.append(f'<a class="contact-item" href="{escape(enlace)}"{ext}>{t}</a>')
            else:
                filas.append(f'<div class="contact-item">{t}</div>')

        mapa = c["mapa"] or "https://www.google.com/maps/search/?api=1&query=" + quote(c["direccion"])
        dato("Dirección", c["direccion"], mapa)
        dato("Horario de atención", c["horario"])
        dato("Teléfono", c["telefono"], "tel:" + "".join(x for x in c["telefono"] if x.isdigit() or x == "+"))
        dato("Correo electrónico", c["correo"], "mailto:" + c["correo"])
        dato("Modalidad", c["modalidad"])
        for red, enlace in self.d["redes"].items():
            if enlace:
                dato(escape(red), "Ver perfil", enlace)
        opciones = "".join(f'<option>{escape(x["nombre"])}</option>' for x in self.areas)
        cuerpo = f"""<section class="page-hero"><div class="container"><span class="eyebrow">Contacto</span><h1 class="display">Cuéntanos brevemente tu caso.</h1><p class="lead">{escape(c["respuesta"])}</p></div></section>
<section class="section white" id="consulta"><div class="container contact-grid">
<div class="contact-data reveal">{"".join(filas)}</div>
<form class="form reveal" data-contact-form data-whatsapp="{self.wa}"><h2>Escríbenos tu consulta</h2><p>Al continuar se abrirá WhatsApp con tu mensaje listo para enviar.</p>
<div class="form-row"><div class="field"><label for="nombre">Nombre *</label><input id="nombre" name="nombre" autocomplete="name" required></div>
<div class="field"><label for="telefono">Teléfono</label><input id="telefono" name="telefono" type="tel" inputmode="tel" autocomplete="tel" maxlength="18"></div></div>
<div class="field"><label for="area">Tema de la consulta</label><select id="area" name="area"><option value="Consulta legal">No estoy seguro</option>{opciones}</select></div>
<div class="field"><label for="mensaje">Cuéntanos tu caso *</label><textarea id="mensaje" name="mensaje" required></textarea></div>
<button class="btn btn-primary" type="submit">Continuar por WhatsApp →</button></form>
</div></section>"""
        self.pagina("contacto.html", f"Contacto | {self.nombre}", f'Contacta a {self.nombre} en {self.e["ciudad"]}. {c["modalidad"]}.', cuerpo)

    # ---------- todo ----------
    def crear(self):
        s, col = self.salida, self.d["colores"]
        # Borra lo generado antes, para que no queden páginas de áreas que ya no existen
        viejos = [*s.glob("*.html"), *(s / "areas").glob("*.html"), s / "robots.txt", s / "sitemap.xml"]
        for viejo in viejos:
            if viejo.exists():
                viejo.unlink()
        for carpeta in ("css", "js", "fonts", "imagenes"):
            shutil.copytree(BASE / "plantilla" / carpeta, s / carpeta, dirs_exist_ok=True)
        p, ac = col["principal"], col["acento"]
        (s / "css" / "colores.css").write_text(
            f':root{{--primary:{p};--primary-dark:{mezclar(p, "#000000", 0.38)};--secondary:{ac};--accent-light:{mezclar(ac, "#FFFFFF", 0.62)}}}\n', encoding="utf-8")
        ini = escape(self.e["iniciales"][:2])
        (s / "imagenes" / "icono.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{p}"/>'
            f'<text x="32" y="43" text-anchor="middle" font-family="Arial,sans-serif" font-weight="700" font-size="30" fill="#fff">{ini}</text></svg>', encoding="utf-8")
        self.inicio()
        self.lista_areas()
        for area in self.areas:
            self.cada_area(area)
        self.el_estudio()
        self.preguntas_frecuentes()
        self.contacto()
        if self.demo:
            (s / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
        elif self.dominio:
            urls = "".join(f'<url><loc>{escape(self.dominio)}/{"" if x == "index.html" else x}</loc></url>' for x in self.paginas)
            (s / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
            (s / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {self.dominio}/sitemap.xml\n", encoding="utf-8")

    def avisos(self):
        lista = []
        if not self.dominio:
            lista.append('Falta "dominio": sin él, WhatsApp no mostrará la imagen de vista previa.')
        if not self.demo:
            if not self.wa:
                lista.append('Falta el número de "whatsapp" en contacto.')
            if not self.a["foto_perfil"]:
                lista.append('Falta la foto del abogado ("foto_perfil").')
            if not self.a["colegiatura"]:
                lista.append('Falta la colegiatura del abogado.')
            texto = json.dumps(self.d, ensure_ascii=False)
            for resto in ("Estudio Modelo", "Nombre Apellido", "N.° 0000", "000 000 000", ".example", "Av. Ejemplo", "Aquí va una"):
                if resto in texto:
                    lista.append(f'Todavía quedan datos de la demo: "{resto}".')
        for clave, color in self.d["colores"].items():
            if contraste_con_blanco(color) < 4.5:
                lista.append(f"El color {clave} ({color}) es muy claro y el texto se leerá mal. Usa uno más oscuro.")
        for img in [self.e["logo"], self.a["foto_inicio"], self.a["foto_perfil"]] + [x["imagen"] for x in self.areas]:
            if img and not (BASE / "plantilla" / "imagenes" / img).exists():
                lista.append(f"No encuentro la imagen plantilla/imagenes/{img}")
        return lista


def main():
    datos = BASE / (sys.argv[1] if len(sys.argv) > 1 else "datos.json")
    salida = BASE / (sys.argv[2] if len(sys.argv) > 2 else "sitio")
    sitio = Sitio(leer_datos(datos), salida)
    try:
        sitio.crear()
    except KeyError as error:
        sys.exit(f"Falta el dato {error} en {datos.name}")
    print(f"Listo: {len(sitio.paginas)} páginas en la carpeta {salida.name}")
    for aviso in sitio.avisos():
        print("  Aviso:", aviso)


if __name__ == "__main__":
    main()
