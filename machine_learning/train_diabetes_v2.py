from pathlib import Path
import json
import time
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    brier_score_loss, confusion_matrix
)

base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "diabetes1.csv"
carpeta=base / "machine_learning" / "experiments"

carpeta.mkdir(parents=True, exist_ok=True)
semilla=42

# Cargar dataset
df=pd.read_csv(ruta_datos)
df["target"]=(df["Diabetes_012"]>0).astype(int)

X=df.drop(columns=["Diabetes_012", "target"])
y=df["target"]

# Agrupar los perfiles que tienen las mismas variables
grupos=pd.util.hash_pandas_object(X, index=False)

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

print("\nPARTICIONES")

for nombre, datos, target in [
    ("Entrenamiento", X_train, y_train),
    ("Validacion", X_val, y_val),
    ("Test", X_test, y_test)
]:
    print(f"{nombre}: {len(datos)} registros | Positivos: {target.mean()*100:.2f}%")

# Comprobar que no hay perfiles en varias particiones
grupos_train=set(grupos.iloc[train])
grupos_val=set(grupos.iloc[val])
grupos_test=set(grupos.iloc[test])

assert grupos_train.isdisjoint(grupos_val)
assert grupos_train.isdisjoint(grupos_test)
assert grupos_val.isdisjoint(grupos_test)

print("\nSolapamiento entre particiones: 0")

# Modelos que se van a probar
modelos={
    "Logistic_regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=1000,
            random_state=semilla
        ))
    ]),

    "Logistic_regression_balanced": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=semilla
        ))
    ]),

    "Random_forest": RandomForestClassifier(
        n_estimators=150,
        max_depth=15,
        min_samples_leaf=10,
        random_state=semilla,
        n_jobs=-1
    ),

    "Random_forest_balanced": RandomForestClassifier(
        n_estimators=150,
        max_depth=15,
        min_samples_leaf=10,
        class_weight="balanced",
        random_state=semilla,
        n_jobs=-1
    ),

    "Hist_gradient_boosting": HistGradientBoostingClassifier(
        max_iter=200,
        learning_rate=0.1,
        max_leaf_nodes=31,
        early_stopping=False,
        random_state=semilla
    )
}


# Calcular las metricas del modelo
def evaluar(real, probs, umbral=0.5):
    pred=(probs>=umbral).astype(int)

    return {
        "accuracy": float(accuracy_score(real, pred)),
        "precision": float(precision_score(real, pred, zero_division=0)),
        "recall": float(recall_score(real, pred)),
        "f1": float(f1_score(real, pred)),
        "roc_auc": float(roc_auc_score(real, probs)),
        "average_precision": float(average_precision_score(real, probs)),
        "brier_score": float(brier_score_loss(real, probs)),
        "confusion_matrix": confusion_matrix(real, pred).tolist()
    }


# Entrenar y evaluar cada modelo
resultados={}

for nombre, modelo in modelos.items():
    print(f"\n{nombre}")

    inicio=time.time()

    modelo.fit(X_train, y_train)
    probs=modelo.predict_proba(X_val)[:, 1]

    metricas=evaluar(y_val, probs)
    metricas["training_time"]=round(time.time()-inicio, 2)

    resultados[nombre]=metricas

    for metrica, valor in metricas.items():
        if isinstance(valor, float):
            print(f"{metrica}: {valor:.4f}")
        else:
            print(f"{metrica}: {valor}")

# Comparar los modelos segun ROC-AUC
tabla=pd.DataFrame(resultados).T
tabla=tabla.sort_values("roc_auc", ascending=False)

columnas=[
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "average_precision",
    "brier_score",
    "training_time"
]

print("\nCOMPARACION FINAL")
print(tabla[columnas].round(4).to_string())

# Guardar los resultados
tabla.to_csv(carpeta / "comparison_diabetes_v2.csv")

with open(carpeta / "metrics_diabetes_v2.json", "w", encoding="utf-8") as file:
    json.dump(resultados, file, indent=4)

print("\nResultados guardados en:", carpeta)
print("El modelo de produccion no se ha modificado.")