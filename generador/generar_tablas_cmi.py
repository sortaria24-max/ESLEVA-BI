"""
Generador de las tablas que faltan para el CMI de ESLEVA (10MBID).
Sistema de gestión de personas (HRIS) + gastos de estructura + tablas auxiliares.
Periodo: enero 2024 a octubre 2026 (fecha de corte 31/10/2026).
Reproducible: semilla fija. Uso: python generar_tablas_cmi.py <carpeta_salida>
"""
import sys, os, datetime as dt
import numpy as np, pandas as pd

rng = np.random.default_rng(10)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
INI, FIN = dt.date(2024, 1, 1), dt.date(2026, 10, 31)

# ---------------------------------------------------------------- calendario laboral
FESTIVOS = {(1,1),(1,6),(3,19),(5,1),(6,24),(8,15),(10,9),(10,12),(11,1),(12,6),(12,8),(12,25)}
def horas_dia(d):
    if d.weekday() >= 5 or (d.month, d.day) in FESTIVOS: return 0.0
    if d.month == 12 and d.day >= 24: return 0.0          # cierre navidad
    if d.month == 8: return 3.875                          # agosto: vacaciones escalonadas (media 50 %)
    return 7.75                                            # jornada de convenio (~1.736 h/año)
dias = pd.date_range(INI, FIN, freq="D").date
H = {d: horas_dia(d) for d in dias}
lab = [d for d in dias if H[d] > 0]

# ---------------------------------------------------------------- secciones y puestos
SECC = [  # id, nombre, tipo, imputación del coste, plantilla inicial (01/2024), objetivo final (10/2026)
    ("S01","Prensas","Productiva","Directo",89,95),
    ("S02","Soldadura","Productiva","Directo",47,50),
    ("S03","Mantenimiento","Soporte","Indirecto",24,25),
    ("S04","Calidad","Soporte","Indirecto",17,18),
    ("S05","Logística","Soporte","Indirecto",21,22),
    ("S06","Oficinas","Estructura","Indirecto",28,30)]
PUESTOS = {  # puesto, peso, salario bruto anual base
 "Prensas":[("Operario/a de prensa",.80,24500),("Ajustador/a de matrices",.14,30500),("Jefe/a de turno",.06,37000)],
 "Soldadura":[("Soldador/a",.55,25500),("Operario/a de célula robotizada",.37,26500),("Jefe/a de turno",.08,37000)],
 "Mantenimiento":[("Técnico/a mecánico",.52,31500),("Técnico/a eléctrico",.40,32500),("Responsable de mantenimiento",.08,47000)],
 "Calidad":[("Inspector/a de calidad",.62,26000),("Técnico/a de calidad",.30,33000),("Responsable de calidad",.08,48000)],
 "Logística":[("Carretillero/a",.50,23500),("Preparador/a de pedidos",.42,22500),("Responsable de logística",.08,42000)],
 "Oficinas":[("Administrativo/a",.34,26000),("Comercial",.17,39000),("Técnico/a de compras",.13,34000),("Ingeniero/a de procesos",.20,41000),("Dirección",.16,82000)]}
NOM = "Ana Antonio Carmen Manuel Laura José Marta Javier Lucía David Elena Daniel Sara Carlos Paula Miguel Cristina Pablo Raquel Sergio Nuria Jorge Silvia Alberto Beatriz Rubén Irene Álvaro Rosa Iván Pilar Víctor Teresa Adrián Eva Hugo Alba Raúl Noelia Óscar".split()
APE = "García Martínez López Sánchez Pérez Gómez Martín Ruiz Hernández Díaz Moreno Muñoz Álvarez Romero Navarro Torres Domínguez Gil Vázquez Serrano Ramos Blanco Molina Castro Ortega Delgado Ortiz Marín Rubio Sanz Iglesias Medina Garrido Cortés Castillo Lozano Guerrero Cano Prieto Méndez Ferrer Soler Vidal Pons Bosch Mas Roig Segura Climent Llopis".split()

emps = []
def nuevo_emp(secc, alta, nacimiento=None):
    ps = PUESTOS[secc]; i = rng.choice(len(ps), p=np.array([p[1] for p in ps])/sum(p[1] for p in ps))
    p = ps[i]
    e = dict(id_empleado=f"E{len(emps)+1:04d}", nombre=f"{rng.choice(NOM)} {rng.choice(APE)} {rng.choice(APE)}",
             sexo=rng.choice(["Mujer","Hombre"], p=[.27,.73]) if secc in ("Prensas","Soldadura","Logística") else rng.choice(["Mujer","Hombre"]),
             fecha_nacimiento=nacimiento or (alta - dt.timedelta(days=int(rng.integers(22*365, 58*365)))),
             seccion=secc, puesto=p[0], tipo_contrato=rng.choice(["Indefinido","Temporal"], p=[.88,.12]),
             jornada="Completa", fecha_alta=alta, fecha_baja=None, motivo_baja=None,
             salario_bruto_anual=round(p[2]*rng.uniform(.94,1.08), -1))
    emps.append(e); return e

for sid, s, *_r, ini, fin in SECC:
    for _ in range(ini):
        nuevo_emp(s, INI - dt.timedelta(days=int(rng.integers(60, 25*365))))
def activos(d):
    return [e for e in emps if e["fecha_alta"] <= d and (e["fecha_baja"] is None or e["fecha_baja"] > d)]

# periodos: (inicio, fin, bajas, crecimiento neto por sección)
OBJ_FIN = {s: fin for _, s, *_r, ini, fin in SECC}
PER = [(dt.date(2024,1,1), dt.date(2024,12,31), 15, {"Prensas":2,"Soldadura":1,"Oficinas":1}),
       (dt.date(2025,1,1), dt.date(2025,10,31), 14, {"Prensas":2,"Mantenimiento":1,"Calidad":1}),
       (dt.date(2025,11,1), dt.date(2025,12,31), 2, {"Logística":1}),
       (dt.date(2026,1,1), dt.date(2026,10,31), 14, {"Prensas":2,"Soldadura":2,"Oficinas":1})]
MOT = ["Voluntaria","Voluntaria","Voluntaria","Fin de contrato","Jubilación","Despido"]
for a, b, nb, neto in PER:
    span = (b - a).days
    fechas = sorted(a + dt.timedelta(days=int(x)) for x in rng.integers(0, span - 20, nb))
    for f in fechas:
        act = [e for e in activos(f) if e["fecha_alta"] < f - dt.timedelta(days=90)]
        e = act[rng.integers(len(act))]
        e["fecha_baja"] = f; e["motivo_baja"] = rng.choice(MOT)
        if e["motivo_baja"] == "Fin de contrato": e["tipo_contrato"] = "Temporal"
        alta = min(f + dt.timedelta(days=int(rng.integers(7, 40))), b)
        nuevo_emp(e["seccion"], alta)
    for s, n in neto.items():
        for _ in range(n):
            nuevo_emp(s, a + dt.timedelta(days=int(rng.integers(0, span))))
E = pd.DataFrame(emps)

# ---------------------------------------------------------------- horas teóricas por empleado y día
def act_mask(e, d): return e["fecha_alta"] <= d and (e["fecha_baja"] is None or e["fecha_baja"] > d)

# ---------------------------------------------------------------- accidentes
ACC_PLAN = {  # (año, con_baja, sin_baja) dentro del periodo
 2024: (4, 22, dt.date(2024,1,1), dt.date(2024,12,31)),
 2025: (4, 24, dt.date(2025,1,1), dt.date(2025,12,31)),
 2026: (3, 16, dt.date(2026,1,1), dt.date(2026,10,31))}
FIX_2025 = dt.date(2025, 12, 10)   # 4º accidente con baja de 2025 fuera de ene-oct (P1 = 3 en ambos años a octubre)
SIN_NOV_DIC_2025 = 4               # 20 accidentes sin baja en ene-oct 2025 (2,0 al mes)
PESO_S = {"Prensas":.45,"Soldadura":.25,"Logística":.15,"Mantenimiento":.12,"Calidad":.02,"Oficinas":.01}
TIPOS_ACC = {"Atrapamiento":.25,"Corte":.25,"Golpe":.2,"Sobreesfuerzo":.15,"Proyección de partículas":.08,"Caída al mismo nivel":.07}
acc, aus = [], []
def lab_entre(a, b): return [d for d in lab if a <= d <= b and d.month != 8]
for y, (cb, sb, a, b) in ACC_PLAN.items():
    for k in range(cb + sb):
        con = k < cb
        if y == 2025 and k == cb - 1: f = FIX_2025
        elif y == 2025 and con: f = rng.choice(lab_entre(a, dt.date(2025,10,31)))
        elif y == 2025 and k >= cb + sb - SIN_NOV_DIC_2025: f = rng.choice(lab_entre(dt.date(2025,11,1), b))
        elif y == 2025: f = rng.choice(lab_entre(a, dt.date(2025,10,31)))
        else: f = rng.choice(lab_entre(a, b))
        s = rng.choice(list(PESO_S), p=list(PESO_S.values()))
        cand = [e for e in activos(f) if e["seccion"] == s]
        e = cand[rng.integers(len(cand))]
        dias_b = int(rng.integers(6, 46)) if con else 0
        acc.append(dict(id_accidente=None, fecha=f, id_empleado=e["id_empleado"], seccion=s,
                        tipo=rng.choice(list(TIPOS_ACC), p=list(TIPOS_ACC.values())),
                        con_baja="Sí" if con else "No", dias_baja=dias_b,
                        gravedad="Leve" if dias_b < 40 else "Grave", in_itinere="No"))
        if con:
            aus.append(dict(id_empleado=e["id_empleado"], tipo="Accidente laboral", fecha_inicio=f + dt.timedelta(days=1), dias_naturales=dias_b))
A = pd.DataFrame(acc).sort_values("fecha").reset_index(drop=True)
A["id_accidente"] = [f"AC{i+1:04d}" for i in range(len(A))]

# ---------------------------------------------------------------- ausencias (absentismo objetivo por año)
OBJ_ABS = {2024: .050, 2025: .051, 2026: .055}
emp_idx = {e["id_empleado"]: e for e in emps}
ocupado = {}   # días ya ausentes por empleado (evita solapes)
def horas_ausencia(ep):
    e = emp_idx[ep["id_empleado"]]; h = {}; occ = ocupado.setdefault(ep["id_empleado"], set())
    for i in range(ep["dias_naturales"]):
        d = ep["fecha_inicio"] + dt.timedelta(days=i)
        if d > FIN or d in occ: break
        if H.get(d, 0) > 0 and act_mask(e, d): h[d] = H[d]
    return h
def marcar(ep):
    ocupado.setdefault(ep["id_empleado"], set()).update(ep["_h"])
teo_anual = {}
for y in OBJ_ABS:
    a, b = dt.date(y,1,1), min(dt.date(y,12,31), FIN)
    teo_anual[y] = sum(H[d] * len(activos(d)) for d in dias if a <= d <= b and H[d] > 0)
acum = {y: 0.0 for y in OBJ_ABS}
for ep in aus:
    ep["_h"] = horas_ausencia(ep); marcar(ep)
    for d, h in ep["_h"].items(): acum[d.year] += h
TA = [("Enfermedad común", .62, (1, 25)), ("Enfermedad común larga", .08, (30, 120)), ("Permiso retribuido", .18, (1, 3)),
      ("Ausencia no justificada", .04, (1, 2)), ("Consulta médica", .08, (1, 1))]
for y in OBJ_ABS:
    a, b = dt.date(y,1,1), min(dt.date(y,12,31), FIN)
    pool = [d for d in lab if a <= d <= b]
    while acum[y] < OBJ_ABS[y] * teo_anual[y]:
        t = TA[rng.choice(len(TA), p=[x[1] for x in TA])]
        f = pool[rng.integers(len(pool))]
        act = activos(f); e = act[rng.integers(len(act))]
        n = int(rng.integers(t[2][0], t[2][1] + 1))
        ep = dict(id_empleado=e["id_empleado"], tipo=t[0].replace(" larga", ""), fecha_inicio=f, dias_naturales=n)
        h = horas_ausencia(ep)
        if t[0] == "Consulta médica": h = {k: 3.0 for k in list(h)[:1]}
        if not h: continue
        falta = OBJ_ABS[y] * teo_anual[y] - acum[y]
        h = {k: v for k, v in h.items() if k.year == y}  # el episodio no cruza de año
        if not h: continue
        if sum(h.values()) > falta + 8:  # recorta el último episodio para clavar el objetivo
            hh, s_ = {}, 0
            for k, v in sorted(h.items()):
                if s_ >= falta: break
                hh[k] = v; s_ += v
            h = hh; ep["dias_naturales"] = (max(h) - f).days + 1
        ep["_h"] = h; marcar(ep); aus.append(ep)
        for d_, v_ in h.items(): acum[d_.year] += v_
AU = pd.DataFrame([dict(id_empleado=ep["id_empleado"], tipo_ausencia=ep["tipo"], fecha_inicio=ep["fecha_inicio"],
                        fecha_fin=max(ep["_h"]),
                        dias_laborables=len(ep["_h"]), horas=sum(ep["_h"].values())) for ep in aus if ep["_h"]])
AU = AU.sort_values(["fecha_inicio","id_empleado"]).reset_index(drop=True)
AU.insert(0, "id_ausencia", [f"AU{i+1:05d}" for i in range(len(AU))])
AU = AU.merge(E[["id_empleado","seccion"]], on="id_empleado")

# ---------------------------------------------------------------- horas trabajadas empleado x mes
hab = {}
for ep in aus:
    for d, h in ep["_h"].items():
        k = (ep["id_empleado"], d.year, d.month); hab[k] = hab.get(k, 0) + h
rows = []
meses = pd.period_range("2024-01", "2026-10", freq="M")
for e in emps:
    for m in meses:
        a, b = m.start_time.date(), m.end_time.date()
        teo = sum(H[d] for d in dias if a <= d <= b and act_mask(e, d))
        if teo == 0 and not (e["fecha_alta"] <= b and (e["fecha_baja"] is None or e["fecha_baja"] > a)): continue
        au = hab.get((e["id_empleado"], m.year, m.month), 0)
        extra = round(teo * rng.uniform(0, .015)) if e["seccion"] in ("Prensas","Soldadura","Mantenimiento") else 0
        rows.append(dict(id_empleado=e["id_empleado"], mes=a, seccion=e["seccion"], horas_teoricas=teo,
                         horas_ausencia=au, horas_extra=extra, horas_trabajadas=teo - au + extra))
HT = pd.DataFrame(rows)

# ---------------------------------------------------------------- formación
CURSOS = {
 "Prensas":[("PRL específico en prensas",8),("Cambio rápido de matriz (SMED)",12),("Lectura de planos",8),("Autocontrol de calidad en línea",6),("Mantenimiento autónomo (TPM)",10)],
 "Soldadura":[("Soldadura MIG/MAG",16),("Programación de robot de soldadura",20),("PRL en soldadura",8),("Autocontrol de calidad en línea",6)],
 "Mantenimiento":[("Hidráulica y neumática",16),("Autómatas programables",20),("Mantenimiento predictivo",12),("PRL trabajos en altura",8)],
 "Calidad":[("IATF 16949",16),("Core tools (APQP, PPAP, FMEA)",20),("Metrología",12),("Resolución de problemas 8D",8)],
 "Logística":[("Carretillas elevadoras",8),("Gestión de almacén y SGA",10),("PRL manipulación de cargas",6),("Embalaje y expedición",4)],
 "Oficinas":[("Power BI",16),("Excel avanzado",12),("Inglés técnico",30),("Negociación comercial",12),("Ciberseguridad",4)]}
REAL = {2026: {"Prensas":1710,"Oficinas":755,"Mantenimiento":520,"Calidad":315,"Soldadura":630,"Logística":390},
        2025: {"Prensas":1500,"Oficinas":610,"Mantenimiento":420,"Calidad":300,"Soldadura":560,"Logística":360},
        2024: {"Prensas":1380,"Oficinas":560,"Mantenimiento":380,"Calidad":270,"Soldadura":520,"Logística":330}}
PLAN = {2026: {"Prensas":1440,"Oficinas":530,"Mantenimiento":400,"Calidad":270,"Soldadura":720,"Logística":480},
        2025: {"Prensas":1400,"Oficinas":560,"Mantenimiento":400,"Calidad":280,"Soldadura":620,"Logística":400},
        2024: {"Prensas":1350,"Oficinas":520,"Mantenimiento":360,"Calidad":260,"Soldadura":560,"Logística":360}}
MESES_PLAN = {2024: range(1,13), 2025: range(1,13), 2026: range(1,11)}
# 2024 y 2025 se planifican a año completo; para comparar con ene-oct se usa la parte de ene-oct
fo, pl = [], []
for y in REAL:
    for s, tot in REAL[y].items():
        b = dt.date(y,10,31) if y == 2026 else dt.date(y,12,31)
        pool = [d for d in lab if d.year == y and d <= b and d.month != 8]
        rest, ses = tot, 0
        while rest > 0:
            c, dur = CURSOS[s][rng.integers(len(CURSOS[s]))]
            f = pool[rng.integers(len(pool))]; ses += 1
            cand = [e for e in activos(f) if e["seccion"] == s]
            n = int(min(rng.integers(3, 11), max(1, rest // dur), len(cand)))
            for e in rng.choice(cand, n, replace=False):
                h = min(dur, rest)
                if h <= 0: break
                fo.append(dict(fecha=f, id_empleado=e["id_empleado"], seccion=s, curso=c, horas=h,
                               modalidad=rng.choice(["Presencial","En línea"], p=[.75,.25])))
                rest -= h
        pw = np.array([1.2 if m in (2,3,4,5,10,11) else .6 if m == 12 else 1.0 for m in MESES_PLAN[y]])
        if y < 2026:  # escala para que ene-oct sume el plan de ene-oct proporcional
            pw = pw
        v = np.round(PLAN[y][s] * pw / pw.sum()).astype(int); v[-1] += PLAN[y][s] - v.sum()
        for m, h in zip(MESES_PLAN[y], v): pl.append(dict(mes=dt.date(y, m, 1), seccion=s, horas_plan=int(h)))
FO = pd.DataFrame(fo).sort_values(["fecha","seccion"]).reset_index(drop=True)
FO.insert(0, "id_formacion", [f"FO{i+1:05d}" for i in range(len(FO))])
PL = pd.DataFrame(pl)

# ---------------------------------------------------------------- polivalencia
PT = {"Prensas":["PR-01 alimentación","PR-01 prensa","PR-01 cambio de matriz","PR-02 alimentación","PR-02 prensa","PR-02 cambio de matriz",
                 "PR-03 alimentación","PR-03 prensa","PR-03 cambio de matriz","Transfer PR-01","Transfer PR-02","Transfer PR-03",
                 "Control dimensional prensas","Rebabado","Embalado de pieza estampada","Puente grúa","Preparación de bobinas","Taller de matrices"],
      "Soldadura":["SL-01 carga","SL-01 robot","SL-01 descarga y control","SL-02 carga","SL-02 robot","SL-02 descarga y control",
                   "Soldadura manual","Repaso de cordones","Programación de robots","Control de calidad de soldadura","Pintura de protección","Montaje de subconjuntos"],
      "Mantenimiento":["Mecánica de prensas","Hidráulica","Electricidad","Automatización (PLC)","Robótica","Mantenimiento preventivo"],
      "Calidad":["Metrología","Laboratorio","Inspección de recepción","Auditoría de producto","Gestión de reclamaciones"],
      "Logística":["Recepción","Almacén de bobinas","Expedición","Carretilla elevadora","Preparación de pedidos"],
      "Oficinas":["Planificación de la producción","Compras","Facturación","Atención al cliente"]}
COB = {dt.date(2024,12,15): 25, dt.date(2025,10,15): 28, dt.date(2026,10,15): 31}  # puestos cubiertos de 50
po, prev = [], None
todos = [(s, p) for s in PT for p in PT[s]]
orden = list(rng.permutation(len(todos)))  # orden en que se van cubriendo puestos
for fe, ncub in COB.items():
    cubiertos = {todos[i] for i in orden[:ncub]}
    for s in PT:
        gente = [e for e in activos(fe) if e["seccion"] == s]
        for p in PT[s]:
            if (s, p) in cubiertos:
                k = min(len(gente), int(rng.integers(2, 5)))
            else:
                k = int(rng.integers(0, 2))
            altos = set(e["id_empleado"] for e in rng.choice(gente, k, replace=False)) if k else set()
            for e in gente:
                if e["id_empleado"] in altos: n = int(rng.choice([2, 3], p=[.6, .4]))
                else: n = int(rng.choice([0, 1], p=[.65, .35]))
                po.append(dict(fecha_evaluacion=fe, id_empleado=e["id_empleado"], seccion=s, puesto_trabajo=p, nivel=n))
PO = pd.DataFrame(po)

# ---------------------------------------------------------------- coste de personal (sección x mes)
SS = 0.32
cp = {}
for e in emps:
    imp = next(x[3] for x in SECC if x[1] == e["seccion"])
    for m in meses:
        a, b = m.start_time.date(), m.end_time.date()
        nd = sum(1 for i in range((b - a).days + 1) if act_mask(e, a + dt.timedelta(days=i)))
        if nd == 0: continue
        sal = e["salario_bruto_anual"] * (1.025 ** (m.year - 2026)) / 12 * nd / ((b - a).days + 1)
        k = (a, e["seccion"], imp); r = cp.setdefault(k, [0.0, 0.0, 0])
        r[0] += sal; r[1] += sal * SS; r[2] += 1
CP = pd.DataFrame([dict(mes=k[0], seccion=k[1], imputacion=k[2], personas=v[2], salarios=round(v[0], 2),
                        seguridad_social=round(v[1], 2), coste_total=round(v[0] + v[1], 2)) for k, v in cp.items()])
CP = CP.sort_values(["mes","seccion"]).reset_index(drop=True)

# ---------------------------------------------------------------- gastos de estructura (mes x concepto)
ind26 = CP[(CP.imputacion == "Indirecto") & (CP.mes >= dt.date(2026,1,1))].groupby("mes").coste_total.sum().mean()
objetivo_estr = 430000 - ind26            # personal indirecto + estructura ≈ 430 k€/mes en 2026
CONC = [("Energía (no productiva)",.18),("Alquileres y cánones",.14),("Seguros",.10),("Servicios profesionales",.16),
        ("Sistemas y software",.14),("Comunicaciones",.04),("Viajes y representación",.08),("Limpieza y seguridad",.10),("Otros gastos generales",.06)]
ge = []
for m in meses:
    base = objetivo_estr * (1.03 ** (m.year - 2026))
    for c, w in CONC:
        v = base * w * rng.uniform(.88, 1.12) * (1.15 if c.startswith("Energía") and m.month in (1,2,7) else 1)
        ge.append(dict(mes=m.start_time.date(), concepto=c, importe=round(v, 2)))
GE = pd.DataFrame(ge)

# ---------------------------------------------------------------- auxiliares
SE = pd.DataFrame([dict(id_seccion=x[0], seccion=x[1], tipo=x[2], imputacion_coste=x[3]) for x in SECC])
MF = pd.DataFrame([("PR-01","Soportes de motor y transmisión"),("PR-01","Refuerzos estructurales"),("PR-02","Anclajes y piezas de asiento"),
                   ("PR-03","Piezas de chasis"),("PR-03","Refuerzos estructurales"),("SL-01","Subconjuntos soldados"),("SL-02","Subconjuntos soldados")],
                  columns=["maquina","familia"])
MF.insert(1, "seccion", MF.maquina.str[:2].map({"PR":"Prensas","SL":"Soldadura"}))
OB = pd.DataFrame([
 # tipo, id, perspectiva, orden, nombre, subtitulo, meta, unidad, sentido, referencia_tendencia, responsable
 ("KPI","FK1","Financiero",1,"Ventas de enero a octubre","+7,2 % vs ene–oct 2025",0.08,"% crecimiento","Mayor es mejor","Mismo periodo 2025","Dirección general"),
 ("KPI","FK2","Financiero",2,"Cumplimiento del presupuesto","a la fecha de corte",1.00,"%","Mayor es mejor","Cierre de junio","Dirección financiera"),
 ("KPI","FK3","Financiero",3,"EBITDA de enero a octubre","margen EBITDA",0.11,"% sobre ventas","Mayor es mejor","Mismo periodo 2025","Dirección financiera"),
 ("Objetivo","F1","Financiero",1,"Crecer en ventas",None,0.08,"% crecimiento","Mayor es mejor","Cierre de junio","Dirección general"),
 ("Objetivo","F2","Financiero",2,"Cumplir el presupuesto",None,1.00,"%","Mayor es mejor","Cierre de junio","Dirección financiera"),
 ("Objetivo","F3","Financiero",3,"Mejorar la rentabilidad","EBITDA",0.11,"% sobre ventas","Mayor es mejor","Mismo periodo 2025","Dirección financiera"),
 ("Objetivo","F4","Financiero",4,"Contener coste del acero",None,1.25,"€/kg","Menor es mejor","Mismo periodo 2025","Compras"),
 ("Objetivo","F5","Financiero",5,"Menos dependencia de chasis",None,-0.05,"% vs presupuesto","Mayor es mejor","Cierre de junio","Dirección comercial"),
 ("KPI","CK1","Clientes",1,"Fiabilidad previsiones de clientes",None,0.95,"%","Mayor es mejor","Mismo periodo 2025","Dirección comercial"),
 ("KPI","CK2","Clientes",2,"Costes de no calidad",None,20000,"€","Menor es mejor","Mismo periodo 2025","Calidad"),
 ("KPI","CK3","Clientes",3,"IPM de calidad",None,30,"IPM","Menor es mejor","Cierre de junio","Calidad"),
 ("Objetivo","C1","Clientes",1,"Previsiones fiables",None,0.95,"%","Mayor es mejor","Mismo periodo 2025","Dirección comercial"),
 ("Objetivo","C2","Clientes",2,"Reducir incidencias de calidad",None,30,"IPM","Menor es mejor","Cierre de junio","Calidad"),
 ("Objetivo","C3","Clientes",3,"Diversificar riesgo de calidad","por cliente",0.25,"% del coste de no calidad","Menor es mejor","Mismo periodo 2025","Calidad"),
 ("Objetivo","C4","Clientes",4,"Retención de clientes",None,1.00,"%","Mayor es mejor","Año 2025","Dirección comercial"),
 ("KPI","OK1","Operaciones",1,"OEE de enero a octubre",None,0.85,"%","Mayor es mejor","Mismo periodo 2025","Dirección de operaciones"),
 ("KPI","OK2","Operaciones",2,"Paradas no planificadas al mes","media de las 5 líneas",50,"h/mes","Menor es mejor","Mismo periodo 2025","Mantenimiento"),
 ("KPI","OK3","Operaciones",3,"Entregas a tiempo",None,0.95,"%","Mayor es mejor","Mismo periodo 2025","Logística"),
 ("Objetivo","O1","Operaciones",1,"OEE de la PR-03","Menos eficiente 2025",0.85,"%","Mayor es mejor","Año 2025","Dirección de operaciones"),
 ("Objetivo","O2","Operaciones",2,"Fiabilidad de la PR-03","Tarjeta viva",8,"h/mes","Menor es mejor","Año 2025","Mantenimiento"),
 ("Objetivo","O3","Operaciones",3,"Puntualidad de proveedores",None,0.90,"%","Mayor es mejor","Cierre de junio","Compras"),
 ("Objetivo","O4","Operaciones",4,"Precio compra acero",None,1.25,"€/kg","Menor es mejor","Mismo periodo 2025","Compras"),
 ("KPI","PK1","Personas",1,"Personas en plantilla",None,None,"personas","Mayor es mejor","Mismo periodo 2025","Recursos humanos"),
 ("KPI","PK2","Personas",2,"Absentismo",None,0.04,"%","Menor es mejor","Mismo periodo 2025","Recursos humanos"),
 ("KPI","PK3","Personas",3,"Formación por persona",None,16,"h/persona","Mayor es mejor","Mismo periodo 2025","Recursos humanos"),
 ("Objetivo","P1","Personas",1,"Accidentes con baja","Accidentes por año",0,"accidentes/año","Menor es mejor","Mismo periodo 2025","Prevención (PRL)"),
 ("Objetivo","P2","Personas",2,"Accidentes sin baja",None,2,"accidentes/mes","Menor es mejor","Mismo periodo 2025","Prevención (PRL)"),
 ("Objetivo","P3","Personas",3,"Índice de frecuencia (PRL)",None,8,"accidentes con baja por millón de horas","Menor es mejor","Año 2025","Prevención (PRL)"),
 ("Objetivo","P4","Personas",4,"Retener el talento","rotación",0.08,"%","Menor es mejor","Mismo periodo 2025","Recursos humanos"),
 ("Objetivo","P5","Personas",5,"Polivalencia",None,0.70,"% de puestos con 2 o más personas de nivel ≥ 2","Mayor es mejor","Año 2025","Recursos humanos")],
 columns=["tipo","id","perspectiva","orden","nombre","subtitulo","meta","unidad","sentido","referencia_tendencia","responsable"])

# ---------------------------------------------------------------- exportación
E_out = E.drop(columns=[]).copy()
TABLAS = {"empleados":E_out, "ausencias":AU, "horas_trabajadas":HT, "formacion":FO, "plan_formacion":PL, "accidentes":A,
          "polivalencia":PO, "coste_personal":CP, "gastos_estructura":GE, "secciones":SE, "maquina_familia":MF, "objetivos":OB}
for n, df in TABLAS.items():
    p = os.path.join(OUT, f"{n}.xlsx")
    with pd.ExcelWriter(p, engine="openpyxl", date_format="DD/MM/YYYY", datetime_format="DD/MM/YYYY") as w:
        d = df.copy()
        for c in d.columns:
            if d[c].map(lambda v: isinstance(v, dt.date)).any(): d[c] = pd.to_datetime(d[c])
        d.to_excel(w, sheet_name=n, index=False)
        ws = w.sheets[n]
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = min(42, max(10, max(len(str(c.value or "")) for c in col[:200]) + 2))
        ws.freeze_panes = "A2"
    print(f"{n:18s} {len(df):6d} filas")
