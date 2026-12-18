from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import StratifiedGroupKFold, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import (
    roc_auc_score, average_precision_score, brier_score_loss,
    precision_score, recall_score, f1_score,
    accuracy_score, confusion_matrix
)

base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "diabetes1.csv"
carpeta=base / "machine_learning" / "experiments"

carpeta.mkdir(parents=True, exist_ok=True)
semilla=42

# Cargar los datos
df=pd.read_csv(ruta_datos)
df["target"]=(df["Diabetes_012"]>0).astype(int)

X=df.drop(columns=["Diabetes_012", "target"])
y=df["target"]

grupos=pd.util.hash_pandas_object(X, index=False)

# Dividir los datos manteniendo los perfiles iguales juntos
splitter=StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=semilla)
folds=[indices for _, indices in splitter.split(X, y, grupos)]

# folds[0] se reserva para el test final
val=folds[1]
train=np.concatenate(folds[2:])

X_train=X.iloc[train]
y_train=y.iloc[train]

X_val=X.iloc[val]
y_val=y.iloc[val]

grupos_train=grupos.iloc[train]

# Modelos y parametros que se quieren probar
configuraciones={
    "Random_forest": {
        "model": RandomForestClassifier(random_state=semilla, n_jobs=1),
        "parameters": {
            "n_estimators": [100, 150, 200, 300],
            "max_depth": [8, 12, 15, 20, None],
            "min_samples_leaf": [5, 10, 20, 40],
            "min_samples_split": [2, 10, 20],
            "max_features": ["sqrt", 0.5, 0.8]
        }
    },
    "Hist_gradient_boosting": {
        "model": HistGradientBoostingClassifier(
            random_state=semilla, early_stopping=False
        ),
        "parameters": {
            "max_iter": [100, 200, 300],
            "learning_rate": [0.03, 0.05, 0.1],
            "max_leaf_nodes": [15, 31, 63],
            "max_depth": [3, 5, 8, None],
            "min_samples_leaf": [10, 20, 40, 80],
            "l2_regularization": [0, 0.1, 1, 5]
        }
    }
}

# Validacion cruzada dentro del conjunto de entrenamiento
cv=StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=semilla)

resultados={}
modelos={}

for nombre, config in configuraciones.items():
    print(f"\nOPTIMIZANDO {nombre}")

    busqueda=RandomizedSearchCV(
        estimator=config["model"],
        param_distributions=config["parameters"],
        n_iter=12,
        scoring="roc_auc",
        cv=cv,
        n_jobs=2,
        verbose=2,
        random_state=semilla,
        refit=True
    )

    busqueda.fit(X_train, y_train, groups=grupos_train)

    mejor_modelo=busqueda.best_estimator_

    # Evaluar el mejor modelo en validacion
    probs=mejor_modelo.predict_proba(X_val)[:, 1]
    pred=(probs>=0.5).astype(int)

    metricas={
        "best_parameters": busqueda.best_params_,
        "cv_roc_auc": float(busqueda.best_score_),
        "roc_auc": float(roc_auc_score(y_val, probs)),
        "average_precision": float(average_precision_score(y_val, probs)),
        "brier_score": float(brier_score_loss(y_val, probs)),
        "accuracy": float(accuracy_score(y_val, pred)),
        "precision": float(precision_score(y_val, pred, zero_division=0)),
        "recall": float(recall_score(y_val, pred)),
        "f1": float(f1_score(y_val, pred)),
        "confusion_matrix": confusion_matrix(y_val, pred).tolist()
    }

    resultados[nombre]=metricas
    modelos[nombre]=mejor_modelo

    print("\nMejores parametros:")
    print(busqueda.best_params_)

    print("\nMetricas de validacion:")

    for metrica, valor in metricas.items():
        print(f"{metrica}: {valor}")

    pd.DataFrame(busqueda.cv_results_).to_csv(
        carpeta / f"search_{nombre}.csv", index=False
    )

# Guardar los dos modelos optimizados
joblib.dump({
    "models": modelos,
    "feature_columns": X.columns.tolist()
}, carpeta / "optimized_diabetes_models.joblib")

with open(carpeta / "optimized_diabetes_metrics.json", "w", encoding="utf-8") as file:
    json.dump(resultados, file, indent=4)

print("\nCOMPARACION FINAL")

for nombre, metricas in resultados.items():
    print(f"\nModelo: {nombre}")
    print(f"ROC-AUC: {metricas['roc_auc']:.4f}")
    print(f"Average precision: {metricas['average_precision']:.4f}")
    print(f"Brier Score: {metricas['brier_score']:.4f}")
    print(f"Recall: {metricas['recall']:.4f}")

print("\nOptimizacion finalizada.")
print("El modelo de produccion no se ha modificado.")