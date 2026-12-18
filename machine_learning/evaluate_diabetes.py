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
    f1_score, roc_auc_score, brier_score_loss,
    confusion_matrix
)

# Rutas
base=Path(__file__).resolve().parent.parent
ruta_datos=base / "datasets" / "diabetes1.csv"
carpeta=base / "machine_learning" / "experiments"

# Cargar modelo y datos
bundle=joblib.load(carpeta / "optimized_diabetes_models.joblib")
modelo=bundle["models"]["Hist_gradient_boosting"]
variables=bundle["feature_columns"]

df=pd.read_csv(ruta_datos)
df["target"]=(df["Diabetes_012"]>0).astype(int)

X=df[variables]
y=df["target"]
grupos=pd.util.hash_pandas_object(X, index=False)

# Recuperar las particiones del entrenamiento
splitter=StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

folds=[indices for _, indices in splitter.split(X, y, grupos)]

X_val=X.iloc[folds[1]]
y_val=y.iloc[folds[1]]
probs=modelo.predict_proba(X_val)[:, 1]

# Comprobar calibracion
print("\nCALIBRACION")
print("Prevalencia real:", round(y_val.mean(), 4))
print("Probabilidad media estimada:", round(probs.mean(), 4))
print("Brier Score:", round(brier_score_loss(y_val, probs), 4))

prob_real, prob_estimada=calibration_curve(
    y_val, probs, n_bins=10, strategy="quantile"
)

tabla_cal=pd.DataFrame({
    "probabilidad_estimada": prob_estimada,
    "frecuencia_observada": prob_real
})

tabla_cal["diferencia_absoluta"]=abs(
    tabla_cal["probabilidad_estimada"]-tabla_cal["frecuencia_observada"]
)

print("\nTabla de calibracion:")
print(tabla_cal.round(4).to_string(index=False))

tabla_cal.to_csv(carpeta / "calibration_diabetes.csv", index=False)

# Curva de calibracion
plt.figure(figsize=(7, 6))
plt.plot([0, 1], [0, 1], linestyle="--", label="Calibracion perfecta")
plt.plot(prob_estimada, prob_real, marker="o", label="HistGradientBoosting")

plt.xlabel("Probabilidad estimada")
plt.ylabel("Frecuencia observada")
plt.title("Curva de calibracion")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta / "calibration_diabetes.png", dpi=150)
plt.close()


# Calcular las metricas para cada umbral
def evaluar_umbral(umbral):
    pred=(probs>=umbral).astype(int)

    tn, fp, fn, tp=confusion_matrix(y_val, pred, labels=[0, 1]).ravel()

    return {
        "threshold": float(umbral),
        "accuracy": float(accuracy_score(y_val, pred)),
        "precision": float(precision_score(y_val, pred, zero_division=0)),
        "recall": float(recall_score(y_val, pred)),
        "specificity": float(tn/(tn+fp)),
        "f1": float(f1_score(y_val, pred, zero_division=0)),
        "true_negatives": int(tn),
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "true_positives": int(tp)
    }


umbrales=np.linspace(0.01, 0.99, 99)
resultados=[evaluar_umbral(u) for u in umbrales]

tabla=pd.DataFrame(resultados)
tabla.to_csv(carpeta / "threshold_comparison.csv", index=False)

# Buscar el mejor F1
mejor_f1=tabla.loc[tabla["f1"].idxmax()]

# Buscar un umbral con sensibilidad de al menos el 80%
recall80=tabla[tabla["recall"]>=0.80]
mejor_sens=recall80.sort_values("specificity", ascending=False).head(1)

print("\nUMBRAL ORIGINAL")
print(pd.Series(evaluar_umbral(0.5)).round(4))

print("\nMEJOR F1")
print(mejor_f1.round(4))

print("\nRECALL MINIMO DEL 80%")

if not mejor_sens.empty:
    print(mejor_sens.iloc[0].round(4))
else:
    print("No se ha alcanzado el objetivo.")

# Comparacion grafica de los umbrales
plt.figure(figsize=(9, 6))

for metrica in ["precision", "recall", "specificity", "f1"]:
    plt.plot(tabla["threshold"], tabla[metrica], label=metrica)

plt.axvline(0.5, linestyle="--", label="Umbral original")
plt.xlabel("Umbral de clasificacion")
plt.ylabel("Valor de la metrica")
plt.title("Comparacion de umbrales")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta / "threshold_comparison.png", dpi=150)
plt.close()

# Guardar los resultados
resumen={
    "model": "Hist_gradient_boosting",
    "roc_auc": float(roc_auc_score(y_val, probs)),
    "brier_score": float(brier_score_loss(y_val, probs)),
    "original_threshold": evaluar_umbral(0.5),
    "best_f1_threshold": evaluar_umbral(mejor_f1["threshold"]),
    "sensitive_threshold": (
        evaluar_umbral(mejor_sens.iloc[0]["threshold"])
        if not mejor_sens.empty else None
    )
}

with open(carpeta / "evaluation_diabetes.json", "w", encoding="utf-8") as file:
    json.dump(resumen, file, indent=4)

print("\nEvaluacion finalizada.")
print("Resultados guardados en:", carpeta)
print("El modelo de produccion no se ha modificado.")