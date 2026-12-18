from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

base=Path(__file__).resolve().parent
carpeta=base / "experiments"
carpeta.mkdir(exist_ok=True)

# Diferentes combinaciones de pesos
versiones={
    "V1_actual": {"diabetes": 0.70, "lifestyle": 0.20, "mental": 0.10},
    "V2_prioridad_diabetes": {"diabetes": 0.80, "lifestyle": 0.15, "mental": 0.05},
    "V3_prioridad_alta": {"diabetes": 0.90, "lifestyle": 0.07, "mental": 0.03},
    "V4_solo_diabetes": {"diabetes": 1.00, "lifestyle": 0.00, "mental": 0.00}
}

categorias=["Muy bajo", "Bajo", "Medio", "Alto", "Muy alto"]


def categoria_hibrida(score):
    limites=[20, 40, 60, 80]
    posicion=sum(score>limite for limite in limites)
    return categorias[posicion]


def categoria_diabetes(score):
    limites=[2.07, 6.00, 14.04, 28.47]
    posicion=sum(score>limite for limite in limites)
    return categorias[posicion]


# Calcular el indice segun los pesos y la modalidad
def calcular_score(diabetes, lifestyle, mental, pesos, completa=True):
    valores={
        "diabetes": diabetes,
        "lifestyle": lifestyle,
        "mental": mental
    }

    pesos_usados=pesos.copy()

    if not completa:
        pesos_usados.pop("mental")

    total=sum(pesos_usados.values())

    pesos_norm={
        nombre: peso/total
        for nombre, peso in pesos_usados.items()
    }

    return sum(valores[nombre]*peso for nombre, peso in pesos_norm.items())


# Perfiles para comparar las ponderaciones
perfiles={
    "Favorable": [0.48, 12.78, 0.40],
    "Intermedio": [15.68, 30.97, 19.81],
    "Desfavorable": [64.52, 64.72, 60.08],
    "Diabetes_alta_buenos_habitos": [70, 10, 5],
    "Diabetes_baja_malos_habitos": [5, 85, 10],
    "Diabetes_baja_sintomas_mentales": [5, 15, 50],
    "Diabetes_alta_malos_habitos": [80, 85, 20],
    "Diabetes_media_buenos_habitos": [25, 10, 5],
    "Diabetes_media_malos_habitos": [25, 85, 50],
    "Todos_favorables": [0, 0, 0],
    "Todos_desfavorables": [100, 100, 100]
}

resultados=[]

for nombre, valores in perfiles.items():
    diabetes, lifestyle, mental=valores

    fila={
        "profile": nombre,
        "diabetes": diabetes,
        "lifestyle": lifestyle,
        "mental": mental
    }

    for version, pesos in versiones.items():
        fila[version]=calcular_score(diabetes, lifestyle, mental, pesos)

    resultados.append(fila)

tabla_perfiles=pd.DataFrame(resultados)

print("\nPERFILES EXPERIMENTALES")
print(tabla_perfiles.round(2).to_string(index=False))

# Comparar las categorias obtenidas
tabla_cat=pd.DataFrame({
    "profile": tabla_perfiles["profile"],
    "diabetes_category": tabla_perfiles["diabetes"].apply(categoria_diabetes)
})

for version in versiones:
    tabla_cat[version]=tabla_perfiles[version].apply(categoria_hibrida)

print("\nCOMPARACION DE CATEGORIAS")
print(tabla_cat.to_string(index=False))

# Generar combinaciones de 0 a 100 en pasos de 5
niveles=np.arange(0, 101, 5)

combinaciones=pd.DataFrame(
    list(product(niveles, repeat=3)),
    columns=["diabetes", "lifestyle", "mental"]
)

print("\nCOMBINACIONES SINTETICAS")
print("Total de combinaciones:", len(combinaciones))

for version, pesos in versiones.items():
    combinaciones[version]=(
        combinaciones["diabetes"]*pesos["diabetes"]
        + combinaciones["lifestyle"]*pesos["lifestyle"]
        + combinaciones["mental"]*pesos["mental"]
    )

nombres=list(versiones.keys())

print("\nESTADISTICAS")
print(combinaciones[nombres].describe().round(3).to_string())

print("\nCORRELACION SPEARMAN")
print(combinaciones[nombres].corr(method="spearman").round(4).to_string())

# Diferencias respecto a la puntuacion de diabetes
desviaciones=[]

for version in versiones:
    diferencia=combinaciones[version]-combinaciones["diabetes"]

    desviaciones.append({
        "version": version,
        "mean_absolute_difference": diferencia.abs().mean(),
        "max_increase": diferencia.max(),
        "max_decrease": diferencia.min(),
        "mean_difference": diferencia.mean()
    })

tabla_desv=pd.DataFrame(desviaciones)

print("\nDESVIACION RESPECTO A DIABETES")
print(tabla_desv.round(3).to_string(index=False))

# Cuanto influye cada subsistema en el resultado
sensibilidad=[]

for version, pesos in versiones.items():
    for subsistema, peso in pesos.items():
        sensibilidad.append({
            "version": version,
            "subsystem": subsistema,
            "weight": peso,
            "change_per_10_points": 10*peso,
            "maximum_contribution": 100*peso
        })

tabla_sens=pd.DataFrame(sensibilidad)

print("\nSENSIBILIDAD")
print(tabla_sens.round(3).to_string(index=False))

# Comparar modalidad basica y completa
modalidades=[]

for nombre, valores in perfiles.items():
    diabetes, lifestyle, mental=valores

    for version, pesos in versiones.items():
        basica=calcular_score(diabetes, lifestyle, mental, pesos, completa=False)
        completa=calcular_score(diabetes, lifestyle, mental, pesos, completa=True)

        modalidades.append({
            "profile": nombre,
            "version": version,
            "basic_score": basica,
            "complete_score": completa,
            "difference": completa-basica,
            "basic_category": categoria_hibrida(basica),
            "complete_category": categoria_hibrida(completa)
        })

tabla_modos=pd.DataFrame(modalidades)

print("\nMODALIDAD BASICA Y COMPLETA")
print(tabla_modos.round(2).to_string(index=False))

# Porcentaje de combinaciones en cada categoria
distribucion={}

for version in versiones:
    distribucion[version]=(
        combinaciones[version]
        .apply(categoria_hibrida)
        .value_counts(normalize=True)
        .reindex(categorias, fill_value=0)*100
    )

tabla_dist=pd.DataFrame(distribucion)

print("\nDISTRIBUCION DE CATEGORIAS (%)")
print(tabla_dist.round(2).to_string())

# Guardar los resultados
tabla_perfiles.to_csv(carpeta / "hybrid_profile_comparison.csv", index=False)
tabla_cat.to_csv(carpeta / "hybrid_category_comparison.csv", index=False)
combinaciones.to_csv(carpeta / "hybrid_synthetic_grid.csv", index=False)
tabla_desv.to_csv(carpeta / "hybrid_deviation.csv", index=False)
tabla_sens.to_csv(carpeta / "hybrid_sensitivity.csv", index=False)
tabla_modos.to_csv(carpeta / "hybrid_mode_comparison.csv", index=False)
tabla_dist.to_csv(carpeta / "hybrid_category_distribution.csv")

# Grafica de los perfiles
tabla_perfiles.set_index("profile")[nombres].plot(kind="bar", figsize=(15, 7))

plt.ylabel("Puntuacion global")
plt.ylim(0, 100)
plt.title("Comparacion de pesos del sistema hibrido")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(carpeta / "hybrid_profiles.png", dpi=150)
plt.close()

# Grafica de las desviaciones
tabla_desv.set_index("version")["mean_absolute_difference"].plot(
    kind="bar", figsize=(10, 6)
)

plt.ylabel("Diferencia absoluta media")
plt.title("Desviacion respecto al modelo de diabetes")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(carpeta / "hybrid_deviation.png", dpi=150)
plt.close()

# Grafica de distribucion de categorias
tabla_dist.T.plot(kind="bar", stacked=True, figsize=(10, 6))

plt.ylabel("Porcentaje de combinaciones")
plt.ylim(0, 100)
plt.title("Distribucion sintetica de categorias")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(carpeta / "hybrid_categories.png", dpi=150)
plt.close()

print("\nExperimento finalizado.")
print("Resultados guardados en:", carpeta)
print("El sistema de produccion no se ha modificado.")