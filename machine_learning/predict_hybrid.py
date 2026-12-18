import sys
import json
import math

from predict_diabetes import predict as predict_diabetes
from predict_lifestyle import predict as predict_lifestyle
from predict_mental import predict as predict_mental

MODEL_VERSION="2.0"

BASE_WEIGHTS={
    "diabetes": 0.80,
    "lifestyle": 0.15,
    "mental": 0.05
}


def classify_score(score):
    if score<=20:
        return "Muy bajo"
    elif score<=40:
        return "Bajo"
    elif score<=60:
        return "Medio"
    elif score<=80:
        return "Alto"
    else:
        return "Muy alto"


def predict(data):
    # Comprobar los datos obligatorios
    bloques=["diabetes", "lifestyle"]

    for bloque in bloques:
        if bloque not in data:
            raise ValueError(f"Falta el bloque: {bloque}")

        if not isinstance(data[bloque], dict):
            raise ValueError(f"El bloque {bloque} debe ser un objeto")

    mental="mental" in data

    if mental and not isinstance(data["mental"], dict):
        raise ValueError("El bloque mental debe ser un objeto")

    # Obtener los resultados de cada modelo
    resultados={
        "diabetes": predict_diabetes(data["diabetes"]),
        "lifestyle": predict_lifestyle(data["lifestyle"])
    }

    if mental:
        resultados["mental"]=predict_mental(data["mental"])

    modo="Completa" if mental else "Basica"

    # Ajustar los pesos segun los modelos utilizados
    pesos_activos={nombre: BASE_WEIGHTS[nombre] for nombre in resultados}
    total=sum(pesos_activos.values())
    pesos={nombre: peso/total for nombre, peso in pesos_activos.items()}

    puntuaciones={
        nombre: float(resultado["score"])
        for nombre, resultado in resultados.items()
    }

    for nombre, score in puntuaciones.items():
        if not math.isfinite(score):
            raise ValueError(f"Puntuacion no valida: {nombre}")

        if not 0<=score<=100:
            raise ValueError(f"Puntuacion fuera de rango: {nombre}")

    # Calcular el indice global
    aportes={nombre: puntuaciones[nombre]*pesos[nombre] for nombre in puntuaciones}

    score_global=round(sum(aportes.values()), 2)
    categoria=classify_score(score_global)

    return {
        "score": score_global,
        "category": categoria,
        "model": "Hybrid_model",
        "model_version": MODEL_VERSION,
        "mode": modo,
        "mental_included": mental,
        "weights": pesos,
        "contributions": {nombre: round(valor, 2) for nombre, valor in aportes.items()},
        "individual_results": resultados,
        "validated": False,
        "disclaimer": (
            "Indice hibrido experimental no validado clinicamente. "
        )
    }


if __name__=="__main__":
    try:
        datos=json.loads(sys.argv[1])
        resultado=predict(datos)
        print(json.dumps(resultado, ensure_ascii=False))

    except Exception as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)