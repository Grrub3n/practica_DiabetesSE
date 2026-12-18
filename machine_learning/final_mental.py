from pathlib import Path
import joblib

base=Path(__file__).resolve().parent
carpeta=base / "experiments"

# Cargar el modelo optimizado
bundle=joblib.load(carpeta / "optimized_mental_models.joblib")
nombre_modelo="Hist_gradient_boosting"

modelo_final={
    "model": bundle["models"][nombre_modelo],
    "best_model_name": nombre_modelo,
    "feature_columns": bundle["feature_columns"],
    "positive_classes": bundle["positive_classes"],
    "target": "Anxiety_or_depression",
    "model_version": "2.0",
    "validated": False
}

# Guardar el modelo seleccionado
ruta=carpeta / "modelo_mental_v2.joblib"
joblib.dump(modelo_final, ruta)

print("Modelo candidato guardado en:", ruta)
print("Modelo:", nombre_modelo)
print("Variables:", len(modelo_final["feature_columns"]))
print("El modelo de produccion no se ha modificado.")