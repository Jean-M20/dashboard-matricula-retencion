# 📊 Dashboard de matrícula y retención estudiantil

Tablero interactivo para seguir **matrícula, retención y deserción** en un instituto técnico: cuántos estudiantes hay por periodo, qué programas y jornadas retienen mejor, por qué se retiran y qué porcentaje de cada cohorte sigue matriculado.

> Proyecto de portafolio con **datos 100 % ficticios** generados por código. Reproduce el tipo de análisis que hago con datos académicos reales, sin exponer información de ninguna institución.

![Dashboard](docs/dashboard.png)

## Preguntas que responde

| Pregunta | Visual |
|---|---|
| ¿Cuántos matriculados hay y cómo cambian frente al mismo semestre del año anterior? | KPI + línea nuevos vs continuantes |
| ¿Qué programas pierden más estudiantes entre 1.º y 2.º semestre? | Barras de retención por programa |
| ¿Por qué se retiran? | Barras de causas de retiro |
| ¿Cómo se comporta cada cohorte en el tiempo? | Mapa de calor de supervivencia por cohorte |
| ¿La jornada o la sede influyen? | Barras agrupadas por jornada y sede |

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
python scripts/generar_datos.py         # crea data/estudiantes.csv y data/matriculas.csv
python scripts/construir_dashboard.py   # crea docs/index.html
```

Abre `docs/index.html` en el navegador (o actívalo con **GitHub Pages** desde la carpeta `/docs`). Cada gráfico muestra el detalle al pasar el cursor.

## Modelo de datos

```mermaid
erDiagram
    ESTUDIANTES ||--o{ MATRICULAS : "se matricula"
    ESTUDIANTES {
        string id_estudiante PK
        string cohorte
        string programa
        string sede
        string jornada
        string estado "Activo | Retirado | Graduado"
        string causa_retiro
    }
    MATRICULAS {
        string id_estudiante FK
        string periodo
        int semestre
    }
```

## Definiciones de los indicadores

- **Retención 1.º → 2.º**: estudiantes que se matricularon en 2.º semestre ÷ estudiantes que iniciaron, solo para cohortes que ya tuvieron la oportunidad de pasar.
- **Tasa de graduación / deserción**: sobre cohortes con el ciclo de 4 semestres cerrado, para no sesgar con cohortes recientes.
- **Supervivencia por cohorte**: % de cada cohorte matriculado en el semestre *n*.

Las mismas medidas escritas en **DAX para Power BI** están en [`docs/medidas_dax.md`](docs/medidas_dax.md).

## Hallazgos del conjunto ficticio

- La mayor caída ocurre entre 1.º y 2.º semestre: es el punto donde una intervención temprana rinde más.
- Las causas **económica** y **laboral/horario** explican cerca de dos de cada tres retiros: apuntan a becas, financiación y flexibilidad de jornada más que a refuerzo académico.
- La jornada **nocturna** retiene menos que la diurna y la sabatina.

---

**English summary** — Interactive enrollment and retention dashboard for a technical institute, built with Python (pandas + Plotly) on fully synthetic data. Includes KPI tiles, new vs returning enrollment, first-to-second-semester retention by program, dropout reasons, cohort survival heatmap, and equivalent DAX measures for Power BI.

**Stack:** Python · pandas · Plotly · Power BI (DAX) · **Autor:** [Jean Manotas](https://www.linkedin.com/in/jean-manotas) · Licencia MIT
