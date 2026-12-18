import json

from predict_hybrid import predict
from predict_mental import features as variables_mentales


def crear_perfil_mental(sintomas):
    return {
        variable: int(variable in sintomas)
        for variable in variables_mentales
    }
# Paciente con perfil favorable
favorable={
    "diabetes": {
        "HighBP": 0,
        "HighChol": 0,
        "CholCheck": 1,
        "BMI": 23,
        "Smoker": 0,
        "Stroke": 0,
        "HeartDiseaseorAttack": 0,
        "PhysActivity": 1,
        "Fruits": 1,
        "Veggies": 1,
        "HvyAlcoholConsump": 0,
        "AnyHealthcare": 1,
        "NoDocbcCost": 0,
        "GenHlth": 1,
        "MentHlth": 0,
        "PhysHlth": 0,
        "DiffWalk": 0,
        "Sex": 1,
        "Age": 2,
        "Education": 6,
        "Income": 7
    },
    "lifestyle": {
        "Sleep Duration": 8,
        "Quality of Sleep": 9,
        "Physical Activity Level": 75,
        "Stress Level": 3,
        "Daily Steps": 9000
    },
    "mental": crear_perfil_mental([])
}

# Paciente intermedio
intermedio={
    "diabetes": {
        **favorable["diabetes"],
        "BMI": 29,
        "Age": 7,
        "PhysActivity": 0,
        "GenHlth": 3,   
        "HighChol": 1
    },
    "lifestyle": {
        "Sleep Duration": 7,
        "Quality of Sleep": 7,
        "Physical Activity Level": 60,
        "Stress Level": 5,
        "Daily Steps": 6500
    },
    "mental": crear_perfil_mental(["irritability", "fatigue"])
}

# Paciente con perfil desfavorable
desfavorable={
    "diabetes": {
        **favorable["diabetes"],
        "HighBP": 1,
        "HighChol": 1,
        "BMI": 36,
        "Smoker": 1,
        "PhysActivity": 0,
        "Fruits": 0,
        "Veggies": 0,
        "GenHlth": 4,
        "MentHlth": 15,
        "PhysHlth": 20,
        "DiffWalk": 1,
        "Age": 10
    },
    "lifestyle": {
        "Sleep Duration": 6,
        "Quality of Sleep": 4,
        "Physical Activity Level": 30,
        "Stress Level": 8,
        "Daily Steps": 3000
    },
    "mental": crear_perfil_mental([
        "irritability",
        "low_self-esteem",
        "feeling_of_worthless",
        "fatigue",
        "loss_of_interest",
        "muscle_tension",
        "difficulty_making_decisions",
        "significant_distress_in_daily_life",
        "restlessness",
        "overthinking",
        "poor_appetite",
        "chronic_low_mood",
        "low_energy"
    ])
}

# Perfil sin evaluacion de salud mental
basico={
    "diabetes": favorable["diabetes"],
    "lifestyle": favorable["lifestyle"]
}

pacientes={
    "Perfil favorable": favorable,
    "Perfil intermedio": intermedio,
    "Perfil desfavorable": desfavorable,
    "Perfil favorable - Modalidad basica": basico
}

# Probar los cuatro casos
for nombre, paciente in pacientes.items():
    print(f"\n{nombre}")

    resultado=predict(paciente)
    print(json.dumps(resultado, indent=4, ensure_ascii=False))