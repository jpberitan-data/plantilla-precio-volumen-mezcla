"""Arma datos/hechos.csv con los dos casos de ejemplo (carne por destino y comercio por producto).
Uso: python preparar_datos.py <repo exportaciones-carne-uruguay> <repo ventas-retail-online> <carpeta datos>
Formato: Caso, Periodo (Base o Actual), Item, Cantidad, Importe. Para usar la plantilla con tus datos, reemplazá este archivo.
"""
import sys, pandas as pd
carne, retail, out = sys.argv[1:4]
d = pd.read_csv(f'{carne}/datos/exp_bovina_destino.csv', parse_dates=['Fecha'])
dd = pd.read_csv(f'{carne}/datos/dim_destino.csv'); d = d.merge(dd[['CodDestino', 'Destino']]); d['Anio'] = d.Fecha.dt.year
c = d[d.Anio.isin([2024, 2025])].groupby(['Anio', 'Destino'], as_index=False)[['Toneladas', 'MilesUSD']].sum()
c = pd.DataFrame({'Caso': 'Carne por destino, 2024 a 2025', 'Periodo': c.Anio.map({2024: 'Base', 2025: 'Actual'}), 'Item': c.Destino,
                  'Cantidad': c.Toneladas.round(3), 'Importe': (c.MilesUSD / 1000).round(6)})          # toneladas y millones de USD
v = pd.read_csv(f'{retail}/datos/ventas_producto_mes.csv', parse_dates=['Mes'])
v = v[(v.Tipo == 'Venta') & (v.Mes.dt.month <= 11) & v.Mes.dt.year.isin([2010, 2011])]
v = v.groupby([v.Mes.dt.year.rename('Anio'), 'CodProducto'], as_index=False)[['Unidades', 'Importe']].sum()
nom = pd.read_csv(f'{retail}/datos/dim_producto.csv', dtype={'CodProducto': str}).set_index('CodProducto').Producto
v['CodProducto'] = v.CodProducto.astype(str)
v['Item'] = v.CodProducto.map(lambda k: f'{nom.get(k, k)} ({k})')
v = pd.DataFrame({'Caso': 'Comercio por producto, ene-nov 2010 a 2011', 'Periodo': v.Anio.map({2010: 'Base', 2011: 'Actual'}), 'Item': v.Item,
                  'Cantidad': v.Unidades, 'Importe': (v.Importe / 1000).round(6)})                    # unidades y miles de libras
h = pd.concat([c, v]); h.to_csv(f'{out}/hechos.csv', index=False)
print(h.groupby(['Caso', 'Periodo']).agg(items=('Item', 'count'), cantidad=('Cantidad', 'sum'), importe=('Importe', 'sum')))
