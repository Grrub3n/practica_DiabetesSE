-- Esquema para instalar el prototipo en una base de datos vacía.
CREATE DATABASE IF NOT EXISTS diabetes_hybrid
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE diabetes_hybrid;

CREATE TABLE IF NOT EXISTS pacientes (
    id_paciente INT UNSIGNED NOT NULL AUTO_INCREMENT,
    codigo_paciente VARCHAR(50) NOT NULL,
    PRIMARY KEY (id_paciente),
    UNIQUE KEY uq_codigo_paciente (codigo_paciente)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS evaluaciones (
    id_evaluacion INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_paciente INT UNSIGNED NOT NULL,
    fecha_evaluacion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    datos_entrada JSON NOT NULL,
    PRIMARY KEY (id_evaluacion),
    FOREIGN KEY (id_paciente) REFERENCES pacientes(id_paciente)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS predicciones (
    id_prediccion INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_evaluacion INT UNSIGNED NOT NULL,
    score_global DECIMAL(5,2) NOT NULL,
    categoria VARCHAR(30) NOT NULL,
    modelo VARCHAR(80) NOT NULL,
    modalidad ENUM('Basica','Completa') NOT NULL,
    version_modelo VARCHAR(20) NOT NULL,
    validado BOOLEAN NOT NULL DEFAULT FALSE,
    disclaimer TEXT NOT NULL,
    fecha_prediccion TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id_prediccion),
    UNIQUE KEY uq_prediccion_evaluacion (id_evaluacion),
    FOREIGN KEY (id_evaluacion) REFERENCES evaluaciones(id_evaluacion)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS resultados_modelos (
    id_resultado INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_prediccion INT UNSIGNED NOT NULL,
    subsistema VARCHAR(30) NOT NULL,
    modelo VARCHAR(80) NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    peso DECIMAL(6,4) NOT NULL,
    contribucion DECIMAL(5,2) NOT NULL,
    categoria VARCHAR(30) NULL,
    detalles JSON NOT NULL,
    PRIMARY KEY (id_resultado),
    UNIQUE KEY uq_resultado_subsistema (id_prediccion, subsistema),
    FOREIGN KEY (id_prediccion) REFERENCES predicciones(id_prediccion)
) ENGINE=InnoDB;
