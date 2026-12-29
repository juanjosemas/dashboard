#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Actualiza los datos y los dashboards de TODOS los años.

- Detecta los años por los Excel de la carpeta dashboard/:
  'CERTIFICACIONES POR MESES <año>.xlsx' y 'GASTOS MANO DE OBRA POR MESES <año>.xlsx'.
- Ejecuta extraer_datos.py para cada año (variable ECOSTRUCT_YEAR).
- Elige como año principal el más reciente con datos.
- Deja datos_ecostruct.json e INFORME_HUERFANAS.txt como copia del año principal.
- Regenera dashboard.html / dashboard_v2.html (año principal) y
  dashboard_<año>.html / dashboard_v2_<año>.html (los demás años).
- Escribe anios.json con la lista de años y el principal.
"""
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(BASE, 'dashboard')
PY = sys.executable


def anios_detectados():
    """Años que tienen algún Excel en dashboard/ (más el año en curso)."""
    anios = set()
    for patron in ('CERTIFICACIONES POR MESES *.xlsx', 'GASTOS MANO DE OBRA POR MESES *.xlsx'):
        for ruta in glob.glob(os.path.join(DASH, patron)):
            m = re.search(r'(\d{4})\.xlsx$', ruta)
            if m:
                anios.add(int(m.group(1)))
    anios.add(datetime.datetime.now().year)
    return sorted(anios)


def ejecutar(script, anio):
    entorno = dict(os.environ, ECOSTRUCT_YEAR=str(anio))
    return subprocess.run([PY, os.path.join(BASE, script)], env=entorno, cwd=BASE).returncode


def ruta_json(anio):
    return os.path.join(BASE, 'datos_ecostruct_%d.json' % anio)


def tiene_datos(anio):
    ruta = ruta_json(anio)
    if not os.path.exists(ruta):
        return False
    with open(ruta, 'r', encoding='utf-8') as f:
        d = json.load(f)
    return bool(d.get('sum_cert')) or bool(d.get('total_facturas_dir')) or bool(d.get('sum_mo'))


def main():
    anios = anios_detectados()
    print('Años detectados: %s' % ', '.join(str(a) for a in anios))

    for anio in anios:
        print('\n===== AÑO %d =====' % anio)
        if ejecutar('extraer_datos.py', anio) != 0:
            print('ERROR: no se pudo extraer el año %d' % anio)
            return 1

    con_datos = [a for a in anios if tiene_datos(a)]
    principal = max(con_datos) if con_datos else datetime.datetime.now().year
    if principal not in anios:
        anios.append(principal)
        anios.sort()

    shutil.copyfile(ruta_json(principal), os.path.join(BASE, 'datos_ecostruct.json'))
    informe = os.path.join(BASE, 'INFORME_HUERFANAS_%d.txt' % principal)
    if os.path.exists(informe):
        shutil.copyfile(informe, os.path.join(BASE, 'INFORME_HUERFANAS.txt'))

    with open(os.path.join(BASE, 'anios.json'), 'w', encoding='utf-8') as f:
        json.dump({'years': [str(a) for a in anios], 'main': str(principal)}, f, ensure_ascii=False, indent=2)

    print('\nAño principal: %d | Años: %s' % (principal, ', '.join(str(a) for a in anios)))

    # 1) Dashboards v1 de todos los años
    for anio in anios:
        print('\n===== DASHBOARD v1 - AÑO %d =====' % anio)
        if ejecutar('regenerar_dashboard.py', anio) != 0:
            print('ERROR: no se pudo regenerar el dashboard v1 del año %d' % anio)
            return 1

    # 2) pdf_func.js se extrae del dashboard principal (v1)
    with open(os.path.join(BASE, 'dashboard.html'), 'r', encoding='utf-8') as f:
        contenido = f.read()
    inicio = contenido.find('function generatePDF(){')
    fin = contenido.find('</script>', inicio)
    if inicio >= 0 and fin > inicio:
        js = contenido[inicio:fin]
        lineas = [l.rstrip() for l in js.split('\n') if l.strip()]
        with open(os.path.join(BASE, 'pdf_func.js'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(lineas))
        print('\nOK: pdf_func.js actualizado (%d líneas)' % len(lineas))

    # 3) Dashboards v2 de todos los años
    for anio in anios:
        print('\n===== DASHBOARD v2 - AÑO %d =====' % anio)
        if ejecutar('regenerar_dashboard_v2.py', anio) != 0:
            print('ERROR: no se pudo regenerar el dashboard v2 del año %d' % anio)
            return 1

    # Si el año principal ha cambiado, borra los dashboard_<año>.html que
    # quedaron de cuando ese año no era el principal.
    for _pat in ('dashboard_%d.html' % principal, 'dashboard_v2_%d.html' % principal):
        _p = os.path.join(BASE, _pat)
        if os.path.exists(_p):
            os.remove(_p)
            print('Borrado fichero antiguo: %s' % _pat)

    print('\nLISTO: datos y dashboards actualizados para los años %s' % ', '.join(str(a) for a in anios))
    return 0


if __name__ == '__main__':
    sys.exit(main())
