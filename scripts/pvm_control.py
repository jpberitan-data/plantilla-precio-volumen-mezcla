"""Calcula volumen, mezcla y precio en Python para comprobar el tablero y la plantilla de Excel.
Uso: python pvm_control.py ../datos/hechos.csv
"""
import sys, pandas as pd, numpy as np
h = pd.read_csv(sys.argv[1], dtype={'Item': str})
for caso, g in h.groupby('Caso'):
    p = g.pivot_table(index='Item', columns='Periodo', values=['Cantidad', 'Importe'], aggfunc='sum').fillna(0)
    Q0, Q1, R0, R1 = p['Cantidad']['Base'], p['Cantidad']['Actual'], p['Importe']['Base'], p['Importe']['Actual']
    P0A = R0.sum() / Q0.sum(); P0 = (R0 / Q0.replace(0, np.nan)).fillna(P0A); P1 = (R1 / Q1.replace(0, np.nan)).fillna(P0)
    vol = (Q1.sum() - Q0.sum()) * P0A; mez = (Q1.sum() * (Q1 / Q1.sum() - Q0 / Q0.sum()) * P0).sum(); pre = (Q1 * (P1 - P0)).sum()
    tot = R1.sum() - R0.sum()
    print(f'{caso}: base {R0.sum():,.1f} · actual {R1.sum():,.1f} · variación {tot:,.1f} = volumen {vol:,.1f} + mezcla {mez:,.1f} + precio {pre:,.1f} · control {tot - vol - mez - pre:.6f}')
