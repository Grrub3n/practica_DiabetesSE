from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_selection import mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    brier_score_loss, confusion_matrix
)

base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "illness_dataset.csv"
carpeta=base / "machine_learning" / "experiments" / "mental_v1"

carpeta.mkdir(parents=True, exist_ok=True)

semilla=42
cantidades=[12, 15, 20, 30, 50, 185]

clases_positivas=[
    "Anxiety",
    "Generalized Anxiety Disorder (GAD)",
    "Social Anxiety Disorder",
    "Separation Anxiety Disorder",
    "Depression",
    "Major Depressive Disorder",
    "Persistent Depressive Disorder"
]

# Cargar y limpiar los datos
print("Cargando dataset de salud mental...")

df=pd.read_csv(ruta_datos)
df=df.drop_duplicates().reset_index(drop=True).copy()

X=df.drop(columns=["Disease"])
y=df["Disease"].isin(clases_positivas).astype(int)

print("Registros:", len(df))
print("Variables disponibles:", X.shape[1])

if not X.isin([0, 1]).all().all():
    raise ValueError("Existen variables no binarias")

# Separar los datos por perfiles
grupos=pd.util.hash_pandas_object(X, index=False)

splitter=StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=semilla)
folds=[indices for _, indices in splitter.split(X, y, grupos)]

train=np.concatenate(folds[2:])
val=folds[1]
test=folds[0]

X_train=X.iloc[train]
y_train=y.iloc[train]

X_val=X.iloc[val]
y_val=y.iloc[val]

X_test=X.iloc[test]
y_test=y.iloc[test]

print("\nDivision de datos:")

for nombre, etiquetas in [
    ("Entrenamiento", y_train),
    ("Validacion", y_val),
    ("Test", y_test)
]:
    print(f"{nombre}: {len(etiquetas)} registros | Positivos: {etiquetas.sum()} | Porcentaje positivos: {etiquetas.mean()*100:.2f}%")

# Elegir las variables mas informativas usando solo entrenamiento
informacion=mutual_info_classif(
    X_train,
    y_train,
    discrete_features=True,
    random_state=semilla
)

ranking=pd.DataFrame({
    "feature": X_train.columns,
    "mutual_information": informacion
})

ranking=ranking.sort_values(
    "mutual_information", ascending=False
).reset_index(drop=True)

ranking.to_csv(carpeta / "ranking_variables_mental.csv", index=False)

print("\nVariables mas informativas:")
print(ranking.head(20).round(4).to_string(index=False))


# Calcular las metricas
def evaluar(modelo, datos, real):
    probs=modelo.predict_proba(datos)[:, 1]
    pred=(probs>=0.5).astype(int)

    metricas={
        "accuracy": float(accuracy_score(real, pred)),
        "precision": float(precision_score(real, pred, zero_division=0)),
        "recall": float(recall_score(real, pred, zero_division=0)),
        "f1": float(f1_score(real, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(real, probs)),
        "average_precision": float(average_precision_score(real, probs)),
        "brier_score": float(brier_score_loss(real, probs)),
        "confusion_matrix": confusion_matrix(real, pred, labels=[0, 1]).tolist()
    }

    return metricas, probs


# Probar diferentes cantidades de variables
resultados=[]
modelos_entrenados={}

for n in cantidades:
    variables=ranking.head(n)["feature"].tolist()

    datos_train=X_train[variables]
    datos_val=X_val[variables]

    modelos={
        "Logistic_regression": LogisticRegression(
            max_iter=1000,
            random_state=semilla
        ),

        "Random_forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=15,
            min_samples_leaf=5,
            random_state=semilla,
            n_jobs=-1
        )
    }

    for nombre, modelo in modelos.items():
        print(f"\nEntrenando {nombre} con {n} variables")

        modelo.fit(datos_train, y_train)

        metricas, _=evaluar(modelo, datos_val, y_val)

        id_modelo=f"{nombre}_{n}"

        modelos_entrenados[id_modelo]={
            "model": modelo,
            "features": variables
        }

        resultado={
            "model_id": id_modelo,
            "model_name": nombre,
            "n_features": n,
            **metricas
        }

        resultados.append(resultado)

        for metrica, valor in metricas.items():
            if metrica!="confusion_matrix":
                print(f"{metrica}: {valor:.4f}")

# Comparar los modelos
tabla=pd.DataFrame(resultados)
tabla=tabla.sort_values("roc_auc", ascending=False)

columnas=[
    "model_name",
    "n_features",
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "average_precision",
    "brier_score"
]

print("\nCOMPARACION DE MODELOS EN VALIDACION")
print(tabla[columnas].round(4).to_string(index=False))

tabla.to_csv(carpeta / "comparacion_modelos_mental.csv", index=False)

# Buscar un modelo reducido con buen rendimiento
reducidos=tabla[tabla["n_features"]<=30]
mejor_auc=reducidos["roc_auc"].max()

# Permitir una perdida de hasta 0.02 en ROC-AUC
candidatos=reducidos[reducidos["roc_auc"]>=mejor_auc-0.02]

elegido=candidatos.sort_values(
    ["n_features", "roc_auc"],
    ascending=[True, False]
).iloc[0]

id_elegido=elegido["model_id"]
mejor_modelo=modelos_entrenados[id_elegido]["model"]
mejores_variables=modelos_entrenados[id_elegido]["features"]

print("\nMODELO SELECCIONADO")
print("Modelo:", elegido["model_name"])
print("Numero de variables:", len(mejores_variables))
print("ROC-AUC validacion:", elegido["roc_auc"])

print("\nVariables seleccionadas:")

for variable in mejores_variables:
    print("-", variable)

# Evaluar el modelo seleccionado en test
metricas_test, probs_test=evaluar(
    mejor_modelo, X_test[mejores_variables], y_test
)

print("\nRESULTADOS FINALES EN TEST")

for metrica, valor in metricas_test.items():
    if metrica!="confusion_matrix":
        print(f"{metrica}: {valor:.4f}")

print("\nMatriz de confusion:")
print(metricas_test["confusion_matrix"])

# Guardar el modelo inicial
bundle={
    "model": mejor_modelo,
    "best_model_name": elegido["model_name"],
    "feature_columns": mejores_variables,
    "positive_classes": clases_positivas,
    "target": "Anxiety_or_depression"
}

joblib.dump(bundle, carpeta / "modelo_mental.joblib")

# Guardar las metricas
informe={
    "records": len(df),
    "best_model": elegido["model_name"],
    "n_features": len(mejores_variables),
    "features": mejores_variables,
    "validation_results": resultados,
    "test_metrics": metricas_test
}

with open(carpeta / "metricas_mental.json", "w", encoding="utf-8") as file:
    json.dump(informe, file, indent=4)

pd.DataFrame({
    "real": y_test.to_numpy(),
    "score": probs_test*100,
    "prediction": (probs_test>=0.5).astype(int)
}).to_csv(carpeta / "predicciones_mental.csv", index=False)

print("\nEntrenamiento finalizado correctamente.")
print("Archivos guardados en:", carpeta)