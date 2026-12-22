# Modelo y medidas · Plantilla de precio, volumen y mezcla

Una tabla de hechos con los dos períodos y dos tablas chicas para el segmentador y la cascada. Los efectos se calculan ítem por ítem y suman la variación total.

## Tablas

| Tabla | Contenido |
|---|---|
| `Hechos` | Caso, Periodo (Base o Actual), Item, Cantidad, Importe |
| `Casos` | Lista de casos para el segmentador |
| `Efectos` | Categorías de la cascada: Base, Volumen, Mezcla, Precio |

## Medidas (16)

Van en la tabla `Medidas`. Los nombres tienen que ser exactamente estos, porque unas medidas usan otras.

### Base

**Caso elegido**

Caso del segmentador. Sin elegir, el de la carne.

```dax
Caso elegido =
SELECTEDVALUE ( Casos[Caso], "Carne por destino, 2024 a 2025" )
```

**Cantidad base** · formato `#,0.0`

```dax
Cantidad base =
VAR C = [Caso elegido]
RETURN
    CALCULATE ( SUM ( Hechos[Cantidad] ), Hechos[Periodo] = "Base", Hechos[Caso] = C )
```

**Cantidad actual** · formato `#,0.0`

```dax
Cantidad actual =
VAR C = [Caso elegido]
RETURN
    CALCULATE ( SUM ( Hechos[Cantidad] ), Hechos[Periodo] = "Actual", Hechos[Caso] = C )
```

**Importe base** · formato `#,0.0`

```dax
Importe base =
VAR C = [Caso elegido]
RETURN
    CALCULATE ( SUM ( Hechos[Importe] ), Hechos[Periodo] = "Base", Hechos[Caso] = C )
```

**Importe actual** · formato `#,0.0`

```dax
Importe actual =
VAR C = [Caso elegido]
RETURN
    CALCULATE ( SUM ( Hechos[Importe] ), Hechos[Periodo] = "Actual", Hechos[Caso] = C )
```

**Precio base** · formato `#,0.000`

```dax
Precio base =
DIVIDE ( [Importe base], [Cantidad base] )
```

**Precio actual** · formato `#,0.000`

```dax
Precio actual =
DIVIDE ( [Importe actual], [Cantidad actual] )
```

**Precio base promedio** · formato `#,0.000`

Precio promedio de todo el período base: valúa el efecto volumen.

```dax
Precio base promedio =
CALCULATE ( [Precio base], REMOVEFILTERS ( Hechos[Item] ) )
```

### Efectos

**Efecto volumen** · formato `+#,0.0;-#,0.0;0.0`

Cuánto cambia el importe si solo cambia la cantidad total, al precio promedio base. Se reparte entre ítems según su parte de la cantidad base.

```dax
Efecto volumen =
VAR Q0T = CALCULATE ( [Cantidad base], REMOVEFILTERS ( Hechos[Item] ) )
VAR Q1T = CALCULATE ( [Cantidad actual], REMOVEFILTERS ( Hechos[Item] ) )
VAR P0A = [Precio base promedio]
RETURN
    SUMX ( VALUES ( Hechos[Item] ), DIVIDE ( [Cantidad base], Q0T ) * ( Q1T - Q0T ) * P0A )
```

**Efecto mezcla** · formato `+#,0.0;-#,0.0;0.0`

Cuánto cambia porque se vende otra combinación: cambio de participación de cada ítem, a su precio base.

```dax
Efecto mezcla =
VAR Q0T = CALCULATE ( [Cantidad base], REMOVEFILTERS ( Hechos[Item] ) )
VAR Q1T = CALCULATE ( [Cantidad actual], REMOVEFILTERS ( Hechos[Item] ) )
VAR P0A = [Precio base promedio]
RETURN
    SUMX (
        VALUES ( Hechos[Item] ),
        VAR P0 = IF ( [Cantidad base] > 0, [Precio base], P0A )
        RETURN Q1T * ( DIVIDE ( [Cantidad actual], Q1T ) - DIVIDE ( [Cantidad base], Q0T ) ) * P0
    )
```

**Efecto precio** · formato `+#,0.0;-#,0.0;0.0`

Cuánto cambia porque cada ítem vale distinto: cambio de precio sobre la cantidad actual.

```dax
Efecto precio =
VAR Q0T = CALCULATE ( [Cantidad base], REMOVEFILTERS ( Hechos[Item] ) )
VAR Q1T = CALCULATE ( [Cantidad actual], REMOVEFILTERS ( Hechos[Item] ) )
VAR P0A = [Precio base promedio]
RETURN
    SUMX (
        VALUES ( Hechos[Item] ),
        VAR P0 = IF ( [Cantidad base] > 0, [Precio base], P0A )
        VAR P1 = IF ( [Cantidad actual] > 0, [Precio actual], P0 )
        RETURN [Cantidad actual] * ( P1 - P0 )
    )
```

**Variación total** · formato `+#,0.0;-#,0.0;0.0`

```dax
Variación total =
[Importe actual] - [Importe base]
```

**Efecto total del ítem** · formato `+#,0.0;-#,0.0;0.0`

```dax
Efecto total del ítem =
[Efecto volumen] + [Efecto mezcla] + [Efecto precio]
```

**Control (tiene que dar 0)** · formato `0.000`

Variación total menos los tres efectos. Si no da cero, el análisis no sale.

```dax
Control (tiene que dar 0) =
CALCULATE ( [Variación total] - [Efecto volumen] - [Efecto mezcla] - [Efecto precio], REMOVEFILTERS ( Hechos[Item] ) )
```

**Puente** · formato `#,0.0`

Valores de la cascada: base más los tres efectos da el importe actual.

```dax
Puente =
SWITCH (
    SELECTEDVALUE ( Efectos[Efecto] ),
    "Base", [Importe base],
    "Volumen", [Efecto volumen],
    "Mezcla", [Efecto mezcla],
    "Precio", [Efecto precio]
)
```

### Textos

**Unidades (texto)**

```dax
Unidades (texto) =
IF ( [Caso elegido] = "Carne por destino, 2024 a 2025", "Importes en millones de USD; cantidades en toneladas", "Importes en miles de libras; cantidades en unidades" )
```
