from pathlib import Path
import sys
import json
import joblib
import numpy as np
import pandas as pd

BASE_DIR=Path(__file__).resolve().parent
MODEL_PATH=BASE_DIR / "models" / "modelo_mental.joblib"

bundle=joblib.load(MODEL_PATH)
model=bundle["model"]
features=bundle["feature_columns"]

# Peso del modelo y del numero de sintomas
ML_WEIGHT=0.30
SYMPTOM_WEIGHT=0.70


def predict(data):
    faltan=[variable for variable in features if variable not in data]

    if faltan:
        raise ValueError(f"Faltan variables: {faltan}")

    # Comprobar que los valores sean 0 o 1
    valores=[]

    for variable in features:
        valor=float(data[variable])

        if not np.isfinite(valor):
            raise ValueError(f"Valor no valido: {variable}")

        if valor not in [0, 1]:
            raise ValueError(f"{variable} debe ser 0 o 1")

        valores.append(int(valor))

    # Obtener la probabilidad del clasificador
    df=pd.DataFrame([valores], columns=features)
    prob=float(model.predict_proba(df)[0][1])

    # Contar los sintomas presentes
    num_sintomas=sum(valores)
    proporcion=num_sintomas/len(features)

    score=100*(ML_WEIGHT*prob+SYMPTOM_WEIGHT*proporcion)

    return {
        "score": round(score, 2),
        "ml_probability": round(prob*100, 2),
        "symptom_count": num_sintomas,
        "symptom_score": round(proporcion*100, 2),
        "model": bundle["best_model_name"],
        "model_version": bundle.get("model_version", "2.0"),
        "scoring_method": "Weighted_ML_symptoms",
        "n_features": len(features),
        "internal_weights": {
            "machine_learning": ML_WEIGHT,
            "symptoms": SYMPTOM_WEIGHT
        },
        "validated": False,
        "out_of_observed_range": num_sintomas>10
    }


if __name__=="__main__":
    try:
        if len(sys.argv)<2:
            raise ValueError("No se han recibido datos")

        datos=json.loads(sys.argv[1])
        resultado=predict(datos)
        print(json.dumps(resultado, ensure_ascii=False))

    except Exception as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)