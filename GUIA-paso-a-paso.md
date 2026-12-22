# Guía paso a paso (PC con Windows y Power BI Desktop)

Tiempo estimado: 15 a 20 minutos.

## 1. Preparar la carpeta

1. Copiá este repositorio a la PC.
2. Creá `C:\PlantillaPVM\` y copiá adentro la carpeta `datos` con el CSV `hechos.csv`. Tiene que quedar `C:\PlantillaPVM\datos\`.
   Si preferís otra ubicación, después cambiás el parámetro `CarpetaDatos` (paso 3).
3. Instalá la fuente Roboto (gratuita en Google Fonts) para que el tablero se vea con la tipografía de la marca.

## 2. Activar el formato de proyecto (una sola vez)

En Power BI Desktop: Archivo > Opciones y configuración > Opciones > Características en versión preliminar. Activá **Guardar como proyecto de Power BI (.pbip)**, **Almacenar el modelo semántico con formato TMDL** y **Almacenar informes con el formato PBIR**. Reiniciá Power BI Desktop. Si ya lo hiciste para otro tablero de la serie, no hace falta repetirlo.

## 3. Abrir y actualizar

1. Abrí `pbip/PlantillaPVM.pbip`.
2. Si tus datos no están en `C:\PlantillaPVM\datos\`: Inicio > Transformar datos > Editar parámetros > `CarpetaDatos`. Poné tu ruta terminada en `\`.
3. Inicio > **Actualizar**. Los datos no viajan dentro del proyecto, así que hasta que actualices los visuales aparecen vacíos.
4. Comprobá: con el caso de la carne, volumen **+209,6**, mezcla **+73,2**, precio **+370,6** y control **0**. Con el comercio, volumen **−512,9**, mezcla **+593,6**, precio **+177,6** y control **0**.

## 4. Revisar y pulir

El proyecto se generó fuera de Power BI Desktop y no se pudo abrir para probarlo. Lo más sólido es el modelo (tablas, relaciones y medidas); los visuales son una base. Revisá que las barras estén ordenadas, que la cascada muestre la barra de total al final y que los textos no se corten.

## Usar la plantilla con tus datos

Reemplazá `datos/hechos.csv` por tus datos, con estas columnas: `Caso` (un nombre para el análisis), `Periodo` (`Base` o `Actual`), `Item` (producto, cliente, destino…), `Cantidad` e `Importe`. Agregá tu caso a la tabla `Casos` (Modelado > tabla `Casos`, editar el DATATABLE) y actualizá. Si preferís Excel, usá `plantilla/plantilla-precio-volumen-mezcla.xlsx`.

## 5. Guardar como .pbix y sacar capturas

Archivo > Guardar como > **Archivo de Power BI (.pbix)**. Las capturas de cada página van en `capturas/`.

## 6. Plan B: si el proyecto no abre

Armá el tablero en un archivo nuevo: cargá los CSV de `datos/` (números con configuración regional Inglés, Estados Unidos), creá las tablas calculadas y las medidas copiando el DAX de `docs/modelo-y-medidas.md`, y armá las páginas como se describen en el README.
