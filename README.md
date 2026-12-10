# Neurología · Preguntas tipo test

Banco interactivo de 700 preguntas tipo test de Neurología (23 temas), con respuesta y explicación.

- **Modo aleatorio:** 25 preguntas al azar de todo el temario.
- **Modo por tema:** todas las preguntas de un tema o de un bloque completo (opción de barajar el orden).
- Corrección **instantánea** por pregunta («Ver corrección») o **de todas al final** («Corregir todas»).
- Resultados con aciertos, fallos, en blanco, nota neta (−1/3 por fallo), desglose por tema y repaso de fallos.
- Guarda el progreso y las estadísticas en el navegador. Funciona sin conexión.

## Exámenes de convocatorias anteriores
407 preguntas de exámenes reales, en dos apartados:

- **Exámenes de Neurología:** 218 preguntas de 9 convocatorias (2018–2025).
- **Neurocirugía:** 189 preguntas de 7 convocatorias (2018–2025).

Cada apartado ofrece:

- **Simulacro de examen:** 30 preguntas al azar (40 en Neurocirugía), sin repetir preguntas idénticas.
- **Por convocatoria:** cada examen completo en su orden original, o todas las preguntas seguidas.
- **Modo examen real:** corrección solo al final, como en el examen.

Las preguntas de examen se editan en texto en [`fuentes/`](fuentes/) y se vuelcan a `index.html` con `python3 fuentes/generar.py`.

Cada pregunta indica de dónde sale su respuesta: plantilla oficial (o anulada en ella), corrección de Moodle, opción marcada en el original, la misma pregunta en otra convocatoria o, si no había clave, una respuesta razonada. Las preguntas que se conservaban incompletas aparecen marcadas como *Reconstruida*, y las claves discutibles llevan una nota explicativa.

## Publicar en GitHub Pages
1. Crea un repositorio nuevo y sube `index.html` (y este README).
2. *Settings → Pages → Build and deployment*: Source **Deploy from a branch**, rama `main`, carpeta `/ (root)`.
3. En 1–2 minutos estará en `https://<tu-usuario>.github.io/<nombre-repo>/`.
