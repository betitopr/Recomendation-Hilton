# -*- coding: utf-8 -*-
"""
Script de prueba para validar que el sistema detecta correctamente reseñas reales vs falsas
"""
import sys
import os

# Configurar codificación UTF-8 para Windows
if sys.platform == 'win32':
    os.system('chcp 65001 >nul 2>&1')

from hilton_sentinel import HiltonSentinelSystem
import pandas as pd

def test_validacion_resenas():
    """Prueba exhaustiva del sistema de validación de reseñas"""
    
    print("=" * 80)
    print("PRUEBA DE VALIDACIÓN DE RESEÑAS REALES")
    print("=" * 80)
    
    sistema = HiltonSentinelSystem()
    
    # Casos de prueba
    casos_prueba = [
        # RESEÑAS REALES (deben pasar)
        {
            "text": "Room 305 had a broken AC unit. Called front desk 3 times, no response. Very disappointed.",
            "source": "TripAdvisor_Real",
            "esperado": "REAL"
        },
        {
            "text": "Amazing stay! Used my Hilton Honors points for a suite upgrade. The concierge was exceptional.",
            "source": "GoogleReviews_Real",
            "esperado": "REAL"
        },
        {
            "text": "Found bedbugs in room 412. Management moved us but refused compensation. Unacceptable.",
            "source": "Expedia_Real",
            "esperado": "REAL"
        },
        {
            "text": "Perfect for business travel. Conference room was well-equipped and WiFi was fast.",
            "source": "Booking_Real",
            "esperado": "REAL"
        },
        
        # RESEÑAS FALSAS/BOTS (deben ser bloqueadas)
        {
            "text": "This establishment provides an unparalleled experience that transcends expectations.",
            "source": "Bot_Pattern_1",
            "esperado": "BOT"
        },
        {
            "text": "I highly recommend this hotel. It is excellent. 5 stars. Best ever.",
            "source": "Bot_Pattern_2",
            "esperado": "BOT"
        },
        {
            "text": "The accommodation seamlessly blends luxury with comfort in a truly remarkable way.",
            "source": "Unknown",
            "esperado": "BOT"
        },
        {
            "text": "Great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great Great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great great reseña muy repetitiva",
            "source": "Unknown",
            "esperado": "BOT"
        }
    ]
    
    print(f"\nProbando {len(casos_prueba)} casos de prueba...\n")
    
    resultados = []
    correctos = 0
    
    for i, caso in enumerate(casos_prueba, 1):
        texto = caso["text"]
        source = caso["source"]
        esperado = caso["esperado"]
        
        es_real, razones = sistema.validar_reseña_real(texto, source)
        resultado = "REAL" if es_real else "BOT"
        correcto = (resultado == esperado)
        
        if correcto:
            correctos += 1
        
        resultados.append({
            "caso": i,
            "texto": texto[:60] + "..." if len(texto) > 60 else texto,
            "resultado": resultado,
            "esperado": esperado,
            "correcto": "✓" if correcto else "✗",
            "razones": razones
        })
        
        print(f"Caso {i}: {resultado} (esperado: {esperado}) {'✓' if correcto else '✗'}")
        if razones:
            for razon in razones:
                print(f"  → {razon}")
        print()
    
    print("=" * 80)
    print(f"RESULTADOS FINALES: {correctos}/{len(casos_prueba)} pruebas correctas ({correctos*100/len(casos_prueba):.1f}%)")
    print("=" * 80)
    
    if correctos == len(casos_prueba):
        print("✅ TODAS LAS PRUEBAS PASARON - El sistema valida correctamente las reseñas reales")
    else:
        print("⚠️ ALGUNAS PRUEBAS FALLARON - Revisar la lógica de validación")
    
    return resultados

if __name__ == "__main__":
    test_validacion_resenas()

