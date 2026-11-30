# NG165-EMB-001 KiCad FIX1

Corrige el error de importación reportado en KiCad 10: la versión original contenía saltos de línea físicos dentro de cadenas entrecomilladas del archivo `NG165_EMB_001.kicad_sch`, provocando "Cadena delimitada sin terminar" en la línea 9.

## Aplicación

1. Descarga este archivo `NG165_EMB_001.kicad_sch`.
2. En tu copia local del proyecto, reemplaza:
   `KiCad/NG165_EMB_001.kicad_sch`
3. Conserva el resto de la carpeta KiCad y abre `NG165_EMB_001.kicad_pro`.

FIX1 escapa los saltos de línea de los textos como secuencias `\n` y añade el bloque `(lib_symbols)` vacío del esquema gráfico.

## Límites

Este archivo corrige la sintaxis que impide abrir el esquema. El contenido sigue siendo un diagrama funcional gráfico; no es todavía un esquemático eléctrico pin-a-pin. ERC/DRC y validación nativa con KiCad deben ejecutarse después de abrirlo. No está liberado para fabricación.
