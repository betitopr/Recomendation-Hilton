# 🚀 Guía para Procesar 20 Millones de Reseñas (Big Data)

## Configuración para Big Data

### 1. Preparar el Archivo CSV

El archivo CSV debe tener al menos una columna con el texto de las reseñas. Nombres de columnas soportados:
- `text`
- `review_text`
- `comment`
- `review`

Y una columna `source` (opcional) para la fuente de la reseña.

### 2. Activar Modo Big Data

En `hilton_sentinel.py`, cambiar:

```python
MODO_PRODUCCION_BIG_DATA = True
ARCHIVO_RESEÑAS = "hilton_reviews_20m.csv"
CHUNK_SIZE = 100000  # Ajustar según RAM disponible
```

### 3. Optimizaciones Implementadas

#### Procesamiento por Chunks
- **Chunk Size**: 100,000 registros por chunk (ajustable)
- **Memoria**: Solo carga un chunk a la vez en RAM
- **Velocidad**: Procesa ~100K registros por minuto (depende del hardware)

#### Procesamiento Paralelo
- **Multiprocessing**: Usa todos los cores disponibles menos uno
- **Aceleración**: Hasta 4-8x más rápido en CPUs multi-core
- **Escalabilidad**: Se adapta automáticamente al hardware

#### Validación Eficiente
- **Filtrado temprano**: Elimina bots antes de análisis de sentimiento
- **Batch processing**: Procesa múltiples reseñas simultáneamente
- **Memoria optimizada**: Libera memoria después de cada chunk

### 4. Requisitos del Sistema

#### Mínimos:
- **RAM**: 8 GB
- **Disco**: 25 GB libres (para archivo + procesamiento)
- **CPU**: 4 cores

#### Recomendados:
- **RAM**: 16 GB o más
- **Disco**: 50 GB libres (SSD preferible)
- **CPU**: 8+ cores
- **Tiempo estimado**: 3-5 horas para 20M reseñas

### 5. Ejemplo de Uso

```python
# En hilton_sentinel.py
MODO_PRODUCCION_BIG_DATA = True
ARCHIVO_RESEÑAS = "hilton_reviews_20m.csv"
CHUNK_SIZE = 100000  # Para 16GB RAM

# Ejecutar
python hilton_sentinel.py
```

### 6. Monitoreo del Progreso

El sistema muestra:
- Chunk actual siendo procesado
- Total de registros procesados
- Velocidad de procesamiento (reg/seg)
- Tasa de validación
- Tiempo estimado restante

### 7. Optimizaciones Adicionales

#### Para Archivos Muy Grandes (>50GB):

1. **Reducir Chunk Size**:
```python
CHUNK_SIZE = 50000  # Menos memoria, más tiempo
```

2. **Procesar por Lotes**:
   - Dividir el CSV en múltiples archivos
   - Procesar cada archivo por separado
   - Combinar resultados al final

3. **Usar Base de Datos**:
   - Importar CSV a PostgreSQL/MySQL
   - Procesar con queries optimizadas
   - Exportar resultados

4. **Usar Dask o Spark**:
   - Para procesamiento distribuido
   - Escalable a clusters

### 8. Estructura del CSV Esperada

```csv
text,source,date,rating
"Great hotel experience",TripAdvisor_Real,2024-01-15,5
"Room was dirty",GoogleReviews_Real,2024-01-16,2
...
```

### 9. Salida del Procesamiento

El sistema genera:
- Reseñas validadas en memoria (DataFrame)
- Estadísticas de procesamiento
- Métricas de validación
- Análisis de sentimiento agregado

### 10. Troubleshooting

#### Error: "Memory Error"
- Reducir `CHUNK_SIZE` a 50000 o menos
- Cerrar otras aplicaciones
- Usar máquina con más RAM

#### Error: "File not found"
- Verificar ruta del archivo
- Usar ruta absoluta si es necesario

#### Procesamiento muy lento
- Verificar que multiprocessing esté activo
- Reducir `CHUNK_SIZE` para mejor uso de memoria
- Usar SSD en lugar de HDD

#### Resultados vacíos
- Verificar formato del CSV
- Verificar nombres de columnas
- Revisar encoding (debe ser UTF-8)

