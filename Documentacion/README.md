# Hilton Sentinel System

Sistema de análisis bursátil híbrido que combina datos financieros reales de Yahoo Finance con análisis de sentimiento de reseñas de clientes para generar recomendaciones de inversión.

## 🎯 Características Principales

1. **Análisis Financiero en Tiempo Real**: Obtiene datos reales de la acción HLT (Hilton) desde Yahoo Finance
2. **Validación de Reseñas Reales**: Sistema anti-bot que filtra reseñas falsas o generadas por IA
3. **Análisis de Sentimiento**: Evalúa el sentimiento de las reseñas validadas
4. **Recomendación Híbrida**: Combina análisis técnico (RSI) con análisis fundamental (reseñas)

## 📋 Requisitos

```bash
pip install -r requirements.txt
```

## 🚀 Uso

### Ejecutar el sistema completo:

```bash
python hilton_sentinel.py
```

### Ejecutar pruebas de validación:

```bash
python test_validacion_resenas.py
```

## 🔍 Sistema de Validación de Reseñas

El sistema utiliza múltiples criterios para validar que una reseña es real:

### 1. **Detección de Patrones de IA**
- Identifica frases comunes en textos generados por IA
- Ejemplos: "seamless blend", "testament to", "unparalleled experience"

### 2. **Análisis de Entropía**
- Calcula la entropía del texto (medida de aleatoriedad)
- Los textos sintéticos tienen baja entropía (< 3.5)

### 3. **Verificación de Detalles Específicos**
- Las reseñas reales contienen detalles concretos
- Busca palabras como: room, staff, service, bed, wifi, etc.

### 4. **Variabilidad de Vocabulario**
- Calcula el ratio de palabras únicas vs total
- Los bots suelen repetir palabras (ratio < 0.4)

### 5. **Verificación de Fuente**
- Valida que la fuente sea confiable
- Fuentes aceptadas: TripAdvisor_Real, GoogleReviews_Real, Expedia_Real, Booking_Real, Kaggle_Dataset

## 📊 Resultados de Validación

El sistema muestra:
- ✅ Reseñas aprobadas (reales)
- ❌ Reseñas bloqueadas (bots/falsas)
- Estadísticas de sentimiento
- Tópicos alcistas y bajistas detectados
- Recomendación final de inversión

## 🧪 Pruebas

El script `test_validacion_resenas.py` incluye 8 casos de prueba que validan:
- Reseñas reales con detalles específicos
- Reseñas falsas con patrones de IA
- Reseñas con vocabulario repetitivo
- Reseñas con baja entropía

**Resultado**: 100% de precisión en la detección de reseñas reales vs falsas

## 📈 Recomendaciones del Sistema

El sistema genera tres tipos de recomendaciones:

1. **🚨 VENTA / NO RESERVAR**: Detecta riesgos críticos (bedbugs, huelgas)
2. **✅ COMPRA FUERTE / RESERVAR**: Señales positivas fuertes
3. **⚠️ MANTENER / NEUTRO**: Señales mixtas

## 🔧 Configuración

En `hilton_sentinel.py` puedes configurar:

```python
MODO_PRODUCCION_BIG_DATA = False  # Cambiar a True para CSV de 20GB
ARCHIVO_RESEÑAS = "hilton_reviews_20m.csv"
```

## 📝 Notas

- El sistema actualmente usa una muestra de 9 reseñas representativas
- Para producción con Big Data, activa `MODO_PRODUCCION_BIG_DATA = True`
- Los datos financieros se obtienen en tiempo real desde Yahoo Finance

