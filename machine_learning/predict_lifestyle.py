from pathlib import Path
import sys
import json
import joblib
import numpy as np
import pandas as pd
import math

BASE_DIR=Path(__file__).resolve().parent
MODEL_PATH=BASE_DIR / "models" / "modelo_lifestyle.joblib"

bundle=joblib.load(MODEL_PATH)
model=bundle["model"]
scaler=bundle["scaler"]
features=bundle["feature_columns"]


# Penalizar las horas fuera del intervalo de 7 a 9
def transform_features(data):
    datos=data.copy()
    sueno=datos["Sleep Duration"]

    datos["Sleep Duration"]=np.maximum(7-sueno, 0)+np.maximum(sueno-9, 0)

    return datos


def calculate_lifestyle_score(data):
    sueno=float(data["Sleep Duration"])
    calidad=float(data["Quality of Sleep"])
    actividad=float(data["Physical Activity Level"])
    estres=float(data["Stress Level"])
    pasos=float(data["Daily Steps"])

    # Normalizar los factores entre 0 y 1
    riesgo_sueno=np.clip((max(7-sueno, 0)+max(sueno-9, 0))/3, 0, 1)
    riesgo_calidad=np.clip((10-calidad)/9, 0, 1)
    riesgo_actividad=np.clip(1-actividad/90, 0, 1)
    riesgo_estres=np.clip((estres-1)/9, 0, 1)
    riesgo_pasos=np.clip(1-pasos/10000, 0, 1)

    score=100*(
        0.15*riesgo_sueno
        +0.15*riesgo_calidad
        +0.25*riesgo_actividad
        +0.20*riesgo_estres
        +0.25*riesgo_pasos
    )

    return float(score)


def predict(data):
    faltan=[variable for variable in features if variable not in data]

    if faltan:
        raise ValueError(f"Faltan variables: {faltan}")

    valores=[]

    for variable in features:
        valor=float(data[variable])

        if not math.isfinite(valor):
            raise ValueError(f"Valor no valido: {variable}")

        valores.append(valor)

    # Preparar los datos para KMeans
    df=pd.DataFrame([valores], columns=features)
    datos_transformados=transform_features(df)
    datos_escalados=scaler.transform(datos_transformados)

    cluster=int(model.predict(datos_escalados)[0])

    # Calcular la puntuacion mediante los pesos
    score=calculate_lifestyle_score(data)
    score=float(np.clip(score, 0, 100))

    if score<=20:
        categoria="Muy bajo"
    elif score<=40:
        categoria="Bajo"
    elif score<=60:
        categoria="Medio"
    elif score<=80:
        categoria="Alto"
    else:
        categoria="Muy alto"

    return {
        "score": round(score, 2),
        "category": categoria,
        "cluster": cluster,
        "model": "Weighted_rules_KMeans",
        "model_version": "2.0"
    }


if __name__=="__main__":
    try:
        datos=json.loads(sys.argv[1])
        resultado=predict(datos)
        print(json.dumps(resultado, ensure_ascii=False))

    except Exception as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)