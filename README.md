# Web para estudios de abogados (demo)

Sitio web de ejemplo para un estudio de abogados, con datos ficticios.

**Ver la demo:** https://mafecoit.github.io/demo-estudio-abogados/

## Qué incluye

- 9 páginas: inicio, áreas de práctica, estudio, preguntas frecuentes y contacto.
- Diseño adaptable a celular y computadora.
- Formulario que prepara el mensaje y lo abre en WhatsApp.
- HTML, CSS y JavaScript, sin frameworks.

## Cómo se genera

El contenido está en `datos.json` y el diseño en `plantilla/`. Un script de Python arma todas las páginas, así se adapta a otro cliente cambiando un solo archivo:

```bash
python generar.py datos.json docs
```

El script también avisa si falta un dato, si queda contenido de la demo o si un color dificulta la lectura. No requiere instalar librerías.

## Autor

Mauricio Córdova Iturbe. Desarrollado con apoyo de Claude. Imágenes de las áreas generadas con IA. Tipografía Manrope (SIL Open Font License).
