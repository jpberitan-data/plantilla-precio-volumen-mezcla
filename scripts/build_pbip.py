"""Genera la plantilla de precio, volumen y mezcla en Power BI (capítulo 6 de la serie Kilos y pesos).
Uso: python build_pbip.py <carpeta_salida_pbip> <tema.json> ; después: python aplicar_marca.py ...
Para usarla con tus datos: reemplazá datos/hechos.csv (Caso, Periodo = Base o Actual, Item, Cantidad, Importe) y actualizá.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pbip_lib import *
p = Proyecto(sys.argv[1], 'PlantillaPVM', 'C:\\PlantillaPVM\\datos\\')
p.csv_table('Hechos', 'hechos.csv', [('Caso', TXT), ('Periodo', TXT), ('Item', TXT), ('Cantidad', NUM), ('Importe', NUM)], fmts={'Cantidad': '#,0', 'Importe': '#,0.0'})
p.categorias('Casos', 'Caso', ['Carne por destino, 2024 a 2025', 'Comercio por producto, ene-nov 2010 a 2011'])
p.categorias('Efectos', 'Efecto', ['Base', 'Volumen', 'Mezcla', 'Precio'])
N = '#,0.0'; S = '+#,0.0;-#,0.0;0.0'
p.m('Caso elegido', 'Base', '', 'SELECTEDVALUE ( Casos[Caso], "Carne por destino, 2024 a 2025" )', 'Caso del segmentador. Sin elegir, el de la carne.')
for nom, per, campo in [('Cantidad base', 'Base', 'Cantidad'), ('Cantidad actual', 'Actual', 'Cantidad'), ('Importe base', 'Base', 'Importe'), ('Importe actual', 'Actual', 'Importe')]:
    p.m(nom, 'Base', N, f'VAR C = [Caso elegido]\nRETURN\n    CALCULATE ( SUM ( Hechos[{campo}] ), Hechos[Periodo] = "{per}", Hechos[Caso] = C )')
p.m('Precio base', 'Base', '#,0.000', 'DIVIDE ( [Importe base], [Cantidad base] )')
p.m('Precio actual', 'Base', '#,0.000', 'DIVIDE ( [Importe actual], [Cantidad actual] )')
p.m('Precio base promedio', 'Base', '#,0.000', 'CALCULATE ( [Precio base], REMOVEFILTERS ( Hechos[Item] ) )', 'Precio promedio de todo el período base: valúa el efecto volumen.')
TOT = '''VAR Q0T = CALCULATE ( [Cantidad base], REMOVEFILTERS ( Hechos[Item] ) )
VAR Q1T = CALCULATE ( [Cantidad actual], REMOVEFILTERS ( Hechos[Item] ) )
VAR P0A = [Precio base promedio]'''
p.m('Efecto volumen', 'Efectos', S, TOT + '\nRETURN\n    SUMX ( VALUES ( Hechos[Item] ), DIVIDE ( [Cantidad base], Q0T ) * ( Q1T - Q0T ) * P0A )',
    'Cuánto cambia el importe si solo cambia la cantidad total, al precio promedio base. Se reparte entre ítems según su parte de la cantidad base.')
p.m('Efecto mezcla', 'Efectos', S, TOT + '''
RETURN
    SUMX (
        VALUES ( Hechos[Item] ),
        VAR P0 = IF ( [Cantidad base] > 0, [Precio base], P0A )
        RETURN Q1T * ( DIVIDE ( [Cantidad actual], Q1T ) - DIVIDE ( [Cantidad base], Q0T ) ) * P0
    )''', 'Cuánto cambia porque se vende otra combinación: cambio de participación de cada ítem, a su precio base.')
p.m('Efecto precio', 'Efectos', S, TOT + '''
RETURN
    SUMX (
        VALUES ( Hechos[Item] ),
        VAR P0 = IF ( [Cantidad base] > 0, [Precio base], P0A )
        VAR P1 = IF ( [Cantidad actual] > 0, [Precio actual], P0 )
        RETURN [Cantidad actual] * ( P1 - P0 )
    )''', 'Cuánto cambia porque cada ítem vale distinto: cambio de precio sobre la cantidad actual.')
p.m('Variación total', 'Efectos', S, '[Importe actual] - [Importe base]')
p.m('Efecto total del ítem', 'Efectos', S, '[Efecto volumen] + [Efecto mezcla] + [Efecto precio]')
p.m('Control (tiene que dar 0)', 'Efectos', '0.000', 'ROUND ( CALCULATE ( [Variación total] - [Efecto volumen] - [Efecto mezcla] - [Efecto precio], REMOVEFILTERS ( Hechos[Item] ) ), 6 )',
    'Variación total menos los tres efectos, redondeada a 6 decimales. Si no da cero, el análisis no sale.')
p.m('Puente', 'Efectos', N, '''SWITCH (
    SELECTEDVALUE ( Efectos[Efecto] ),
    "Base", [Importe base],
    "Volumen", [Efecto volumen],
    "Mezcla", [Efecto mezcla],
    "Precio", [Efecto precio]
)''', 'Valores de la cascada: base más los tres efectos da el importe actual.')
p.m('Unidades (texto)', 'Textos', '', 'IF ( [Caso elegido] = "Carne por destino, 2024 a 2025", "Millones de USD y toneladas", "Miles de libras y unidades" )')
p.modelo()
FM, FC = p.FM, p.FC
p.page('p1', '1 · Tres historias'); p.page('p2', '2 · Quién movió el total'); p.page('p3', '3 · La fila de control')
for pid, tit in [('p1', 'Todo total esconde tres historias'), ('p2', 'Quién movió el total'), ('p3', 'La fila que tiene que dar cero')]:
    p.titulo(pid, tit); p.subtitulo(pid, 'Unidades (texto)'); p.slicer(pid, FC('Casos', 'Caso'), 'Caso')
for i, (k, m_, t) in enumerate([('k1', 'Efecto volumen', 'Volumen'), ('k2', 'Efecto mezcla', 'Mezcla'), ('k3', 'Efecto precio', 'Precio'), ('k4', 'Control (tiene que dar 0)', 'Control: tiene que dar 0')]):
    p.card('p1', k, 24 + i * 310, 88, 294, 120, m_, t, z=i + 1)
p.vis('p1', 'cascada', 'waterfallChart', 24, 224, 920, 480, roles={"Category": [FC('Efectos', 'Efecto')], "Y": [FM('Puente')]},
      title='Del importe base al actual: volumen, mezcla y precio', sort=(FC('Efectos', 'Efecto'), 'Ascending'), z=10,
    objects={"sentimentColors": [{"properties": {"increaseFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#0F3828'"}}}}}, "decreaseFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#A63A2B'"}}}}}, "totalFill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#C7AB6E'"}}}}}}}]})
p.insight('p1', 960, 224, 296, 480, 'Tres preguntas', ['Volumen: ¿cuánto cambia si solo cambia la cantidad?', 'Mezcla: ¿cuánto cambia porque se vende otra combinación?', 'Precio: ¿cuánto cambia porque cada cosa vale distinto?',
          'En la carne, 73 de los 444 millones que parecían precio eran mezcla: vender más a destinos que pagan mejor.'])
p.vis('p2', 'barras', 'clusteredBarChart', 24, 88, 520, 616, roles={"Category": [(FC('Hechos', 'Item'), 'Ítem')], "Y": [FM('Efecto total del ítem')]},
      title='Ítems que más movieron el total', sort=(FM('Efecto total del ítem'), 'Descending'), z=1)
p.vis('p2', 'tabla', 'tableEx', 560, 88, 696, 616, roles={"Values": [(FC('Hechos', 'Item'), 'Ítem'), (FM('Importe base'), 'Base'), (FM('Importe actual'), 'Actual'), (FM('Efecto volumen'), 'Volumen'), (FM('Efecto mezcla'), 'Mezcla'), (FM('Efecto precio'), 'Precio'), (FM('Efecto total del ítem'), 'Total')]},
      title='Detalle por ítem', sort=(FM('Efecto total del ítem'), 'Descending'), z=2,
      objects=p.anchos([('Hechos.Item', 170)] + [(f'Medidas.{x}', 75) for x in ('Importe base', 'Importe actual', 'Efecto volumen', 'Efecto mezcla', 'Efecto precio', 'Efecto total del ítem')]))
for i, (k, m_, t) in enumerate([('k1', 'Variación total', 'Variación total'), ('k2', 'Efecto volumen', 'Volumen'), ('k3', 'Efecto mezcla', 'Mezcla'), ('k4', 'Efecto precio', 'Precio')]):
    p.card('p3', k, 24 + i * 310, 88, 294, 120, m_, t, z=i + 1)
p.card('p3', 'k5', 24, 224, 604, 160, 'Control (tiene que dar 0)', 'Control: variación total menos los tres efectos', z=5)
p.insight('p3', 644, 224, 612, 480, 'La regla', ['Volumen, mezcla y precio tienen que sumar exactamente la variación total. Si la fila de control no da cero, el análisis no sale.',
          'Para usar la plantilla con tus datos: reemplazá datos/hechos.csv con las columnas Caso, Periodo (Base o Actual), Item, Cantidad e Importe, y actualizá.',
          'La misma cuenta está en Excel, en plantilla/plantilla-precio-volumen-mezcla.xlsx.'])
p.informe(sys.argv[2])
doc_medidas(p, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'docs', 'modelo-y-medidas.md'), 'Modelo y medidas · Plantilla de precio, volumen y mezcla',
            'Una tabla de hechos con los dos períodos y dos tablas chicas para el segmentador y la cascada. Los efectos se calculan ítem por ítem y suman la variación total.',
            [('Hechos', 'Caso, Periodo (Base o Actual), Item, Cantidad, Importe'), ('Casos', 'Lista de casos para el segmentador'), ('Efectos', 'Categorías de la cascada: Base, Volumen, Mezcla, Precio')])
