from pathlib import Path
import os

"""Build the student-level analysis dataset: Aprender 2024 secondary census
students merged with the principal (directivos) questionnaire.

Key variables
  Outcome:   mpuntaje (math scaled score), lpuntaje (language)
  Teacher time block (principal q32, 1=no problem ... 4=grave problem):
    dp32f teacher absenteeism, dp32g teacher lateness, dp32h class suspensions
    dp31  daily hours of instruction (1=3h or less ... 5=7h or more)
  Teacher quality / resources block: dp32n training deficit, dp32m lack of
    materials, dp32l infrastructure problems
  SES block: NSE_puntaje, Nivel_Ed_Madre
  Student block: sex (ap03), own absences (ap27), repitencia, sobreedad, migracion
  Structure: sector (1=state, 2=private), ambito (1=rural, 2=urban), jurisdiccion
"""
import pandas as pd
import numpy as np

DATA = str(Path(os.environ.get("APRENDER2024_DATA_DIR", Path(__file__).resolve().parents[1] / "data")))
OUT = str(Path(__file__).resolve().parent)

stu_cols = ["jurisdiccion", "ID", "idalumno", "sector", "ambito", "ap03", "ap14",
            "ap27", "edadA_junio2024", "sobreedad", "migracion", "repitencia",
            "clima", "NSE_puntaje", "NSE_nivel", "region", "Nivel_Ed_Madre",
            "Nivel_Ed_Padre", "ponder", "ponderM", "ponderL",
            "lpuntaje", "mpuntaje", "ldesemp", "mdesemp"]

stu = pd.read_csv(f"{DATA}/Aprender_2024_Estudiantes_5_6grado_Secundaria_Censal.csv",
                  sep=";", decimal=",", usecols=stu_cols, encoding="utf-8-sig",
                  low_memory=False)
print("students:", stu.shape)

dir_cols = ["jurisdiccion", "ID", "sector", "ambito", "dp31"] + \
           [f"dp32{c}" for c in "abcdefghijklmn"]
dirs = pd.read_csv(f"{DATA}/Aprender_2024_Directivos_Secundaria_Censal.csv",
                   sep=";", decimal=",", usecols=dir_cols, encoding="utf-8-sig",
                   low_memory=False)
print("principals:", dirs.shape, "unique schools:", dirs["ID"].nunique())

# One principal record per school (drop duplicates / fully-empty questionnaires)
dp_items = ["dp31"] + [f"dp32{c}" for c in "abcdefghijklmn"]
dirs[dp_items] = dirs[dp_items].apply(pd.to_numeric, errors="coerce")
dirs = dirs.dropna(subset=[f"dp32{c}" for c in "fgh"], how="all")
dirs = dirs.sort_values("ID").drop_duplicates(subset=["ID"], keep="first")
print("principals with q32 answered:", dirs.shape)

m = stu.merge(dirs[["ID"] + dp_items], on="ID", how="inner",
              validate="many_to_one")
print("merged:", m.shape, "schools:", m['ID'].nunique())

for c in ["mpuntaje", "lpuntaje", "NSE_puntaje", "ponder", "ponderM", "ponderL",
          "clima", "edadA_junio2024"]:
    m[c] = pd.to_numeric(m[c], errors="coerce")

print(m[["mpuntaje", "lpuntaje", "NSE_puntaje"] + dp_items].describe().T
      [["count", "mean", "std", "min", "max"]])
print("\nmissingness (%):")
print((m.isna().mean() * 100).round(1).sort_values(ascending=False).head(20))

m.to_parquet(f"{OUT}/aprender2024_merged.parquet", index=False)
print("saved parquet")
