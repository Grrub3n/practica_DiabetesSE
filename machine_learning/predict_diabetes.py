from pathlib import Path
import sys
import json
import joblib
import pandas as pd
import math

# Cargar modelo
BASE_DIR=Path(__file__).resolve().parent
MODEL_PATH=BASE_DIR / "models" / "modelo_diabetes.joblib"

bundle=joblib.load(MODEL_PATH)
model=bundle["model"]
features=bundle["feature_columns"]
thresholds=bundle["category_thresholds"]
labels=bundle["category_labels"]


def predict(data):
    faltan=[variable for variable in features if variable not in data]

    if faltan:
        raise ValueError(f"Faltan variables: {faltan}")

    # Comprobar los valores recibidos
    valores=[]

    for variable in features:
        valor=float(data[variable])

        if not math.isfinite(valor):
            raise ValueError(f"Valor no valido: {variable}")

        valores.append(valor)

    # Obtener la probabilidad
    df=pd.DataFrame([valores], columns=features)
    prob=float(model.predict_proba(df)[0][1])

    # Buscar la categoria correspondiente
    posicion=0

    for limite in thresholds:
        if prob>limite:
            posicion+=1

    return {
        "score": round(prob*100, 2),
        "category": labels[posicion],
        "model": bundle["best_model_name"],
        "model_version": bundle.get("model_version", "1.0")
    }


if __name__=="__main__":
    try:
        datos=json.loads(sys.argv[1])
        resultado=predict(datos)
        print(json.dumps(resultado, ensure_ascii=False))

    except Exception as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)