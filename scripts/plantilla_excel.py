"""Arma la plantilla de Excel de precio, volumen y mezcla, con dos hojas de ejemplo.
Uso: python plantilla_excel.py ../datos/hechos.csv ../plantilla/plantilla-precio-volumen-mezcla.xlsx
Todas las cuentas son fórmulas: se pegan los datos en las columnas A a E y el resto se calcula solo.
"""
import sys, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
VERDE, DORADO, CREMA, GRIS = '14302A', 'BF8A30', 'F4F2EC', '5E6B66'
F = lambda **k: Font(name='Roboto', **k)
h = pd.read_csv(sys.argv[1], dtype={'Item': str})
wb = Workbook()
ws = wb.active; ws.title = 'Cómo usar'
txt = ['Plantilla de precio, volumen y mezcla', '',
       'Separa cualquier cambio de ventas entre dos períodos en tres efectos:',
       '• Volumen: cuánto cambia si solo cambia la cantidad total, al precio promedio del período base.',
       '• Mezcla: cuánto cambia porque se vende otra combinación de ítems (productos, destinos, clientes).',
       '• Precio: cuánto cambia porque cada ítem vale distinto.', '',
       'Cómo usarla:',
       '1. En la hoja Plantilla, pegá un ítem por fila: cantidad e importe del período base y del período actual (columnas A a E).',
       '2. Las columnas F a M y el resumen de arriba se calculan solos.',
       '3. Mirá la celda Control: tiene que dar 0. Si no da 0, hay un dato mal cargado.', '',
       'Las hojas Ejemplo carne y Ejemplo comercio tienen los casos de la serie «Kilos y pesos».',
       'Juan Pablo Beritán · Analista de datos · github.com/jpberitan-data']
for i, t in enumerate(txt, 1):
    c = ws.cell(i, 1, t); c.font = F(size=16 if i == 1 else 11, bold=i == 1, color=VERDE if i == 1 else '1E2A26')
ws.column_dimensions['A'].width = 110

def hoja(nombre, filas, unidades, n_vacias=0):
    ws = wb.create_sheet(nombre)
    ws['A1'] = nombre if nombre != 'Plantilla' else 'Plantilla de precio, volumen y mezcla'; ws['A1'].font = F(size=15, bold=True, color=VERDE)
    ws['A2'] = unidades; ws['A2'].font = F(size=10, italic=True, color=GRIS)
    n = max(len(filas), n_vacias); r0, r1 = 9, 9 + n - 1
    rng = lambda col: f'{col}{r0}:{col}{r1}'
    res = [('Cantidad base', f'=SUM({rng("B")})'), ('Importe base', f'=SUM({rng("C")})'), ('Cantidad actual', f'=SUM({rng("D")})'), ('Importe actual', f'=SUM({rng("E")})'),
           ('Precio base promedio', '=IF(B4>0,C4/B4,0)'), ('Variación total', '=E4-C4'), ('Volumen', f'=SUM({rng("J")})'), ('Mezcla', f'=SUM({rng("K")})'),
           ('Precio', f'=SUM({rng("L")})'), ('Control (tiene que dar 0)', '=ROUND(F6-G6-H6-I6,6)')]
    # fila 3: títulos del resumen, fila 4 y 6: valores
    for j, (t, fml) in enumerate(res[:5]):
        ws.cell(3, 2 + j, t).font = F(size=9, color=GRIS); ws.cell(4, 2 + j, fml).font = F(size=11, bold=True)
    for j, (t, fml) in enumerate(res[5:]):
        ws.cell(5, 6 + j, t).font = F(size=9, color=GRIS); c = ws.cell(6, 6 + j, fml); c.font = F(size=12, bold=True, color=DORADO if j == 4 else VERDE)
    ws['F6'].number_format = ws['G6'].number_format = ws['H6'].number_format = ws['I6'].number_format = '#,##0.0;-#,##0.0'
    ws['J6'].number_format = '0.000000'
    for c in 'BCDE': ws[f'{c}4'].number_format = '#,##0.0'
    ws['F4'].number_format = '#,##0.000'
    heads = ['Ítem', 'Cantidad base', 'Importe base', 'Cantidad actual', 'Importe actual', 'Precio base', 'Precio actual', 'Parte base', 'Parte actual', 'Volumen', 'Mezcla', 'Precio', 'Total del ítem']
    for j, t in enumerate(heads, 1):
        c = ws.cell(8, j, t); c.font = F(size=10, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=VERDE); c.alignment = Alignment(horizontal='center', wrap_text=True)
    for i in range(n):
        r = r0 + i
        if i < len(filas):
            for j, v in enumerate(filas[i], 1): ws.cell(r, j, v)
        ws.cell(r, 6, f'=IF(B{r}>0,C{r}/B{r},$F$4)')
        ws.cell(r, 7, f'=IF(D{r}>0,E{r}/D{r},F{r})')
        ws.cell(r, 8, f'=IF($B$4>0,B{r}/$B$4,0)')
        ws.cell(r, 9, f'=IF($D$4>0,D{r}/$D$4,0)')
        ws.cell(r, 10, f'=H{r}*($D$4-$B$4)*$F$4')
        ws.cell(r, 11, f'=$D$4*(I{r}-H{r})*F{r}')
        ws.cell(r, 12, f'=D{r}*(G{r}-F{r})')
        ws.cell(r, 13, f'=J{r}+K{r}+L{r}')
        for j in range(1, 14):
            c = ws.cell(r, j); c.font = F(size=10)
            if j > 1: c.number_format = '0.0%' if j in (8, 9) else ('#,##0.000' if j in (6, 7) else '#,##0.0;-#,##0.0')
    ws.column_dimensions['A'].width = 42
    for col in 'BCDEFGHIJKLM': ws.column_dimensions[col].width = 15
    ws.freeze_panes = 'B9'
hoja('Plantilla', [], 'Pegá tus datos desde la fila 9. Unidades: las que uses, iguales en los dos períodos.', n_vacias=200)
for caso, nom, uni in [('Carne por destino, 2024 a 2025', 'Ejemplo carne', 'Carne bovina por destino. Base 2024, actual 2025. Cantidad en toneladas, importe en millones de USD (INAC).'),
                       ('Comercio por producto, ene-nov 2010 a 2011', 'Ejemplo comercio', 'Comercio online del Reino Unido, por producto. Base ene-nov 2010, actual ene-nov 2011. Cantidad en unidades, importe en miles de libras (UCI Online Retail II).')]:
    g = h[h.Caso == caso].pivot_table(index='Item', columns='Periodo', values=['Cantidad', 'Importe'], aggfunc='sum').fillna(0)
    g = g.assign(o=g[('Importe', 'Actual')]).sort_values('o', ascending=False)
    filas = [[it, float(r[('Cantidad', 'Base')]), float(r[('Importe', 'Base')]), float(r[('Cantidad', 'Actual')]), float(r[('Importe', 'Actual')])] for it, r in g.iterrows()]
    hoja(nom, filas, uni)
wb.save(sys.argv[2]); print('ok', sys.argv[2])
