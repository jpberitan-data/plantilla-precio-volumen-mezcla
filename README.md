# Plantilla de precio, volumen y mezcla · Power BI y Excel

Todo total de ventas esconde tres historias: cuánto se vendió, a qué precio y qué se vendió. Esta plantilla separa el cambio entre dos períodos en tres efectos, en Power BI y en Excel, y trae dos ejemplos con datos públicos.

## Los tres efectos

- **Volumen:** cuánto cambia el importe si solo cambia la cantidad total, al precio promedio del período base.
- **Mezcla:** cuánto cambia porque se vende otra combinación de ítems (productos, destinos, clientes), a su precio base.
- **Precio:** cuánto cambia porque cada ítem vale distinto, sobre la cantidad actual.

Los tres suman exactamente la variación total. La plantilla tiene una fila de control que tiene que dar cero.

## Los ejemplos

| Caso | Variación | Volumen | Mezcla | Precio | Control |
|---|---|---|---|---|---|
| Carne bovina por destino, 2024 a 2025 (millones de USD) | +653,4 | +209,6 | +73,2 | +370,6 | 0 |
| Comercio online por producto, ene-nov 2010 a 2011 (miles de £) | +258,3 | −512,9 | +593,6 | +177,6 | 0 |

En la carne, parte de lo que parecía precio era mezcla: vender más a destinos que pagan mejor, como Estados Unidos y Europa. En el comercio, la mezcla lo explica casi todo: vendió menos unidades, pero de productos más caros.

![Lámina del capítulo 6](capturas/vista-previa.png)

> Lámina del post de LinkedIn, dibujada con los mismos datos. Las capturas de Power BI se suman al guardar el .pbix.

## Cómo usarla con tus datos

- **Excel:** `plantilla/plantilla-precio-volumen-mezcla.xlsx`. En la hoja Plantilla pegás un ítem por fila con cantidad e importe de los dos períodos; todo lo demás son fórmulas.
- **Power BI:** reemplazás `datos/hechos.csv` (columnas `Caso`, `Periodo` con `Base` o `Actual`, `Item`, `Cantidad`, `Importe`) y actualizás. Detalle en la guía.
- **Python:** `scripts/pvm_control.py` hace la misma cuenta, para comprobar resultados.

## Páginas del tablero

1. **Todo total esconde tres historias:** la cascada de base a actual con los tres efectos y el control.
2. **Quién movió el total:** el aporte de cada ítem.
3. **La fila que tiene que dar cero:** los efectos y el control, uno al lado del otro.

## Fuentes de los ejemplos

- Instituto Nacional de Carnes (INAC), exportaciones de carne bovina por destino: https://www.inac.uy/innovaportal/v/5540/37/innova.bs/exportaciones
- UCI Machine Learning Repository, Online Retail II (Daqing Chen, 2019), CC BY 4.0: https://archive.ics.uci.edu/dataset/502/online+retail+ii

## Cómo está armado

| Carpeta | Qué tiene |
|---|---|
| `datos/` | Los CSV que carga el tablero |
| `pbip/` | El proyecto de Power BI (modelo TMDL e informe PBIR) |
| `scripts/` | Los scripts de Python que preparan los datos y generan el proyecto |
| `docs/modelo-y-medidas.md` | Tablas, relaciones y el DAX de cada medida |
| `tema/` | Tema de Power BI y monograma |
| `plantilla/` | La plantilla de Excel, con dos hojas de ejemplo |

Para abrirlo, seguí [`GUIA-paso-a-paso.md`](GUIA-paso-a-paso.md). El proyecto se generó con `scripts/build_pbip.py` y después `scripts/aplicar_marca.py`, que aplica la identidad visual: franja verde con el monograma, acentos dorados y tipografía Roboto.

## Parte de la serie «Kilos y pesos»

Seis tableros con datos públicos que desarman totales que parecen simples: ¿se vendió más, o se vendió más caro?

| Capítulo | Tablero | Pregunta |
|---|---|---|
| 1 | [Exportaciones de carne](https://github.com/jpberitan-data/exportaciones-carne-uruguay) | ¿El récord de 2025 fue de toneladas o de precio? |
| 2 | [Inflación de alimentos](https://github.com/jpberitan-data/inflacion-alimentos-uruguay) | ¿Qué empuja la inflación, y por qué la carne? |
| 3 | [Del puerto al súper](https://github.com/jpberitan-data/del-puerto-al-super) | Si afuera pagan más por la carne, ¿acá la pagamos más cara? |
| 4 | [Ventas de un comercio online](https://github.com/jpberitan-data/ventas-retail-online) | ¿Creció por más pedidos o por más ticket? |
| 5 | [Concentración de compradores](https://github.com/jpberitan-data/concentracion-de-compradores) | ¿Cuánto se depende de los clientes más grandes? |
| 6 | [Plantilla de precio, volumen y mezcla](https://github.com/jpberitan-data/plantilla-precio-volumen-mezcla) | ¿Cómo desarmar cualquier total en tres efectos? |

## Contacto

[LinkedIn](https://www.linkedin.com/in/jpberitan-data/)
