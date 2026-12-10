#!/usr/bin/env python3
"""
Genera los datos del modo examen a partir de fuentes/preguntas/*.txt e imagenes/*.png
y los escribe en ../index.html (línea `const EXAMDATA = ...;`).

Uso:   python3 fuentes/generar.py            # valida y actualiza index.html
       python3 fuentes/generar.py --check    # solo valida, no escribe nada
Requiere: Python 3.8+ y Pillow (pip install pillow).
El formato de los .txt está explicado en fuentes/README.md.
"""
import base64, io, json, re, sys, unicodedata
from collections import Counter
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
HTML = BASE.parent / "index.html"
SRC_CODES = {"of", "ng", "md", "eq", "cl", "co", "an"}
SUBJECT = {"neuro": "Neurología", "nc": "Neurocirugía"}
LET = "ABCD"

errors = []
def err(m): errors.append(m)

exams, exam_order, codes, questions, captions = {}, [], {}, [], {}
cur_exam, q = None, None

def close_q():
    global q
    if q is not None:
        questions.append(q)
    q = None

for fn in sorted((BASE / "preguntas").glob("*.txt")):
    for ln, raw in enumerate(open(fn, encoding="utf-8"), 1):
        line = raw.rstrip("\n")
        if not line.strip() or line.startswith("#"):
            continue
        where = f"{fn.name}:{ln}"
        if line.startswith("=== "):
            close_q()
            # === ID|grupo|Fecha|Fecha corta|Modelo|Descripción  ->  nombre uniforme "Asignatura · Fecha · Modelo"
            parts = [p.strip() for p in line[4:].split("|")]
            if len(parts) != 6: err(f"{where} cabecera de examen mal formada (deben ser 6 campos)"); continue
            eid, grp, fecha, corta, modelo, sub = parts
            if eid in exams: err(f"{where} examen duplicado {eid}")
            if grp not in SUBJECT: err(f"{where} grupo desconocido {grp} (neuro | nc)"); continue
            name = " · ".join([SUBJECT[grp], fecha] + ([modelo] if modelo else []))
            short = " · ".join([corta] + ([modelo] if modelo else []))
            exams[eid] = {"id": eid, "g": grp, "name": name, "short": short, "sub": sub, "ids": [],
                          "t": " · ".join([fecha] + ([modelo] if modelo else []))}
            codes[eid] = (corta, modelo)
            exam_order.append(eid)
        elif line.startswith("@@ "):
            close_q()
            cur_exam = line[3:].strip()
            if cur_exam not in exams: err(f"{where} examen no declarado {cur_exam}")
        elif line.startswith("--- "):
            close_q()
            parts = line[4:].split("|")
            if len(parts) < 3: err(f"{where} cabecera de pregunta mal formada"); continue
            n, a, src = parts[0].strip(), parts[1].strip(), parts[2].strip()
            flags = parts[3].split(",") if len(parts) > 3 else []
            q = {"x": cur_exam, "n": n, "a_raw": a, "src": src, "rec": "rec" in flags,
                 "q": None, "o": [], "e": None, "w": None, "img": None, "p": None, "where": where}
        elif line[:2] in ("Q ", "O ", "E ", "W ", "I ", "P "):
            if q is None: err(f"{where} línea fuera de pregunta"); continue
            k, v = line[0], line[2:].strip()
            if k == "Q": q["q"] = v
            elif k == "O": q["o"].append(v)
            elif k == "E": q["e"] = v
            elif k == "W": q["w"] = v
            elif k == "P": q["p"] = v
            elif k == "I":
                key, _, cap = v.partition("|")
                q["img"] = key.strip()
                if cap.strip(): captions.setdefault(key.strip(), cap.strip())
        else:
            err(f"{where} línea no reconocida: {line[:60]}")
    close_q()

# ids y validación básica
by_id = {}
for q in questions:
    q["id"] = f"X-{q['x']}-{q['n']}"
    w = q["where"]
    if q["id"] in by_id: err(f"{w} id duplicado {q['id']}")
    by_id[q["id"]] = q
    if q["src"] not in SRC_CODES: err(f"{w} origen desconocido {q['src']}")
    if not q["q"]: err(f"{w} sin enunciado")
    if not (2 <= len(q["o"]) <= 4): err(f"{w} nº de opciones {len(q['o'])} (2 a 4)")
    idx = []
    for L in [s.strip() for s in q["a_raw"].split(",")]:
        if L not in LET or LET.index(L) >= len(q["o"]): err(f"{w} respuesta {L} fuera de rango")
        else: idx.append(LET.index(L))
    q["a"] = idx[0] if len(idx) == 1 else idx
    if not q["e"]: err(f"{w} sin explicación")
    if len(set(o.lower() for o in q["o"])) != len(q["o"]): err(f"{w} opciones repetidas")
    if q["x"] in exams: exams[q["x"]]["ids"].append(q["id"])

# referencias de explicación: "E @EXAM-n" copia; "@@EXAM-n" dentro del texto la inserta
def resolve(qq, depth=0):
    e = qq["e"] or ""
    if depth > 5: err(f"{qq['where']} referencia circular"); return e
    if re.fullmatch(r"@[A-Z0-9]+-[A-Za-z0-9]+", e):
        rid = "X-" + e[1:]
        if rid not in by_id: err(f"{qq['where']} referencia rota {e}"); return e
        return resolve(by_id[rid], depth + 1)
    def rep(m):
        rid = "X-" + m.group(1)
        if rid not in by_id: err(f"{qq['where']} referencia rota @@{m.group(1)}"); return m.group(0)
        return resolve(by_id[rid], depth + 1)
    return re.sub(r"@@([A-Z0-9]+-[A-Za-z0-9]+)", rep, e)
resolved = {q["id"]: resolve(q) for q in questions}
for q in questions:
    q["e"] = resolved[q["id"]]
    if "@" in q["e"]: err(f"{q['where']} quedó una @ sin resolver")

# caso encadenado ("P n" = pregunta padre dentro del mismo examen)
for q in questions:
    if q["p"]:
        pid = f"X-{q['x']}-{q['p']}"
        if pid not in by_id: err(f"{q['where']} padre inexistente {pid}")
        else:
            ids = exams[q["x"]]["ids"]
            if ids.index(pid) >= ids.index(q["id"]): err(f"{q['where']} el padre debe ir antes")
        q["p"] = pid
for eid, e in exams.items():
    if not e["ids"]: err(f"examen {eid} sin preguntas")

# clave de "pregunta idéntica" (mismo enunciado y misma respuesta) para no repetir en simulacros
def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()
groups = {}
for q in questions:
    a0 = q["a"] if isinstance(q["a"], int) else q["a"][0]
    groups.setdefault(norm(q["q"])[:110] + "|" + norm(q["o"][a0])[:50], []).append(q["id"])
gid = {x: i for i, ids in enumerate(groups.values()) for x in ids}

# imágenes -> JPEG base64
imgs = {}
for key in sorted({q["img"] for q in questions if q["img"]}):
    path = BASE / "imagenes" / f"{key}.png"
    if not path.exists(): err(f"falta la imagen {path.name}"); continue
    im = Image.open(path).convert("RGB")
    if im.width > 900:
        im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=(85 if im.width < 500 else 72), optimize=True, progressive=True)
    imgs[key] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

if errors:
    print("\n".join("ERROR " + e for e in errors)); sys.exit(1)

out_q = []
for q in questions:
    d = {"id": q["id"], "x": q["x"], "n": q["n"], "q": q["q"], "o": q["o"], "a": q["a"], "e": q["e"], "s": q["src"], "k": gid[q["id"]]}
    if q["w"]: d["w"] = q["w"]
    if q["rec"]: d["r"] = 1
    if q["img"]: d["img"] = q["img"]
    if q["p"]: d["p"] = q["p"]
    out_q.append(d)
for e in exams.values():
    e["code"], e["m"] = codes[e["id"]]
data = {"exams": [exams[e] for e in exam_order], "questions": out_q, "images": imgs,
        "captions": {k: captions.get(k, "") for k in sorted(imgs)}}

# resumen
tot = Counter(q["src"] for q in questions)
print(f"OK · {len(questions)} preguntas ({len(groups)} distintas) · orígenes {dict(tot)}")
for g in ("neuro", "nc"):
    es = [exams[e] for e in exam_order if exams[e]["g"] == g]
    print(f"  {g}: {sum(len(e['ids']) for e in es)} preguntas en {len(es)} exámenes")

if "--check" in sys.argv:
    sys.exit(0)

line = "const EXAMDATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n"
lines = HTML.read_text(encoding="utf-8").splitlines(keepends=True)
i_data = next(i for i, l in enumerate(lines) if l.startswith("const DATA = "))
i_ex = next((i for i, l in enumerate(lines) if l.startswith("const EXAMDATA = ")), None)
if i_ex is None: lines.insert(i_data + 1, line)
else: lines[i_ex] = line
HTML.write_text("".join(lines), encoding="utf-8")
print(f"index.html actualizado ({len(line) // 1024} KB de datos de examen)")
