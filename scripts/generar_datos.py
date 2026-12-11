"""
Genera un conjunto de datos FICTICIO de matrícula y retención para un instituto técnico.

    python scripts/generar_datos.py      ->  data/estudiantes.csv, data/matriculas.csv

Modelo de datos (estrella simplificada):
- estudiantes.csv : una fila por estudiante (cohorte, programa, sede, jornada, estado final, causa de retiro)
- matriculas.csv  : una fila por estudiante y semestre cursado (hecho de matrícula)
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(2026)
OUT = Path(__file__).resolve().parents[1] / "data"

PROGRAMAS = {  # programa: (peso en la matrícula, probabilidad base de retiro por semestre)
    "Técnico en Sistemas": (0.26, 0.07),
    "Auxiliar Administrativo": (0.22, 0.09),
    "Auxiliar Contable": (0.18, 0.08),
    "Diseño Gráfico": (0.14, 0.11),
    "Auxiliar en Enfermería": (0.20, 0.05),
}
SEDES = {"Sede Norte": 0.6, "Sede Sur": 0.4}
JORNADAS = {"Diurna": 0.35, "Nocturna": 0.30, "Sabatina": 0.35}
CAUSAS = {"Económica": 0.38, "Laboral / horario": 0.24, "Rendimiento académico": 0.14,
          "Personal / familiar": 0.13, "Cambio de residencia": 0.06, "Otra": 0.05}
COHORTES = [f"{a}-{s}" for a in range(2021, 2027) for s in (1, 2)]
SEMESTRES_PROGRAMA = 4


def periodo_siguiente(p: str, k: int) -> str:
    a, s = map(int, p.split("-"))
    idx = a * 2 + (s - 1) + k
    return f"{idx // 2}-{idx % 2 + 1}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    ultimo = COHORTES[-1]
    estudiantes, matriculas = [], []
    sid = 10000
    for i, cohorte in enumerate(COHORTES):
        n = int(RNG.normal(260 + i * 12, 18))
        for _ in range(n):
            sid += 1
            prog = RNG.choice(list(PROGRAMAS), p=[v[0] for v in PROGRAMAS.values()])
            sede = RNG.choice(list(SEDES), p=list(SEDES.values()))
            jor = RNG.choice(list(JORNADAS), p=list(JORNADAS.values()))
            riesgo = PROGRAMAS[prog][1] * (1.25 if jor == "Nocturna" else 1.0) * (1.1 if sede == "Sede Sur" else 1.0)
            estado, causa = "Activo", ""
            for sem in range(1, SEMESTRES_PROGRAMA + 1):
                periodo = periodo_siguiente(cohorte, sem - 1)
                if periodo > ultimo:  # aún no ha llegado ese semestre
                    break
                matriculas.append({"id_estudiante": f"E{sid}", "periodo": periodo, "semestre": sem})
                # el primer semestre concentra más deserción
                if RNG.random() < riesgo * (1.6 if sem == 1 else 1.0):
                    estado = "Retirado"
                    causa = RNG.choice(list(CAUSAS), p=list(CAUSAS.values()))
                    break
                if sem == SEMESTRES_PROGRAMA:
                    estado = "Graduado"
            estudiantes.append({"id_estudiante": f"E{sid}", "cohorte": cohorte, "programa": prog,
                                "sede": sede, "jornada": jor, "estado": estado, "causa_retiro": causa})
    pd.DataFrame(estudiantes).to_csv(OUT / "estudiantes.csv", index=False, encoding="utf-8")
    pd.DataFrame(matriculas).to_csv(OUT / "matriculas.csv", index=False, encoding="utf-8")
    print(f"{len(estudiantes)} estudiantes · {len(matriculas)} matrículas -> {OUT}")


if __name__ == "__main__":
    main()
