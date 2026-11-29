import pandas as pd
from urllib.error import HTTPError

# 1. Extraer: un CSV por mes desde el repositorio (se para en el primer mes que aún no existe)
url_base = 'https://raw.githubusercontent.com/sortaria24-max/esleva-bi/main/datos/mes/'
partes = []
for periodo in pd.period_range('2024-01', pd.Timestamp.today(), freq='M'):
    try:
        partes.append(pd.read_csv(url_base + 'mes_' + periodo.strftime('%Y_%m') + '.csv', sep=';', encoding='utf-8'))
    except HTTPError:
        break
mes = pd.concat(partes, ignore_index=True)
filas_leidas = len(mes)

# 2. Limpiar: duplicados de exportaciones repetidas y turnos sin tiempo planificado
mes = mes.drop_duplicates()
duplicados = filas_leidas - len(mes)
sin_plan = int((mes['tiempo_planificado_min'] <= 0).sum())
mes = mes[mes['tiempo_planificado_min'] > 0].copy()

# 3. Calcular los componentes del OEE por máquina, fecha y turno
mes['fecha'] = pd.to_datetime(mes['fecha'])
mes['tiempo_operativo_min'] = mes['tiempo_planificado_min'] - mes['tiempo_parada_min']
mes['piezas_teoricas'] = mes['cadencia_teorica'] * mes['tiempo_operativo_min'] / 60
mes['parada_no_planificada_min'] = mes['tiempo_parada_min'].where(mes['tipo_parada'] == 'No planificada', 0)
mes['disponibilidad'] = mes['tiempo_operativo_min'] / mes['tiempo_planificado_min']
mes['rendimiento'] = (mes['piezas_fabricadas'] / mes['piezas_teoricas']).where(mes['piezas_teoricas'] > 0, 0)
mes['calidad'] = (mes['piezas_conformes'] / mes['piezas_fabricadas']).where(mes['piezas_fabricadas'] > 0, 0)

oee_turno = mes[['fecha', 'turno', 'maquina', 'cadencia_teorica',
                 'tiempo_planificado_min', 'tiempo_parada_min', 'parada_no_planificada_min',
                 'tiempo_operativo_min', 'causa_parada', 'tipo_parada',
                 'piezas_teoricas', 'piezas_fabricadas', 'piezas_conformes',
                 'disponibilidad', 'rendimiento', 'calidad']].reset_index(drop=True)

# 4. Registro de la limpieza, para documentarla en el informe
resumen_limpieza = pd.DataFrame({
    'paso': ['Filas leídas', 'Duplicados eliminados', 'Turnos sin tiempo planificado eliminados', 'Filas finales'],
    'filas': [filas_leidas, duplicados, sin_plan, len(oee_turno)]})
