# Medidas DAX equivalentes (Power BI)

Modelo: `Estudiantes` (dimensión, una fila por estudiante) y `Matriculas` (hechos, una fila por estudiante y periodo), relacionadas por `id_estudiante` (1:*). Tabla `Periodo` con `periodo` e `indice` (año × 2 + semestre − 1) para ordenar y comparar.

```dax
Matriculados =
DISTINCTCOUNT ( Matriculas[id_estudiante] )

Matriculados mismo semestre año anterior =
VAR idx = MAX ( Periodo[indice] )
RETURN
    CALCULATE ( [Matriculados], REMOVEFILTERS ( Periodo ), Periodo[indice] = idx - 2 )

Variación anual matrícula % =
DIVIDE ( [Matriculados] - [Matriculados mismo semestre año anterior],
         [Matriculados mismo semestre año anterior] )

Nuevos =
CALCULATE ( [Matriculados], Matriculas[semestre] = 1 )

Continuantes =
[Matriculados] - [Nuevos]

-- Retención de 1.º a 2.º semestre: de los que iniciaron, cuántos se matricularon en 2.º
Iniciaron =
CALCULATE ( DISTINCTCOUNT ( Estudiantes[id_estudiante] ), Matriculas[semestre] = 1 )

Pasaron a 2.º =
CALCULATE ( DISTINCTCOUNT ( Estudiantes[id_estudiante] ), Matriculas[semestre] = 2 )

Retención 1→2 % =
DIVIDE ( [Pasaron a 2.º], [Iniciaron] )

Tasa de graduación % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Estudiantes ), Estudiantes[estado] = "Graduado" ),
    CALCULATE ( COUNTROWS ( Estudiantes ), Estudiantes[estado] IN { "Graduado", "Retirado" } )
)

Deserción acumulada % =
DIVIDE (
    CALCULATE ( COUNTROWS ( Estudiantes ), Estudiantes[estado] = "Retirado" ),
    CALCULATE ( COUNTROWS ( Estudiantes ), Estudiantes[estado] IN { "Graduado", "Retirado" } )
)

-- Supervivencia por cohorte (matriz: filas = cohorte, columnas = semestre)
% de la cohorte que sigue =
DIVIDE (
    [Matriculados],
    CALCULATE ( COUNTROWS ( Estudiantes ), REMOVEFILTERS ( Matriculas[semestre] ) )
)
```

> Nota: en el tablero de Python, la tasa de graduación y la deserción se calculan solo sobre cohortes con el ciclo cerrado (4 semestres cumplidos), para no subestimar los retiros de las cohortes recientes. En Power BI se logra filtrando la tabla `Estudiantes` por esas cohortes.
