from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "Sleep_health_and_lifestyle_dataset.csv"
carpeta=base / "machine_learning" / "models"
carpeta.mkdir(parents=True, exist_ok=True)

semilla=42

variables=[
    "Sleep Duration",
    "Quality of Sleep",
    "Physical Activity Level",
    "Stress Level",
    "Daily Steps"
]

# Cargar y limpiar los datos
print("Cargando dataset de habitos de vida...")

df=pd.read_csv(ruta_datos)
X=df[variables].copy()
X=X.apply(pd.to_numeric, errors="coerce").dropna()

print(f"Registros originales: {len(X)}")

X=X.drop_duplicates().reset_index(drop=True)

print(f"Perfiles diferentes: {len(X)}")
print("\nEstadisticas:")
print(X.describe())


# Penalizar las horas fuera del intervalo de 7 a 9
def transform_features(data):
    datos=data.copy()
    sueno=datos["Sleep Duration"]

    datos["Sleep Duration"]=np.maximum(7-sueno, 0)+np.maximum(sueno-9, 0)

    return datos


datos_transformados=transform_features(X)

# Estandarizar los datos
scaler=StandardScaler()
datos_escalados=scaler.fit_transform(datos_transformados)

# Probar distintos numeros de clusters
resultados={}
modelos={}

for k in range(2, 6):
    modelo=KMeans(
        n_clusters=k,
        random_state=semilla,
        n_init=20
    )

    clusters=modelo.fit_predict(datos_escalados)
    score=silhouette_score(datos_escalados, clusters)

    resultados[k]=float(score)
    modelos[k]=modelo

    print(f"Clusters: {k} | Silhouette: {score:.4f}")

# Escoger el modelo con mayor Silhouette
mejor_k=max(resultados, key=resultados.get)
modelo=modelos[mejor_k]

X["cluster"]=modelo.labels_

print(f"\nNumero de clusters elegido: {mejor_k}")
print("\nDistribucion de clusters:")
print(X["cluster"].value_counts())

# Estudiar los centroides
centros=modelo.cluster_centers_
centros_originales=scaler.inverse_transform(centros)

perfiles=pd.DataFrame(centros_originales, columns=variables)

print("\nPerfiles medios transformados:")
print(perfiles.round(2))

print("\nPerfiles medios originales:")
print(X.groupby("cluster")[variables].mean().round(2))

# Pesos para caracterizar los clusters
pesos=np.array([
     0.20,  # Desviacion del sueño
    -0.20,  # Calidad del sueño
    -0.15,  # Actividad fisica
     0.30,  # Estres
    -0.15   # Pasos diarios
])

puntos=centros @ pesos

minimo=puntos.min()
maximo=puntos.max()

# Pasar las puntuaciones a una escala de 0 a 100
if maximo==minimo:
    puntos_clusters=np.full(mejor_k, 50.0)
else:
    puntos_clusters=(puntos-minimo)/(maximo-minimo)*100

perfiles["score"]=puntos_clusters

print("\nPuntuaciones de los clusters:")

for i, score in enumerate(puntos_clusters):
    print(f"Cluster {i}: {score:.2f}/100")

# Guardar el modelo entrenado
bundle={
    "model": modelo,
    "scaler": scaler,
    "feature_columns": variables,
    "cluster_scores": puntos_clusters.tolist(),
    "best_model_name": "KMeans",
    "n_clusters": mejor_k
}

joblib.dump(bundle, carpeta / "modelo_lifestyle.joblib")

# Guardar las metricas
informe={
    "original_records": len(df),
    "unique_profiles": len(X),
    "silhouette_results": resultados,
    "best_k": mejor_k,
    "cluster_scores": puntos_clusters.tolist(),
    "weights": pesos.tolist()
}

with open(carpeta / "metricas_lifestyle.json", "w", encoding="utf-8") as file:
    json.dump(informe, file, indent=4)

X.to_csv(carpeta / "perfiles_lifestyle.csv", index=False)

print("\nEntrenamiento finalizado correctamente.")
print("Archivos guardados en:", carpeta)