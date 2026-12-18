const express=require('express');
const router=express.Router();
const {createPrediction, getHistory, getPrediction}=require('../controllers/prediction.controller');

// Crear evaluación
router.post('/predict', createPrediction);

// Consultar historial
router.get('/history/:codigo', getHistory);

// Consultar predicción
router.get('/prediction/:id', getPrediction);

module.exports=router;