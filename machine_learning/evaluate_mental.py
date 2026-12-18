from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, average_precision_score,
    brier_score_loss, confusion_matrix
)

base=Path(__file__).resolve().parent
ruta_datos=base.parent / "datasets" / "illness_dataset.csv"
carpeta=base / "experiments"

# Cargar modelo entrenado
bundle=joblib.load(carpeta / "optimized_mental_models.joblib")

variables=bundle["feature_columns"]
clases_positivas=bundle["positive_classes"]
nombre_modelo="Hist_gradient_boosting"
modelo=bundle["models"][nombre_modelo]

# Preparar datos
df=pd.read_csv(ruta_datos).drop_duplicates().reset_index(drop=True).copy()

X=df[variables].copy()
y=df["Disease"].isin(clases_positivas).astype(int)

# Recuperar las particiones utilizadas
train=bundle["train_indices"]
val=bundle["validation_indices"]
test=bundle["test_indices"]

X_test=X.iloc[test]
y_test=y.iloc[test]

# Comprobar que no hay perfiles repetidos entre particiones
grupos=pd.util.hash_pandas_object(X, index=False)

grupos_train=set(grupos.iloc[train])
grupos_val=set(grupos.iloc[val])
grupos_test=set(grupos.iloc[test])

assert not grupos_train.intersection(grupos_val)
assert not grupos_train.intersection(grupos_test)
assert not grupos_val.intersection(grupos_test)

probs=modelo.predict_proba(X_test)[:, 1]
pred=(probs>=0.5).astype(int)


# Calcular metricas
def evaluar(real, probabilidades):
    real=np.asarray(real)
    probabilidades=np.asarray(probabilidades)

    if len(real)==0:
        return None

    predicciones=(probabilidades>=0.5).astype(int)
    dos_clases=len(np.unique(real))==2

    return {
        "records": int(len(real)),
        "prevalence": float(real.mean()),
        "mean_probability": float(probabilidades.mean()),
        "accuracy": float(accuracy_score(real, predicciones)),
        "precision": float(precision_score(real, predicciones, zero_division=0)),
        "recall": float(recall_score(real, predicciones, zero_division=0)),
        "f1": float(f1_score(real, predicciones, zero_division=0)),
        "roc_auc": float(roc_auc_score(real, probabilidades)) if dos_clases else None,
        "average_precision": (
            float(average_precision_score(real, probabilidades))
            if dos_clases else None
        ),
        "brier_score": float(brier_score_loss(real, probabilidades)),
        "confusion_matrix": confusion_matrix(real, predicciones, labels=[0, 1]).tolist()
    }


# Separar los perfiles con sintomas y sin sintomas
num_sintomas=X_test.sum(axis=1).to_numpy()

sin_sintomas=num_sintomas==0
con_sintomas=num_sintomas>0
real=y_test.to_numpy()

resultados={
    "model": nombre_modelo,
    "complete_test": evaluar(real, probs),
    "no_symptoms": evaluar(real[sin_sintomas], probs[sin_sintomas]),
    "with_symptoms": evaluar(real[con_sintomas], probs[con_sintomas])
}

print("\nEVALUACION FINAL")
print(json.dumps(resultados, indent=4))

# Estudiar la calibracion segun el numero de sintomas
tabla_test=X_test.copy()

tabla_test["real"]=real
tabla_test["probability"]=probs
tabla_test["prediction"]=pred
tabla_test["n_symptoms"]=num_sintomas

tabla_sintomas=tabla_test.groupby("n_symptoms").agg(
    records=("real", "size"),
    prevalence=("real", "mean"),
    mean_probability=("probability", "mean")
).reset_index()

tabla_sintomas["difference"]=(
    tabla_sintomas["mean_probability"]-tabla_sintomas["prevalence"]
)

print("\nCALIBRACION POR SINTOMAS")
print(tabla_sintomas.round(4).to_string(index=False))

# Curva de calibracion
observada, estimada=calibration_curve(
    real, probs, n_bins=10, strategy="quantile"
)

tabla_cal=pd.DataFrame({
    "estimated_probability": estimada,
    "observed_probability": observada
})

tabla_cal["difference"]=(
    tabla_cal["estimated_probability"]-tabla_cal["observed_probability"]
)

print("\nCURVA DE CALIBRACION")
print(tabla_cal.round(4).to_string(index=False))

# Perfiles ficticios para probar el modelo
perfiles={
    "Sin_sintomas": [],
    "Miedo_a_estar_solo": ["fear_of_being_alone"],
    "Irritabilidad": ["irritability"],
    "Irritabilidad_y_fatiga": ["irritability", "fatigue"],
    "Ansiedad": [
        "irritability",
        "muscle_tension",
        "restlessness",
        "overthinking",
        "feeling_on_edge"
    ],
    "Depresion": [
        "low_self-esteem",
        "feeling_of_worthless",
        "loss_of_interest",
        "fatigue",
        "depressed_mood_most_of_the_way",
        "low_energy",
        "poor_appetite",
        "low_mood"
    ]
}

resultados_perfiles=[]

print("\nPERFILES EXPERIMENTALES")

for nombre, sintomas in perfiles.items():
    datos={variable: int(variable in sintomas) for variable in variables}

    perfil=pd.DataFrame([datos], columns=variables)
    score=float(modelo.predict_proba(perfil)[0, 1]*100)

    resultados_perfiles.append({
        "profile": nombre,
        "n_symptoms": len(sintomas),
        "score": score
    })

    print(f"{nombre}: {len(sintomas)} sintomas | Score={score:.2f}")

# Guardar los resultados
with open(carpeta / "final_mental_metrics.json", "w", encoding="utf-8") as file:
    json.dump(resultados, file, indent=4)

tabla_test.to_csv(carpeta / "final_mental_predictions.csv", index=False)
tabla_cal.to_csv(carpeta / "mental_calibration.csv", index=False)
tabla_sintomas.to_csv(carpeta / "mental_calibration_by_count.csv", index=False)

pd.DataFrame(resultados_perfiles).to_csv(
    carpeta / "mental_final_profiles.csv", index=False
)

# Grafica de calibracion
plt.figure(figsize=(8, 6))

plt.plot([0, 1], [0, 1], linestyle="--", label="Calibracion ideal")
plt.plot(estimada, observada, marker="o", label=nombre_modelo)

plt.xlabel("Probabilidad estimada")
plt.ylabel("Proporcion observada")
plt.xlim(0, 1)
plt.ylim(0, 1)
plt.title("Calibracion del modelo mental")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta / "mental_calibration.png", dpi=150)
plt.close()

# Grafica segun el numero de sintomas
plt.figure(figsize=(10, 6))

plt.plot(
    tabla_sintomas["n_symptoms"],
    tabla_sintomas["prevalence"],
    marker="o",
    label="Proporcion observada"
)

plt.plot(
    tabla_sintomas["n_symptoms"],
    tabla_sintomas["mean_probability"],
    marker="o",
    label="Probabilidad estimada"
)

plt.xlabel("Numero de sintomas")
plt.ylabel("Probabilidad")
plt.ylim(0, 1)
plt.title("Calibracion segun numero de sintomas")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(carpeta / "mental_calibration_by_count.png", dpi=150)
plt.close()

print("\nEvaluacion finalizada.")
print("Resultados guardados en:", carpeta)
print("El modelo de produccion no se ha modificado.")