#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Crea los Excel de un año nuevo copiando la estructura del año anterior.

Uso:
    python crear_plantilla_anio.py 2027            (copia la estructura de 2026)
    python crear_plantilla_anio.py 2027 2026       (igual, año de origen explícito)

Crea en dashboard/:
    CERTIFICACIONES POR MESES <año>.xlsx
    GASTOS MANO DE OBRA POR MESES <año>.xlsx

Copia los nombres de obra y el precio/hora. Deja los 12 meses vacíos.
No sobrescribe ficheros que ya existan.
"""
import os
import sys

import openpyxl
from openpyxl.styles import Font

BASE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(BASE, 'dashboard')
MESES = ['ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO',
         'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE']


def leer_certificaciones(anio):
    ruta = os.path.join(DASH, 'CERTIFICACIONES POR MESES %d.xlsx' % anio)
    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    nombres = []
    for fila in range(4, ws.max_row + 1):
        nombre = str(ws.cell(fila, 1).value or '').strip()
        if nombre:
            nombres.append(nombre)
    return nombres


def leer_mano_obra(anio):
    ruta = os.path.join(DASH, 'GASTOS MANO DE OBRA POR MESES %d.xlsx' % anio)
    wb = openpyxl.load_workbook(ruta, data_only=True)
    ws = wb.active
    filas = []
    for fila in range(4, ws.max_row + 1):
        nombre = str(ws.cell(fila, 1).value or '').strip()
        if not nombre:
            continue
        tarifa = ws.cell(fila, 15).value
        try:
            tarifa = float(tarifa) if tarifa is not None else 0
        except Exception:
            tarifa = 0
        filas.append((nombre, tarifa))
    return filas


def crear_certificaciones(anio, nombres):
    ruta = os.path.join(DASH, 'CERTIFICACIONES POR MESES %d.xlsx' % anio)
    if os.path.exists(ruta):
        print('Ya existe: %s (no se toca)' % ruta)
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Certificaciones'
    ws['A1'] = 'CERTIFICACIONES AÑO %d' % anio
    ws['A1'].font = Font(bold=True, size=12)
    for i, mes in enumerate(MESES):
        c = ws.cell(2, i + 2, mes)
        c.font = Font(bold=True)
    ws.cell(2, 14, 'TOTAL DEL AÑO').font = Font(bold=True)
    for i, nombre in enumerate(nombres):
        fila = 4 + i
        ws.cell(fila, 1, nombre)
        ws.cell(fila, 14, '=SUM(B%d:M%d)' % (fila, fila))
    ws.column_dimensions['A'].width = 51
    for col in range(2, 15):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 12
    wb.save(ruta)
    print('Creado: %s (%d obras)' % (ruta, len(nombres)))


def crear_mano_obra(anio, filas):
    ruta = os.path.join(DASH, 'GASTOS MANO DE OBRA POR MESES %d.xlsx' % anio)
    if os.path.exists(ruta):
        print('Ya existe: %s (no se toca)' % ruta)
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Mano de Obra'
    ws['A1'] = 'MANO DE OBRA AÑO %d' % anio
    ws['A1'].font = Font(bold=True, size=12)
    ws['O1'] = 'PRECIO/HORA'
    ws['O1'].font = Font(bold=True)
    for i, mes in enumerate(MESES):
        c = ws.cell(2, i + 2, mes)
        c.font = Font(bold=True)
    ws.cell(2, 16, 'SUMA HORAS DEL AÑO').font = Font(bold=True)
    ws.cell(2, 17, 'GASTO TOTAL DEL AÑO').font = Font(bold=True)
    for i, (nombre, tarifa) in enumerate(filas):
        fila = 4 + i
        ws.cell(fila, 1, nombre)
        ws.cell(fila, 15, tarifa)
        ws.cell(fila, 16, '=SUM(B%d:M%d)' % (fila, fila))
        ws.cell(fila, 17, '=O%d*P%d' % (fila, fila))
    ws.column_dimensions['A'].width = 45
    for col in range(2, 18):
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = 11
    wb.save(ruta)
    print('Creado: %s (%d obras)' % (ruta, len(filas)))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    anio = int(sys.argv[1])
    origen = int(sys.argv[2]) if len(sys.argv) > 2 else anio - 1
    print('Creando plantillas del año %d a partir del año %d' % (anio, origen))
    crear_certificaciones(anio, leer_certificaciones(origen))
    crear_mano_obra(anio, leer_mano_obra(origen))
    return 0


if __name__ == '__main__':
    sys.exit(main())
