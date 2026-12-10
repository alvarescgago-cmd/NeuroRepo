# Fuentes de las preguntas de examen

Aquí están, en texto editable, las 407 preguntas del modo examen (Neurología y Neurocirugía) y las imágenes que usan. `index.html` lleva una copia generada de todo esto: **no se edita a mano**, se regenera.

```
fuentes/
├── generar.py      # valida las preguntas y actualiza index.html
├── preguntas/      # un .txt por grupo de convocatorias (se leen en orden alfabético)
└── imagenes/       # img1.png, img2.png… referenciadas desde las preguntas
```

## Cómo actualizar la web
1. Edita o añade preguntas en `preguntas/*.txt`.
2. Ejecuta `python3 fuentes/generar.py` (necesita `pip install pillow`).
   - Si hay algún error (respuesta fuera de rango, referencia rota, opciones repetidas…), lo indica con el archivo y la línea y no toca nada.
   - Con `--check` solo valida.
3. Abre `index.html` en el navegador para comprobarlo y sube los cambios.

## Formato
```
=== ID|grupo|Nombre del examen|Etiqueta corta|Código|Descripción
```
Declara un examen. `grupo` es `neuro` o `nc`. El orden de las cabeceras es el orden en que aparecen en la web (la más reciente primero). Todas las cabeceras de un grupo deben ir en el mismo archivo, antes que las de otros exámenes posteriores. Ejemplo:
`=== N25|neuro|Examen Neurología · Convocatoria ordinaria 2025|Neuro ord. 2025|Ord 25|Plantilla oficial`

```
@@ ID
```
A partir de aquí, las preguntas pertenecen a ese examen.

```
--- número|respuesta|origen[|rec]
Q Enunciado
O Opción A
O Opción B
O Opción C
O Opción D
E Explicación
W Nota opcional (clave discutible, cambios respecto al original…)
I img5|Pie de la imagen          (opcional)
P número de la pregunta anterior del mismo caso clínico   (opcional)
```

- **respuesta**: `A`–`D`; si la plantilla acepta varias, `C,D`.
- **origen**: `of` plantilla oficial · `md` Moodle · `ng` marcada en el original · `eq` clave de la misma pregunta en otra convocatoria · `co` clave corregida (explicar en `W`) · `an` anulada en la plantilla · `cl` sin clave, respuesta razonada.
- **rec**: la pregunta se ha completado porque el original estaba incompleto (sale con la etiqueta «Reconstruida»).
- **E @N18-13** copia la explicación de otra pregunta; `@@N18-13` dentro de un texto la inserta.
- Entre 2 y 4 opciones por pregunta. Las líneas que empiezan por `#` son comentarios.
