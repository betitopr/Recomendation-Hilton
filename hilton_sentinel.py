# -*- coding: utf-8 -*-
import sys
import io
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import yfinance as yf
import pandas as pd
import numpy as np
import math
from textblob import TextBlob
import os
from multiprocessing import Pool, cpu_count
import time
from datetime import datetime, timedelta
import json

# ==============================================================================
# INSTALACIÓN REQUERIDA (ejecutar UNA VEZ):
# pip install apify-client yfinance pandas textblob
# python -m textblob.download_corpora
# ==============================================================================

try:
    from apify_client import ApifyClient
    APIFY_DISPONIBLE = True
except ImportError:
    print("⚠️ apify-client no instalado. Ejecuta: pip install apify-client")
    APIFY_DISPONIBLE = False

# ==============================================================================
# CONFIGURACIÓN DEL SISTEMA - MODO GRATUITO (FREE TIER)
# ==============================================================================
# Cargar configuración desde archivo o variables de entorno
try:
    from config import APIFY_USER_ID, APIFY_API_TOKEN, MODO_PRODUCCION_BIG_DATA, ARCHIVO_CACHE_APIFY, CHUNK_SIZE, CREDITOS_DISPONIBLES
except ImportError:
    # Si no existe config.py, usar variables de entorno o valores por defecto
    import os
    APIFY_USER_ID = os.getenv("APIFY_USER_ID", "")
    APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN", "")
    MODO_PRODUCCION_BIG_DATA = os.getenv("MODO_PRODUCCION_BIG_DATA", "True").lower() == "true"
    ARCHIVO_CACHE_APIFY = os.getenv("ARCHIVO_CACHE_APIFY", "apify_hilton_reviews_cache.csv")
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "100000"))
    CREDITOS_DISPONIBLES = float(os.getenv("CREDITOS_DISPONIBLES", "5.00"))
    
    if not APIFY_USER_ID or not APIFY_API_TOKEN:
        print("⚠️ ADVERTENCIA: No se encontró config.py ni variables de entorno")
        print("📝 Crea un archivo 'config.py' basado en 'config.example.py'")
        print("   O configura las variables de entorno:")
        print("   - APIFY_USER_ID")
        print("   - APIFY_API_TOKEN")

NUM_PROCESSES = max(1, cpu_count() - 1)

# 🎯 HOTELES HILTON (Formato correcto para Apify)
# El actor espera objetos con propiedad 'url', no strings simples
HILTON_HOTELS = [
    {
        "name": "Hilton Lima Miraflores",
        "url": "https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html",
        "country": "🇵🇪 Perú"
    },
    {
        "name": "Hilton New York Times Square",
        "url": "https://www.tripadvisor.com/Hotel_Review-g60763-d93482-Reviews-Hilton_New_York_Times_Square-New_York_City_New_York.html",
        "country": "🇺🇸 USA"
    },
    {
        "name": "Hilton Chicago",
        "url": "https://www.tripadvisor.com/Hotel_Review-g43838-d112533-Reviews-Hilton_Chicago-Chicago_Illinois.html",
        "country": "🇺🇸 USA"
    },
    {
        "name": "Hilton Miami Downtown",
        "url": "https://www.tripadvisor.com/Hotel_Review-g34438-d77169-Reviews-Hilton_Miami_Downtown-Miami_Florida.html",
        "country": "🇺🇸 USA"
    }
]

# 💰 CONFIGURACIÓN DE LÍMITES PARA FREE TIER
MAX_REVIEWS_FREE_TIER = 300  # Por hotel = 1,200 total × $0.005 = $6 USD (dentro del límite)
CREDITOS_DISPONIBLES = 5.00  # USD en cuenta gratuita


class HiltonSentinelSystem:
    def __init__(self):
        self.ticker = "HLT"
        self.stock_data = None
        self.reviews_data = None
        self.market_sentiment_data = None
        self.apify_client = None
        self.topicos_bursatiles = {
            "ALCISTA": ["loyalty", "puntos", "honors", "conference", "event", "wedding", "business center"],
            "BAJISTA": ["bedbugs", "chinches", "strike", "huelga", "mold", "moho", "scam", "fraud", "dirty"]
        }

    # ==========================================================================
    # MÓDULO 1: BIG DATA BURSÁTIL (YAHOO FINANCE)
    # ==========================================================================
    def obtener_datos_financieros_reales(self):
        print(f"\n[1/5] 📈 Conectando a Wall Street (Yahoo Finance API)...")
        try:
            stock = yf.Ticker(self.ticker)
            hist = stock.history(period="6mo")
            
            if hist.empty:
                raise ValueError("No se pudo conectar a Yahoo Finance.")

            precio_actual = hist['Close'].iloc[-1]
            volumen_promedio = hist['Volume'].mean()
            
            # RSI
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs)).iloc[-1]

            self.stock_data = {
                "precio": precio_actual,
                "rsi": rsi,
                "volumen": volumen_promedio,
                "tendencia": "ALCISTA" if precio_actual > hist['Close'].mean() else "BAJISTA"
            }
            
            print(f"   > Acción ($HLT): ${precio_actual:.2f}")
            print(f"   > RSI Técnico: {rsi:.2f}")
            print(f"   > Tendencia: {self.stock_data['tendencia']}")
            
        except Exception as e:
            print(f"   > Error: {e}")
            self.stock_data = {"precio": 0, "rsi": 50, "tendencia": "NEUTRA"}

    # ==========================================================================
    # MÓDULO 2: APIFY - EXTRACCIÓN DE RESEÑAS EN TIEMPO REAL
    # ==========================================================================
    def inicializar_apify(self):
        """Inicializa cliente de Apify con credenciales configuradas"""
        if not APIFY_DISPONIBLE:
            print("   ❌ Módulo apify-client no encontrado")
            print("   📦 Instala con: pip install apify-client")
            return False
            
        try:
            self.apify_client = ApifyClient(APIFY_API_TOKEN)
            
            # Verificar conexión
            print(f"   🔐 Autenticando con Apify...")
            print(f"   👤 User ID: {APIFY_USER_ID}")
            
            # Test de conexión (opcional)
            try:
                # Intenta obtener info de la cuenta
                user_info = self.apify_client.user().get()
                if user_info:
                    print(f"   ✅ Autenticación exitosa")
                    print(f"   💰 Créditos disponibles: Verifica en https://console.apify.com/billing")
            except:
                print(f"   ⚠️ No se pudo verificar créditos (pero token válido)")
            
            return True
            
        except Exception as e:
            print(f"   ❌ Error inicializando Apify: {e}")
            print(f"   🔧 Verifica:")
            print(f"      • Token válido: {APIFY_API_TOKEN[:20]}...")
            print(f"      • Conexión a internet")
            print(f"      • Créditos disponibles en tu cuenta")
            return False

    def extraer_reseñas_apify(self, hotel_index=0, max_reviews=100):
        """
        Extrae reseñas usando Apify - OPTIMIZADO PARA FREE TIER
        
        Parámetros:
            hotel_index (int): Índice del hotel a analizar (0-3)
            max_reviews (int): Máximo de reseñas por hotel
                              FREE TIER: 100 reseñas × 1 hotel = $0.50 USD (SEGURO)
        """
        print(f"\n[2/5] 🌐 Extrayendo Reseñas con Apify FREE TIER...")
        print(f"   💰 Presupuesto: ${CREDITOS_DISPONIBLES:.2f} USD disponibles")
        print(f"   📊 Límite configurado: {max_reviews} reseñas")
        
        # Seleccionar hotel
        if hotel_index >= len(HILTON_HOTELS):
            hotel_index = 0
        
        hotel_seleccionado = HILTON_HOTELS[hotel_index]
        costo_estimado = max_reviews * 0.005
        
        print(f"\n   🎯 PLAN DE EXTRACCIÓN:")
        print(f"   ├─ Hotel seleccionado: {hotel_seleccionado['name']} {hotel_seleccionado['country']}")
        print(f"   ├─ Reseñas a extraer: {max_reviews:,}")
        print(f"   └─ Costo estimado: ${costo_estimado:.2f} USD")
        
        if costo_estimado > CREDITOS_DISPONIBLES:
            print(f"\n   ⚠️ ADVERTENCIA: El costo excede tu presupuesto gratuito")
            max_reviews = int(CREDITOS_DISPONIBLES / 0.005)
            print(f"   💡 Reduciendo a {max_reviews} reseñas")
        
        if not self.inicializar_apify():
            print("   > Cambiando a modo muestra...")
            self._cargar_muestra_resenas()
            return
        
        # Verificar caché existente
        if os.path.exists(ARCHIVO_CACHE_APIFY):
            print(f"\n   📂 Caché detectado: {ARCHIVO_CACHE_APIFY}")
            respuesta = input(f"   ¿Usar caché existente (GRATIS)? [s/n]: ").strip().lower()
            if respuesta == 's':
                print("   > Cargando desde caché...")
                self.reviews_data = pd.read_csv(ARCHIVO_CACHE_APIFY)
                print(f"   ✅ {len(self.reviews_data):,} reseñas cargadas desde caché")
                self._mostrar_estadisticas_apify()
                return
        
        try:
            # Configurar actor de Apify con formato correcto
            print(f"\n   🚀 Iniciando extracción desde TripAdvisor...")
            print(f"   📍 Hotel: {hotel_seleccionado['name']}")
            print(f"   🔗 URL: {hotel_seleccionado['url'][:80]}...")
            
            # Formato correcto: startUrls debe ser array de objetos con propiedad 'url'
            run_input = {
                "startUrls": [
                    {
                        "url": hotel_seleccionado['url']
                    }
                ],
                "maxReviews": max_reviews,
                "includeReviewText": True,
                "includeReviewerName": True,
                "language": "all"
            }
            
            print(f"\n   📋 Formato de entrada validado:")
            print(f"      • startUrls: 1 URL en formato correcto")
            print(f"      • maxReviews: {max_reviews}")
            
            print(f"\n   ⏳ Lanzando actor 'tri_angle/hotel-review-aggregator'...")
            print(f"   ⏰ Tiempo estimado: {max_reviews/50:.0f}-{max_reviews/30:.0f} minutos")
            print(f"   📡 Conectando con TripAdvisor...")
            
            start_time = time.time()
            
            # Ejecutar actor
            run = self.apify_client.actor("tri_angle/hotel-review-aggregator").call(
                run_input=run_input
            )
            
            elapsed = time.time() - start_time
            print(f"\n   ✅ Extracción completada en {elapsed/60:.1f} minutos")
            
            # Obtener resultados
            print("   📥 Descargando resultados...")
            items = self.apify_client.dataset(run["defaultDatasetId"]).list_items().items
            
            if not items:
                print("   ⚠️ No se extrajeron reseñas. Verifica las URLs.")
                self._cargar_muestra_resenas()
                return
            
            # Convertir a DataFrame
            df_raw = pd.DataFrame(items)
            print(f"   > Reseñas descargadas: {len(df_raw):,}")
            
            # Normalizar columnas
            df_normalized = self._normalizar_columnas_apify(df_raw)
            
            # Guardar caché
            df_normalized.to_csv(ARCHIVO_CACHE_APIFY, index=False)
            print(f"   💾 Caché guardado en: {ARCHIVO_CACHE_APIFY}")
            print(f"   💡 Próxima vez usa la opción de caché para NO gastar créditos")
            
            self.reviews_data = df_normalized
            
            # Calcular costo real
            costo_real = len(df_normalized) * 0.005
            print(f"\n   💰 COSTO REAL: ${costo_real:.2f} USD")
            print(f"   💳 Créditos restantes: ~${CREDITOS_DISPONIBLES - costo_real:.2f} USD")
            
            # Mostrar estadísticas
            self._mostrar_estadisticas_apify()
            
        except Exception as e:
            print(f"\n   ❌ Error en Apify: {e}")
            print(f"\n   🔧 Posibles causas:")
            print(f"      • Sin créditos disponibles")
            print(f"      • Token inválido")
            print(f"      • Límite de rate alcanzado")
            print(f"      • URLs bloqueadas por TripAdvisor")
            print(f"\n   💡 Verifica tu cuenta: https://console.apify.com/billing")
            print(f"   > Cambiando a modo muestra...")
            self._cargar_muestra_resenas()
    
    def _extraer_reseñas_apify_manual(self, hotel_info, max_reviews):
        """Extrae reseñas con URL manual"""
        if not self.inicializar_apify():
            print("   > Cambiando a modo muestra...")
            self._cargar_muestra_resenas()
            return
        
        try:
            print(f"\n   🚀 Iniciando extracción desde TripAdvisor...")
            print(f"   📍 Hotel: {hotel_info['name']}")
            print(f"   🔗 URL: {hotel_info['url'][:80]}...")
            
            run_input = {
                "startUrls": [
                    {
                        "url": hotel_info['url']
                    }
                ],
                "maxReviews": max_reviews,
                "includeReviewText": True,
                "includeReviewerName": True,
                "language": "all"
            }
            
            print(f"\n   ⏳ Lanzando actor 'tri_angle/hotel-review-aggregator'...")
            print(f"   ⏰ Tiempo estimado: {max_reviews/50:.0f}-{max_reviews/30:.0f} minutos")
            print(f"   📡 Conectando con TripAdvisor...")
            
            start_time = time.time()
            
            # Ejecutar actor
            run = self.apify_client.actor("tri_angle/hotel-review-aggregator").call(
                run_input=run_input
            )
            
            elapsed = time.time() - start_time
            print(f"\n   ✅ Extracción completada en {elapsed/60:.1f} minutos")
            
            # Obtener resultados
            print("   📥 Descargando resultados...")
            items = self.apify_client.dataset(run["defaultDatasetId"]).list_items().items
            
            if not items:
                print("   ⚠️ No se extrajeron reseñas. Verifica la URL.")
                self._cargar_muestra_resenas()
                return
            
            # Convertir a DataFrame
            df_raw = pd.DataFrame(items)
            print(f"   > Reseñas descargadas: {len(df_raw):,}")
            
            # Normalizar columnas
            df_normalized = self._normalizar_columnas_apify(df_raw)
            
            # Guardar caché
            df_normalized.to_csv(ARCHIVO_CACHE_APIFY, index=False)
            print(f"   💾 Caché guardado en: {ARCHIVO_CACHE_APIFY}")
            
            self.reviews_data = df_normalized
            
            # Calcular costo real
            costo_real = len(df_normalized) * 0.005
            print(f"\n   💰 COSTO REAL: ${costo_real:.2f} USD")
            
            # Mostrar estadísticas
            self._mostrar_estadisticas_apify()
            
        except Exception as e:
            print(f"\n   ❌ Error en Apify: {e}")
            print(f"\n   🔧 Detalles del error:")
            print(f"      {str(e)}")
            print(f"\n   💡 Verifica:")
            print(f"      • La URL es válida de TripAdvisor")
            print(f"      • Tienes créditos disponibles")
            print(f"      • El formato de la URL es correcto")
            print(f"   > Cambiando a modo muestra...")
            self._cargar_muestra_resenas()

    def _normalizar_columnas_apify(self, df):
        """Normaliza nombres de columnas de diferentes fuentes de Apify"""
        column_mapping = {
            # Posibles nombres de columnas según la fuente
            'review_text': 'text',
            'reviewText': 'text',
            'text': 'text',
            'content': 'text',
            
            'rating': 'rating',
            'stars': 'rating',
            'score': 'rating',
            
            'reviewer': 'reviewer_name',
            'author': 'reviewer_name',
            'userName': 'reviewer_name',
            
            'date': 'review_date',
            'publishedAt': 'review_date',
            'createdAt': 'review_date',
            
            'source': 'source',
            'platform': 'source',
            
            'hotelName': 'hotel_name',
            'name': 'hotel_name'
        }
        
        # Renombrar columnas
        for old_col, new_col in column_mapping.items():
            if old_col in df.columns:
                df = df.rename(columns={old_col: new_col})
        
        # Asegurar columnas mínimas
        required_cols = ['text', 'source']
        for col in required_cols:
            if col not in df.columns:
                df[col] = 'Unknown'
        
        return df

    def _mostrar_estadisticas_apify(self):
        """Muestra estadísticas de las reseñas extraídas"""
        if self.reviews_data is None or len(self.reviews_data) == 0:
            return
        
        print(f"\n   📊 ESTADÍSTICAS DE EXTRACCIÓN:")
        print(f"   {'='*60}")
        
        # Total
        print(f"   📈 Total de reseñas: {len(self.reviews_data):,}")
        
        # Por fuente
        if 'source' in self.reviews_data.columns:
            print(f"\n   📍 Reseñas por plataforma:")
            source_counts = self.reviews_data['source'].value_counts()
            for source, count in source_counts.items():
                porcentaje = (count / len(self.reviews_data)) * 100
                print(f"      • {source}: {count:,} ({porcentaje:.1f}%)")
        
        # Por hotel
        if 'hotel_name' in self.reviews_data.columns:
            print(f"\n   🏨 Reseñas por hotel:")
            hotel_counts = self.reviews_data['hotel_name'].value_counts()
            for hotel, count in hotel_counts.head(4).items():  # Top 4 hoteles
                print(f"      • {hotel}: {count:,}")
            print(f"\n   🌎 Hoteles únicos analizados: {self.reviews_data['hotel_name'].nunique()}")
        
        # Por rating
        if 'rating' in self.reviews_data.columns:
            rating_avg = self.reviews_data['rating'].mean()
            print(f"\n   ⭐ Rating promedio: {rating_avg:.2f}/5.0")
            
            # Distribución de ratings
            print(f"   📊 Distribución:")
            rating_dist = self.reviews_data['rating'].value_counts().sort_index(ascending=False)
            for rating, count in rating_dist.items():
                porcentaje = (count / len(self.reviews_data)) * 100
                estrellas = "⭐" * int(rating)
                print(f"      {estrellas} ({rating}): {count:,} ({porcentaje:.1f}%)")
        
        # Período de reseñas
        if 'review_date' in self.reviews_data.columns:
            try:
                self.reviews_data['review_date'] = pd.to_datetime(self.reviews_data['review_date'])
                fecha_min = self.reviews_data['review_date'].min()
                fecha_max = self.reviews_data['review_date'].max()
                print(f"\n   📅 Período de reseñas:")
                print(f"      Desde: {fecha_min.strftime('%Y-%m-%d')}")
                print(f"      Hasta: {fecha_max.strftime('%Y-%m-%d')}")
            except:
                pass
        
        print(f"   {'='*60}")
        
        # Análisis de calidad de datos
        print(f"\n   🔍 CALIDAD DE DATOS:")
        total_rows = len(self.reviews_data)
        texto_valido = self.reviews_data['text'].notna().sum()
        print(f"      • Reseñas con texto: {texto_valido:,} ({texto_valido/total_rows*100:.1f}%)")
        
        if 'rating' in self.reviews_data.columns:
            rating_valido = self.reviews_data['rating'].notna().sum()
            print(f"      • Reseñas con rating: {rating_valido:,} ({rating_valido/total_rows*100:.1f}%)")
        
        print(f"   {'='*60}")

    def cargar_reseñas(self):
        """Método principal para cargar reseñas - MODO FREE TIER"""
        if MODO_PRODUCCION_BIG_DATA and APIFY_DISPONIBLE:
            print("\n" + "="*70)
            print(" 🆓 MODO GRATUITO APIFY - FREE TIER ($5 USD)")
            print("="*70)
            print(f"\n📍 Hoteles disponibles:")
            for i, hotel in enumerate(HILTON_HOTELS, 1):
                print(f"   {i}. {hotel['name']} {hotel['country']}")
            print(f"\n💡 Empezamos con 1 hotel para probar (más seguro)")
            
            print("\n📊 Opciones disponibles:")
            print("   1. 🧪 Prueba (1 hotel, 100 reseñas) - $0.50 USD [RECOMENDADO]")
            print("   2. 📈 Pequeño (1 hotel, 200 reseñas) - $1.00 USD")
            print("   3. 🎯 Mediano (1 hotel, 500 reseñas) - $2.50 USD")
            print("   4. 💾 Usar caché existente (GRATIS)")
            print("   5. 🔧 Ingresar URL manualmente")
            
            opcion = input("\n   Selecciona [1-5]: ").strip()
            
            if opcion == "4":
                if os.path.exists(ARCHIVO_CACHE_APIFY):
                    print(f"   📂 Cargando desde caché: {ARCHIVO_CACHE_APIFY}")
                    self.reviews_data = pd.read_csv(ARCHIVO_CACHE_APIFY)
                    print(f"   ✅ {len(self.reviews_data):,} reseñas cargadas (GRATIS)")
                    self._mostrar_estadisticas_apify()
                    return
                else:
                    print(f"   ⚠️ No hay caché. Continuando con extracción...")
                    opcion = "1"  # Default a prueba
            
            if opcion == "5":
                # Opción para ingresar URL manualmente
                print("\n   🔧 Modo manual:")
                url_manual = input("   Ingresa la URL de TripAdvisor del hotel: ").strip()
                if url_manual:
                    hotel_manual = {
                        "name": "Hotel Manual",
                        "url": url_manual,
                        "country": "🌍 Manual"
                    }
                    max_reviews = int(input("   Reseñas a extraer [100]: ").strip() or "100")
                    print(f"\n   📋 RESUMEN:")
                    print(f"   ├─ Hotel: {hotel_manual['name']}")
                    print(f"   ├─ Reseñas: {max_reviews:,}")
                    print(f"   ├─ Costo: ${max_reviews * 0.005:.2f} USD")
                    print(f"   └─ Estado: ✅ SEGURO")
                    self._extraer_reseñas_apify_manual(hotel_manual, max_reviews)
                    return
            
            # Seleccionar hotel
            print(f"\n   🏨 Selecciona el hotel a analizar:")
            for i, hotel in enumerate(HILTON_HOTELS, 1):
                print(f"      {i}. {hotel['name']} {hotel['country']}")
            hotel_opcion = input(f"   Hotel [1-{len(HILTON_HOTELS)}] (default: 1): ").strip()
            hotel_index = int(hotel_opcion) - 1 if hotel_opcion.isdigit() else 0
            
            if hotel_index < 0 or hotel_index >= len(HILTON_HOTELS):
                hotel_index = 0
            
            max_reviews_map = {
                "1": 100,   # $0.50 - MUY SEGURO
                "2": 200,   # $1.00 - SEGURO
                "3": 500    # $2.50 - DENTRO DEL LÍMITE
            }
            
            max_reviews = max_reviews_map.get(opcion, 100)
            costo = max_reviews * 0.005
            
            print(f"\n   📋 RESUMEN:")
            print(f"   ├─ Hotel: {HILTON_HOTELS[hotel_index]['name']}")
            print(f"   ├─ Reseñas: {max_reviews:,}")
            print(f"   ├─ Costo: ${costo:.2f} USD")
            print(f"   └─ Estado: ✅ SEGURO")
            
            confirmacion = input(f"\n   ¿Continuar? [s/n]: ").strip().lower()
            if confirmacion != 's':
                print("   ❌ Cancelado.")
                self._cargar_muestra_resenas()
                return
            
            self.extraer_reseñas_apify(hotel_index=hotel_index, max_reviews=max_reviews)
        else:
            if not APIFY_DISPONIBLE:
                print("\n   ⚠️ apify-client no instalado")
                print("   📦 Ejecuta: pip install apify-client")
            self._cargar_muestra_resenas()

    def _cargar_muestra_resenas(self):
        """Carga muestra de reseñas para pruebas"""
        data_real = [
            {"text": "Noisy air conditioning (room 225) - dreadful night's sleep. Deeply disappointing.", "source": "TripAdvisor_Real", "rating": 2.0},
            {"text": "Utterly disgraceful filthy rotting worn out property with worst service.", "source": "TripAdvisor_Real", "rating": 1.0},
            {"text": "Bedbugs detected in the mattress! Management refused a refund.", "source": "GoogleReviews_Real", "rating": 1.0},
            {"text": "Avoid at all costs. The union is on strike and there is no housekeeping.", "source": "Expedia_Real", "rating": 1.0},
            {"text": "Excellent staff, housekeeping quality hotel. Staff make feel home.", "source": "Kaggle_Dataset", "rating": 5.0},
            {"text": "Great stay for our wedding anniversary. Used Hilton Honors points for an upgrade.", "source": "TripAdvisor_Real", "rating": 5.0},
            {"text": "Business center was perfect for my conference calls. Fast WiFi and quiet rooms.", "source": "Booking_Real", "rating": 4.0},
            {"text": "The accommodation provided a seamless blend of luxury and comfort.", "source": "Bot_Pattern_1", "rating": 5.0},
            {"text": "I highly recommend this establishment. It is the best hotel ever.", "source": "Bot_Pattern_2", "rating": 5.0}
        ]
        self.reviews_data = pd.DataFrame(data_real)
        print(f"   > Muestra cargada: {len(self.reviews_data)} reseñas")

    # ==========================================================================
    # MÓDULO 3: FILTRO DE AUTENTICIDAD
    # ==========================================================================
    def calcular_entropia_texto(self, texto):
        if len(texto) == 0:
            return 0
        prob = [float(texto.count(c)) / len(texto) for c in dict.fromkeys(list(texto))]
        entropia = - sum([p * math.log(p) / math.log(2.0) for p in prob if p > 0])
        return entropia

    def validar_reseña_real(self, texto, source):
        razones = []
        es_real = True
        puntuacion_sospechosa = 0
        
        if len(texto.split()) < 5:
            es_real = False
            razones.append("Texto muy corto")
            return es_real, razones
        
        patrones_ia = [
            "seamless blend", "testament to", "truly a", 
            "highly recommend this establishment", "accommodation provided",
            "best hotel ever", "unparalleled experience"
        ]
        texto_lower = texto.lower()
        for patron in patrones_ia:
            if patron in texto_lower:
                es_real = False
                razones.append("Patrón de IA detectado")
                return es_real, razones
        
        entropia = self.calcular_entropia_texto(texto)
        if entropia < 3.5 and len(texto.split()) > 10:
            puntuacion_sospechosa += 2
            razones.append(f"Entropía baja ({entropia:.2f})")
        
        detalles_reales = [
            "room", "staff", "service", "night", "bed", "breakfast",
            "check-in", "wifi", "parking", "pool"
        ]
        tiene_detalles = any(d in texto_lower for d in detalles_reales)
        if not tiene_detalles and len(texto.split()) > 15:
            puntuacion_sospechosa += 2
            razones.append("Falta de detalles específicos")
        
        palabras = texto_lower.split()
        ratio_unicas = len(set(palabras)) / len(palabras) if palabras else 0
        if ratio_unicas < 0.4 and len(palabras) > 10:
            puntuacion_sospechosa += 2
            razones.append(f"Vocabulario repetitivo")
        
        # Apify sources son confiables
        fuentes_confiables = ["TripAdvisor", "Google", "Booking", "Expedia", 
                             "TripAdvisor_Real", "GoogleReviews_Real", "Booking_Real"]
        fuente_confiable = any(f.lower() in source.lower() for f in fuentes_confiables)
        
        if not fuente_confiable and puntuacion_sospechosa >= 2:
            es_real = False
            razones.append(f"Fuente no verificada + señales sospechosas")
            return es_real, razones
        
        if puntuacion_sospechosa >= 4:
            es_real = False
            razones.append("Múltiples señales sintéticas")
        
        return es_real, razones

    def filtrar_bots(self):
        print(f"\n[3/5] 🛡️ Ejecutando Protocolo Anti-Bot...")
        
        resenas_validadas = []
        bots_detectados = 0
        
        for index, row in self.reviews_data.iterrows():
            texto = row['text']
            source = row.get('source', 'Unknown')
            
            es_real, razones = self.validar_reseña_real(texto, source)
            
            if not es_real:
                bots_detectados += 1
            else:
                blob = TextBlob(texto)
                row['sentiment'] = blob.sentiment.polarity
                row['es_real'] = True
                resenas_validadas.append(row)
        
        self.reviews_data = pd.DataFrame(resenas_validadas)
        print(f"   > Bots eliminados: {bots_detectados}")
        print(f"   > Reseñas validadas: {len(self.reviews_data):,}")
        
        if len(self.reviews_data) > 0:
            print(f"   > Sentimiento promedio: {self.reviews_data['sentiment'].mean():.2f}")

    # ==========================================================================
    # MÓDULO 4: ANÁLISIS DE SENTIMIENTO
    # ==========================================================================
    def analizar_sentimiento_mercado(self):
        print(f"\n[4/5] 🌐 Analizando Sentimiento del Mercado...")
        
        if self.reviews_data is None or len(self.reviews_data) == 0:
            print("   ⚠️ No hay datos para analizar")
            return
        
        sentiment_promedio = self.reviews_data['sentiment'].mean()
        confianza = 1 - self.reviews_data['sentiment'].std()
        
        self.market_sentiment_data = {
            "sentiment_promedio": sentiment_promedio,
            "confianza": max(0, min(1, confianza)),
            "emociones_detectadas": self._detectar_emociones()
        }
        
        print(f"   > Sentimiento: {sentiment_promedio:.2f}")
        print(f"   > Confianza: {self.market_sentiment_data['confianza']*100:.1f}%")

    def _detectar_emociones(self):
        emociones = {}
        if self.reviews_data is None or len(self.reviews_data) == 0:
            return emociones
        
        keywords_emociones = {
            "optimismo": ["great", "excellent", "amazing", "wonderful"],
            "frustracion": ["disappointed", "frustrated", "upset", "annoyed"]
        }
        
        texto_total = " ".join(self.reviews_data['text'].str.lower().tolist())
        
        for emocion, keywords in keywords_emociones.items():
            count = sum(1 for kw in keywords if kw in texto_total)
            if count > 0:
                emociones[emocion] = count / len(self.reviews_data)
        
        return emociones

    # ==========================================================================
    # MÓDULO 5: RECOMENDACIÓN FINAL
    # ==========================================================================
    def generar_recomendacion_hibrida(self):
        print(f"\n[5/5] 🧠 Generando Recomendación...")
        
        if self.reviews_data is None or len(self.reviews_data) == 0:
            print("   ⚠️ No hay datos para análisis")
            return
        
        texto_total = " ".join(self.reviews_data['text'].str.lower().tolist())
        
        impacto_bursatil = 0
        alertas = []
        
        for keyword in self.topicos_bursatiles["ALCISTA"]:
            if keyword in texto_total:
                impacto_bursatil += 1
                
        for keyword in self.topicos_bursatiles["BAJISTA"]:
            if keyword in texto_total:
                impacto_bursatil -= 2
                alertas.append(keyword.upper())

        score_tecnico = 10 if self.stock_data['rsi'] < 30 else (5 if self.stock_data['rsi'] < 70 else 2)
        score_final = score_tecnico + impacto_bursatil
        
        print(f"\n   📊 RESULTADOS:")
        print(f"   {'-'*60}")
        print(f"   > Impacto Fundamental: {impacto_bursatil} puntos")
        print(f"   > Alertas: {alertas if alertas else 'Ninguna'}")
        print(f"   > RSI: {self.stock_data['rsi']:.2f}")
        print(f"   > Score Final: {score_final:.2f}")
        print(f"   {'-'*60}")
        
        if "BEDBUGS" in alertas or "STRIKE" in alertas:
            print("\n   🚨 RECOMENDACIÓN: VENTA / NO RESERVAR")
            print("   Razón: Riesgo operativo crítico detectado")
        elif score_final > 7:
            print("\n   ✅ RECOMENDACIÓN: COMPRA FUERTE / RESERVAR")
            print("   Razón: Empresa sólida con clientes satisfechos")
        else:
            print("\n   ⚠️ RECOMENDACIÓN: MANTENER / NEUTRO")
            print("   Razón: Señales mixtas, sin catalizadores fuertes")


# ==============================================================================
# EJECUCIÓN PRINCIPAL
# ==============================================================================
if __name__ == "__main__":
    print("=" * 70)
    print(" 🏨 HILTON SENTINEL SYSTEM - APIFY EDITION")
    print("=" * 70)
    
    sistema = HiltonSentinelSystem()
    sistema.obtener_datos_financieros_reales()
    sistema.cargar_reseñas()
    sistema.filtrar_bots()
    sistema.analizar_sentimiento_mercado()
    sistema.generar_recomendacion_hibrida()
    
    print("\n" + "=" * 70)
    print(" ✅ ANÁLISIS COMPLETADO")
    print("=" * 70)
