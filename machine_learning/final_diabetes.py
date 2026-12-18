from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    brier_score_loss, confusion_matrix, roc_curve,
    precision_recall_curve
)

base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "diabetes1.csv"
carpeta=base / "machine_learning" / "experiments"

umbral_elegido=0.26
umbral_sensible=0.15

# Cargar el modelo optimizado
bundle=joblib.load(carpeta / "optimized_diabetes_models.joblib")
modelo=bundle["models"]["Hist_gradient_boosting"]
variables=bundle["feature_columns"]

df=pd.read_csv(ruta_datos)
df["target"]=(df["Diabetes_012"]>0).astype(int)

X=df[variables]
y=df["target"]
grupos=pd.util.hash_pandas_object(X, index=False)

# Recuperar las particiones usadas durante el entrenamiento
splitter=StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
folds=[indices for _, indices in splitter.split(X, y, grupos)]

test=folds[0]
val=folds[1]
train=np.concatenate(folds[2:])

X_test=X.iloc[test]
y_test=y.iloc[test]
X_val=X.iloc[val]

# Comprobar que test no comparte perfiles con las otras particiones
assert set(grupos.iloc[test]).isdisjoint(set(grupos.iloc[train]))
assert set(grupos.iloc[test]).isdisjoint(set(grupos.iloc[val]))

print("\nTEST DEFINITIVO")
print("Registros:", len(X_test))
print("Prevalencia:", round(y_test.mean(), 4))

probs=modelo.predict_proba(X_test)[:, 1]

# Metricas independientes del umbral
metricas_prob={
    "roc_auc": float(roc_auc_score(y_test, probs)),
    "average_precision": float(average_precision_score(y_test, probs)),
    "brier_score": float(brier_score_loss(y_test, probs)),
    "real_prevalence": float(y_test.mean()),
    "mean_probability": float(probs.mean())
}

print("\nMETRICAS PROBABILISTICAS")

for nombre, valor in metricas_prob.items():
    print(f"{nombre}: {valor:.4f}")


# Evaluar un umbral de clasificacion
def evaluar(umbral):
    pred=(probs>=umbral).astype(int)

    tn, fp, fn, tp=confusion_matrix(y_test, pred, labels=[0, 1]).ravel()

    return {
        "threshold": float(umbral),
        "accuracy": float(accuracy_score(y_test, pred)),
        "precision": float(precision_score(y_test, pred, zero_division=0)),
        "recall": float(recall_score(y_test, pred)),
        "specificity": float(tn/(tn+fp)),
        "f1": float(f1_score(y_test, pred)),
        "confusion_matrix": [
            [int(tn), int(fp)],
            [int(fn), int(tp)]
        ]
    }


resultados={}

for umbral in [0.50, umbral_elegido, umbral_sensible]:
    metricas=evaluar(umbral)
    resultados[str(umbral)]=metricas

    print(f"\nUMBRAL {umbral}")

    for nombre, valor in metricas.items():
        if isinstance(valor, float):
            print(f"{nombre}: {valor:.4f}")
        else:
            print(f"{nombre}: {valor}")

# Calibracion en el conjunto de test
prob_real, prob_estimada=calibration_curve(
    y_test, probs, n_bins=10, strategy="quantile"
)

tabla_cal=pd.DataFrame({
    "estimated_probability": prob_estimada,
    "observed_frequency": prob_real
})

tabla_cal["absolute_difference"]=abs(prob_estimada-prob_real)

print("\nCALIBRACION TEST")
print(tabla_cal.round(4).to_string(index=False))

tabla_cal.to_csv(carpeta / "final_calibration.csv", index=False)


# Funcion para no repetir el codigo de las graficas
def guardar_grafica(eje_x, eje_y, titulo, archivo):
    plt.xlabel(eje_x)
    plt.ylabel(eje_y)
    plt.title(titulo)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(carpeta / archivo, dpi=150)
    plt.close()


# Calibracion
plt.figure(figsize=(7, 6))
plt.plot([0, 1], [0, 1], linestyle="--", label="Calibracion perfecta")
plt.plot(prob_estimada, prob_real, marker="o", label="HistGradientBoosting")

guardar_grafica(
    "Probabilidad estimada", "Frecuencia observada",
    "Calibracion sobre test", "final_calibration.png"
)

# Curva ROC
fpr, tpr, _=roc_curve(y_test, probs)

plt.figure(figsize=(7, 6))
plt.plot(fpr, tpr, label=f"AUC = {metricas_prob['roc_auc']:.4f}")
plt.plot([0, 1], [0, 1], linestyle="--", label="Clasificador aleatorio")

guardar_grafica(
    "Tasa de falsos positivos", "Sensibilidad",
    "Curva ROC - Test", "final_roc.png"
)

# Curva Precision-Recall
prec, sens, _=precision_recall_curve(y_test, probs)

plt.figure(figsize=(7, 6))
plt.plot(sens, prec, label=f"AP = {metricas_prob['average_precision']:.4f}")
plt.axhline(y_test.mean(), linestyle="--", label="Referencia aleatoria")

guardar_grafica(
    "Recall", "Precision",
    "Curva Precision-Recall - Test", "final_precision_recall.png"
)

# Limites de las categorias a partir de validacion
probs_val=modelo.predict_proba(X_val)[:, 1]
limites=np.quantile(probs_val, [0.2, 0.4, 0.6, 0.8]).tolist()

categorias=["Muy bajo", "Bajo", "Medio", "Alto", "Muy alto"]

print("\nCATEGORIAS RELATIVAS")
print("Umbrales:", [round(t*100, 2) for t in limites])

# Guardar el modelo candidato
modelo_final={
    "model": modelo,
    "best_model_name": "Hist_gradient_boosting",
    "feature_columns": variables,
    "category_thresholds": limites,
    "category_labels": categorias,
    "classification_threshold": umbral_elegido,
    "sensitive_threshold": umbral_sensible,
    "model_version": "2.0"
}

joblib.dump(modelo_final, carpeta / "modelo_diabetes_v2.joblib")

# Guardar las metricas
resumen={
    "model": "Hist_gradient_boosting",
    "test_records": len(X_test),
    "probability_metrics": metricas_prob,
    "threshold_metrics": resultados,
    "category_thresholds": limites,
    "category_labels": categorias,
    "selected_threshold": umbral_elegido
}

with open(carpeta / "final_diabetes_metrics.json", "w", encoding="utf-8") as file:
    json.dump(resumen, file, indent=4)

pd.DataFrame({
    "real": y_test.to_numpy(),
    "score": probs*100,
    "prediction": (probs>=umbral_elegido).astype(int)
}).to_csv(carpeta / "final_diabetes_predictions.csv", index=False)

print("\nEvaluacion definitiva finalizada.")
print("Modelo candidato guardado correctamente.")
print("El modelo de produccion no se ha modificado.")