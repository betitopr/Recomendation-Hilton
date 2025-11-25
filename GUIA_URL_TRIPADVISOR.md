# 🔗 Guía: Cómo Obtener URL Correcta de TripAdvisor

## 📍 Pasos para Obtener la URL de un Hotel en TripAdvisor

### Método 1: Desde el Navegador (Más Fácil)

1. **Abre TripAdvisor en tu navegador**
   - Ve a: https://www.tripadvisor.com

2. **Busca el hotel**
   - En la barra de búsqueda, escribe: "Hilton [nombre de la ciudad]"
   - Ejemplo: "Hilton Lima Miraflores"

3. **Selecciona el hotel de los resultados**
   - Haz clic en el nombre del hotel

4. **Copia la URL completa**
   - La URL estará en la barra de direcciones del navegador
   - Debe verse así:
   ```
   https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html
   ```

### Método 2: Desde la Página de Reseñas

1. **Ve a la página del hotel**
2. **Haz clic en "Ver todas las reseñas" o "Reviews"**
3. **Copia la URL de esa página**
   - Asegúrate de que la URL contenga "Reviews" en el nombre

## ✅ Formato Correcto de URL

La URL debe tener este formato:

```
https://www.tripadvisor.com/Hotel_Review-[código_ciudad]-[código_hotel]-Reviews-[nombre_hotel]-[ciudad]-[región].html
```

### Ejemplo de URL Válida:

```
https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html
```

### Componentes de la URL:

- `g294316` = Código geográfico de Lima, Perú
- `d301585` = ID único del hotel
- `Hilton_Lima_Miraflores` = Nombre del hotel (con guiones bajos)
- `Lima_Lima_Region` = Ubicación

## 🔍 URLs de Ejemplo (Hoteles Hilton)

### 1. Hilton Lima Miraflores (Perú)
```
https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html
```

### 2. Hilton New York Times Square (USA)
```
https://www.tripadvisor.com/Hotel_Review-g60763-d93482-Reviews-Hilton_New_York_Times_Square-New_York_City_New_York.html
```

### 3. Hilton Chicago (USA)
```
https://www.tripadvisor.com/Hotel_Review-g43838-d112533-Reviews-Hilton_Chicago-Chicago_Illinois.html
```

### 4. Hilton Miami Downtown (USA)
```
https://www.tripadvisor.com/Hotel_Review-g34438-d77169-Reviews-Hilton_Miami_Downtown-Miami_Florida.html
```

## ⚠️ Errores Comunes a Evitar

### ❌ URLs Incorrectas:

1. **URL de búsqueda** (no funciona):
   ```
   https://www.tripadvisor.com/Search?q=hilton+lima
   ```

2. **URL sin "Reviews"** (puede no funcionar):
   ```
   https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Hilton_Lima_Miraflores-Lima_Lima_Region.html
   ```

3. **URL acortada o con parámetros** (no funciona):
   ```
   https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html?m=12345
   ```

### ✅ URL Correcta:

```
https://www.tripadvisor.com/Hotel_Review-g294316-d301585-Reviews-Hilton_Lima_Miraflores-Lima_Lima_Region.html
```

## 🧪 Cómo Verificar que la URL es Correcta

1. **Abre la URL en tu navegador**
2. **Verifica que muestre:**
   - ✅ El nombre del hotel
   - ✅ Las reseñas de clientes
   - ✅ El rating del hotel
   - ✅ Información del hotel

3. **Si ves una página de error o búsqueda, la URL no es correcta**

## 💡 Tips Adicionales

- **Usa URLs en inglés**: Aunque el sitio esté en español, usa la versión en inglés de la URL
- **Elimina parámetros**: Si la URL tiene `?m=...` o `&...` al final, elimínalos
- **Copia completa**: Asegúrate de copiar toda la URL, incluyendo `https://`
- **Verifica antes de usar**: Siempre abre la URL en el navegador antes de usarla en el script

## 🚀 Uso en el Script

Cuando uses la opción 5 (Ingresar URL manualmente), simplemente pega la URL completa que copiaste:

```
Selecciona [1-5]: 5

🔧 Modo manual:
Ingresa la URL de TripAdvisor del hotel: [PEGA AQUÍ LA URL]
Reseñas a extraer [100]: 100
```

