# ESLEVA-BI

Repositorio del proyecto de implantación de un Sistema de Inteligencia de Negocio en **Estampaciones Levante S.A. (ESLEVA)**, desarrollado para la asignatura *09MBID Soluciones de Inteligencia de Negocio*.

> **Nota:** ESLEVA es una empresa ficticia. Todos los datos de este repositorio son sintéticos y se han generado específicamente para este proyecto.

## Escenario

ESLEVA es un proveedor de segundo nivel (Tier 2) del sector de la automoción, dedicado a la fabricación de componentes metálicos estampados y subconjuntos soldados. Cuenta con 240 personas, tres líneas de prensas y dos células de soldadura robotizada, y trabaja en tres turnos. Su información está dispersa entre el ERP y diversas herramientas departamentales, y el objetivo del proyecto es integrarla en un único modelo analítico en Power BI.

## Estructura del repositorio

```
ESLEVA-BI/
├── generador/      Script de Python que genera los datos sintéticos
├── datos/
│   ├── sql/        Scripts de creación y carga de la base de datos PostgreSQL (ERP)
│   ├── excel/      Ficheros departamentales: calidad y presupuesto
│   └── mes/        Ficheros CSV mensuales del sistema de captura de planta (MES)
├── powerbi/        Proyecto de Power BI (ESLEVA_BI.pbix), script de Python del MES y certificado de Supabase
└── docs/           Guía para recrear la base de datos y figuras del diseño
```

## Fuentes de datos

| Fuente | Tipo | Ubicación | Contenido |
|---|---|---|---|
| ERP | Base de datos PostgreSQL (Supabase) | `datos/sql/` | Clientes, productos, pedidos, órdenes de fabricación, compras |
| Calidad | Excel | `datos/excel/calidad_ESLEVA.xlsx` | Inspecciones y reclamaciones de cliente |
| Presupuesto | Excel | `datos/excel/presupuesto_ESLEVA.xlsx` | Presupuesto mensual por familia de producto |
| MES | CSV | `datos/mes/mes_AAAA_MM.csv` | Producción y paradas por máquina y turno |
| Portal de clientes | API REST (Supabase) | `datos/sql/03_api_previsiones.sql` | Previsiones semanales de demanda de cada cliente por familia |

Periodo de los datos: enero de 2024 a octubre de 2026.

## Acceso a la base de datos

La base de datos del ERP está alojada en Supabase (PostgreSQL) y puede consultarse con un usuario de **solo lectura**:

| Parámetro | Valor |
|---|---|
| Servidor | `aws-1-eu-west-1.pooler.supabase.com` |
| Puerto | `5432` |
| Base de datos | `postgres` |
| Usuario | `lector_esleva.fcpxbuhuzvqyjrlwejgv` |
| Contraseña | `09MBID_lector` |

En Power BI Desktop: **Obtener datos > Base de datos PostgreSQL**, servidor `aws-1-eu-west-1.pooler.supabase.com:5432`, base de datos `postgres`, modo **Importar**; en la ventana de credenciales, elige **Base de datos** e introduce el usuario y la contraseña anteriores. Las tablas están en el esquema `public`.

Este usuario solo puede leer las tablas, no modificarlas. El plan gratuito de Supabase pausa los proyectos tras un periodo de inactividad; si la conexión falla por ese motivo, puede solicitarse su reactivación o recrear la base de datos en local.

### Acceso a la API del portal de clientes

La tabla `previsiones_cliente` (portal de previsiones de los clientes) se consulta además mediante la API REST de Supabase, autenticada con una API key pública de solo lectura que únicamente da acceso a esa tabla:

| Parámetro | Valor |
|---|---|
| URL | `https://fcpxbuhuzvqyjrlwejgv.supabase.co/rest/v1/previsiones_cliente?select=*` |
| Cabecera HTTP | `apikey` |
| API key | `sb_publishable__lnwpTKY7h5Xeg6micoG_w_cO-Aaig4` |

En Power BI Desktop: **Obtener datos > Web > Avanzado**, pega la URL y, en **Parámetros de encabezado de solicitud HTTP**, añade `apikey` con la clave anterior. En la ventana de credenciales, elige **Anónimo**. La respuesta es una lista JSON que se convierte en tabla con **A la tabla** y se expande con el botón de la cabecera de columna.

Si no fuera posible acceder a la base de datos en la nube, puede recrearse en cualquier instancia de PostgreSQL siguiendo la guía paso a paso [Cómo recrear la base de datos](docs/recrear_base_de_datos.md).

## Proyecto de Power BI

La carpeta `powerbi/` contiene el proyecto construido en la Actividad 2:

| Fichero | Contenido |
|---|---|
| `ESLEVA_BI.pbix` | Proyecto de Power BI Desktop: ETL en Power Query, modelo en constelación de hechos, medidas DAX e informe |
| `mes_oee.py` | Script de Python que Power BI ejecuta en la consulta `stg_oee_turno`: lee los CSV del MES, los limpia y calcula los componentes del OEE |
| `prod-ca-2021.crt` | Certificado raíz público de Supabase, necesario para la conexión cifrada con la base de datos |

El proyecto incluye:

- **Cuatro fuentes de datos:** el ERP en PostgreSQL (conector nativo), los Excel de Calidad y Presupuesto y los CSV del MES (leídos directamente desde este repositorio) y la API REST de previsiones (conector Web con API key).
- **ETL en Power Query:** 39 consultas organizadas en grupos (parámetros, orígenes, dimensiones, hechos, auxiliares y medidas), con la limpieza del Excel de Calidad, la anulación de la dinamización del presupuesto, el filtrado de pedidos anulados y la conversión del JSON de la API en tabla.
- **Modelo de datos:** 8 tablas de hechos, 8 dimensiones (con la tabla calendario `dim_fecha` creada en DAX) y 28 relaciones.
- **DAX:** columnas calculadas en `fact_ventas` y 38 medidas (30 de negocio y 8 de validación), con inteligencia de tiempo y medidas "a cierre" para comparar periodos equivalentes.
- **Informe técnico-analítico** de cuatro páginas: Arquitectura y linaje, Calidad del dato, Validación del modelo y Exploración analítica.

### Abrir y actualizar el proyecto

El fichero `.pbix` incluye los datos importados, por lo que el informe se puede consultar sin configurar nada. Para **actualizar** los datos desde los orígenes hace falta:

1. **Certificado de Supabase.** Supabase exige conexión cifrada (SSL) y Power BI solo la acepta si el certificado raíz es de confianza. Abre `powerbi/prod-ca-2021.crt` con doble clic y elige **Instalar certificado > Usuario actual > Colocar todos los certificados en el siguiente almacén > Entidades de certificación raíz de confianza**.
2. **Credenciales de la base de datos.** Al actualizar, Power BI pide credenciales de tipo **Base de datos**: usa el usuario y la contraseña de solo lectura indicados en [Acceso a la base de datos](#acceso-a-la-base-de-datos). Los Excel, los CSV y la API usan acceso **Anónimo**.
3. **Python con pandas**, configurado en **Archivo > Opciones y configuración > Opciones > Scripts de Python**.

La carga en paralelo está limitada a dos consultas (**Archivo > Opciones > Archivo actual > Carga de datos**), porque el Session pooler de Supabase limita las conexiones simultáneas. El ajuste ya está guardado en el `.pbix`.

## Regenerar los datos

Todos los ficheros de `datos/` se generan con el script `generador/generar_datos_ESLEVA.py`. Usa una semilla fija, de modo que cada ejecución produce exactamente los mismos datos. Desde la carpeta raíz del repositorio:

```bash
pip install -r generador/requirements.txt
python generador/generar_datos_ESLEVA.py
```

El script sobrescribe los ficheros de `datos/sql/`, `datos/excel/` y `datos/mes/` y muestra al final un resumen con el número de filas generadas.

# Tablas nuevas del CMI de ESLEVA (10MBID)

Generadas con `generar_tablas_cmi.py` (semilla fija, reproducible: `python generar_tablas_cmi.py <carpeta>`).
Periodo: enero 2024 a octubre 2026. Fecha de corte: 31/10/2026. Datos sintéticos.

| Archivo | Grano | Relación en el modelo |
|---|---|---|
| empleados | empleado | id_empleado → resto de tablas de Personas; seccion → secciones |
| ausencias | episodio de ausencia (sin solapes) | id_empleado; fecha_inicio → Calendario |
| horas_trabajadas | empleado × mes | id_empleado; mes → Calendario |
| formacion | asistencia de un empleado a un curso | id_empleado; fecha → Calendario |
| plan_formacion | sección × mes | seccion; mes → Calendario |
| accidentes | accidente | id_empleado; fecha → Calendario |
| polivalencia | evaluación × empleado × puesto de trabajo (nivel 0–3) | id_empleado; fecha_evaluacion |
| coste_personal | sección × mes (Directo / Indirecto) | seccion; mes → Calendario |
| gastos_estructura | mes × concepto | mes → Calendario |
| secciones | sección | dimensión |
| maquina_familia | máquina × familia | puente MES ↔ familias |
| objetivos | KPI u objetivo del CMI | meta, sentido y referencia para semáforo y tendencia |

## Cifras de control (ene–oct 2026)
- Plantilla 240 a 31/10/2026 (234 a 31/10/2025).
- Absentismo 5,50 % (2025: 5,10 %) = horas_ausencia / horas_teoricas.
- Formación 4.320 h reales frente a 3.840 h de plan; 18,2 h por persona.
- Accidentes con baja 3 (igual que ene–oct 2025); sin baja 16 (1,6 al mes; 2025: 2,0 al mes).
- Horas trabajadas 348.511; índice de frecuencia 8,6 (año 2025: 9,9).
- Rotación 5,9 % (14 bajas / plantilla media; 2025: 6,1 %).
- Polivalencia 62 % de los 50 puestos con ≥ 2 personas de nivel ≥ 2 (2025: 56 %).
- Personal indirecto 337 k€/mes + gastos de estructura 92 k€/mes ≈ 430 k€/mes.

## Supuesto del EBITDA
EBITDA = margen bruto del modelo − coste de personal **Indirecto** − gastos de estructura.
Se supone que el coste de la mano de obra directa (Prensas y Soldadura) ya está dentro del coste de ventas del modelo de 09MBID. Si no fuera así, hay que restar también el coste Directo.


### Particularidades de las fuentes

- Los CSV del MES usan el punto y coma (`;`) como separador y contienen algunos registros duplicados.
- El Excel de presupuesto tiene un título en la primera fila y filas de `TOTAL` que deben eliminarse en la transformación.
- El Excel de calidad contiene fechas en formatos mixtos, variantes en los nombres, celdas vacías y duplicados, como ocurre con los registros manuales reales.

## Estado del proyecto 09MBID

- [x] Diseño del escenario, de las fuentes y del modelo de datos (Actividad 1)
- [x] Generación de los datos
- [x] Carga de la base de datos en Supabase y publicación de la API de previsiones
- [x] Proyecto de Power BI: ETL, modelo, DAX e informe (Actividad 2)

## Estado del proyecto 10MBID

- [x] Diseño del Cuadro de Mando Integral (Kaplan y Norton): 4 perspectivas, KPI, objetivos y regla del semáforo (Actividad 1)
- [x] Generación de las tablas de Personas, coste de personal, gastos de estructura y tabla de objetivos
- [ ] Carga de las tablas nuevas en el modelo de Power BI y relaciones con Calendario
- [ ] Medidas DAX del CMI: EBITDA, Personas, semáforo y tendencia
- [ ] Informe del CMI en Power BI: páginas Financiero, Clientes, Operaciones y Personas
- [ ] Memoria de la actividad
