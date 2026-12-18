from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    brier_score_loss, confusion_matrix
)

base=Path(__file__).resolve().parent
ruta_datos=base.parent / "datasets" / "illness_dataset.csv"
carpeta=base / "experiments"
carpeta.mkdir(exist_ok=True)

semilla=42

# Recuperar las variables seleccionadas anteriormente
bundle=joblib.load(carpeta / "mental_v1" / "modelo_mental.joblib")
variables=bundle["feature_columns"]

clases_positivas=[
    "Anxiety",
    "Generalized Anxiety Disorder (GAD)",
    "Social Anxiety Disorder",
    "Separation Anxiety Disorder",
    "Depression",
    "Major Depressive Disorder",
    "Persistent Depressive Disorder"
]

# Cargar y limpiar el dataset
df=pd.read_csv(ruta_datos).drop_duplicates().reset_index(drop=True).copy()

X=df[variables].copy()
y=df["Disease"].isin(clases_positivas).astype(int)

grupos=pd.util.hash_pandas_object(X, index=False)

print("\nINFORMACION GENERAL")
print("Registros:", len(X))
print("Variables:", len(variables))
print("Perfiles unicos:", grupos.nunique())
print("Prevalencia positiva:", round(y.mean()*100, 2), "%")

# Separar los datos agrupando los perfiles identicos
splitter=StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=semilla)
folds=[indices for _, indices in splitter.split(X, y, grupos)]

test=folds[0]
val=folds[1]
train=np.concatenate(folds[2:])

X_train=X.iloc[train]
y_train=y.iloc[train]

X_val=X.iloc[val]
y_val=y.iloc[val]

X_test=X.iloc[test]
y_test=y.iloc[test]

# Comprobar que no hay perfiles compartidos
grupos_train=set(grupos.iloc[train])
grupos_val=set(grupos.iloc[val])
grupos_test=set(grupos.iloc[test])

assert not grupos_train.intersection(grupos_val)
assert not grupos_train.intersection(grupos_test)
assert not grupos_val.intersection(grupos_test)

print("\nPARTICIONES")

for nombre, datos, target, grupo in [
    ("Train", X_train, y_train, grupos_train),
    ("Validation", X_val, y_val, grupos_val),
    ("Test", X_test, y_test, grupos_test)
]:
    print(f"{nombre}: {len(datos)} registros | {len(grupo)} perfiles | Positivos={target.mean()*100:.2f}%")

    if target.nunique()<2:
        raise ValueError(f"La particion {nombre} no contiene ambas clases")

print("\nPerfiles compartidos entre particiones: 0")

# Modelos que se van a comparar
modelos={
    "Logistic_regression": LogisticRegression(
        max_iter=1000,
        random_state=semilla
    ),

    "Logistic_regularized": LogisticRegression(
        C=0.1,
        max_iter=1000,
        random_state=semilla
    ),

    "Random_forest": RandomForestClassifier(
        n_estimators=150,
        max_depth=15,
        min_samples_leaf=5,
        random_state=semilla,
        n_jobs=-1
    ),

    "Random_forest_regularized": RandomForestClassifier(
        n_estimators=200,
        max_depth=6,
        min_samples_leaf=20,
        random_state=semilla,
        n_jobs=-1
    ),

    "Hist_gradient_boosting": HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.05,
        max_leaf_nodes=15,
        min_samples_leaf=20,
        l2_regularization=1,
        early_stopping=False,
        random_state=semilla
    )
}


# Calcular metricas de un modelo
def evaluar(modelo, datos, real):
    probs=modelo.predict_proba(datos)[:, 1]
    pred=(probs>=0.5).astype(int)

    return {
        "accuracy": float(accuracy_score(real, pred)),
        "precision": float(precision_score(real, pred, zero_division=0)),
        "recall": float(recall_score(real, pred, zero_division=0)),
        "f1": float(f1_score(real, pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(real, probs)),
        "average_precision": float(average_precision_score(real, probs)),
        "brier_score": float(brier_score_loss(real, probs)),
        "mean_probability": float(probs.mean()),
        "confusion_matrix": confusion_matrix(real, pred).tolist()
    }


# Entrenar y evaluar los modelos
resultados={}

print("\nENTRENAMIENTO")

for nombre, modelo in modelos.items():
    print(f"\nEntrenando: {nombre}")

    modelo.fit(X_train, y_train)
    metricas=evaluar(modelo, X_val, y_val)

    resultados[nombre]=metricas

    print(json.dumps(metricas, indent=4))

tabla=pd.DataFrame(resultados).T
tabla=tabla.sort_values("roc_auc", ascending=False)

print("\nCOMPARACION")
print(tabla.drop(columns=["confusion_matrix"]).round(4).to_string())

# Comprobar el comportamiento con sintomas aislados
sin_sintomas=pd.DataFrame(
    np.zeros((1, len(variables))), columns=variables
)

un_sintoma=pd.DataFrame(
    np.eye(len(variables)), columns=variables
)

resultados_sintomas=[]

print("\nSINTOMAS AISLADOS")

for nombre, modelo in modelos.items():
    score_base=modelo.predict_proba(sin_sintomas)[0, 1]*100
    scores=modelo.predict_proba(un_sintoma)[:, 1]*100

    pos_max=int(np.argmax(scores))

    resultado={
        "model": nombre,
        "baseline_score": float(score_base),
        "mean_single_score": float(scores.mean()),
        "max_single_score": float(scores.max()),
        "max_symptom": variables[pos_max],
        "single_above_50": int((scores>=50).sum()),
        "single_above_70": int((scores>=70).sum())
    }

    resultados_sintomas.append(resultado)
    print(json.dumps(resultado, indent=4))

tabla_sintomas=pd.DataFrame(resultados_sintomas)

# Guardar los modelos y las particiones
joblib.dump({
    "models": modelos,
    "feature_columns": variables,
    "positive_classes": clases_positivas,
    "train_indices": train,
    "validation_indices": val,
    "test_indices": test
}, carpeta / "optimized_mental_models.joblib")

# Guardar las metricas
tabla.to_csv(carpeta / "mental_model_comparison.csv")
tabla_sintomas.to_csv(carpeta / "mental_model_behavior.csv", index=False)

with open(carpeta / "optimized_mental_metrics.json", "w", encoding="utf-8") as file:
    json.dump(resultados, file, indent=4)

print("\nExperimento finalizado.")
print("Resultados guardados en:", carpeta)
print("El conjunto de test no se ha evaluado.")
print("El modelo de produccion no se ha modificado.")