# examen del tercer paracial de herramientas de visualizacion# Tablero de cine con la API de TMDB

Tablero interactivo hecho con **Streamlit** que consume la API de [The Movie Database (TMDB)](https://www.themoviedb.org/) y responde la pregunta: **¿qué películas aprueba el público?**

Evaluación de la Unidad III de Herramientas de Visualización (IDIA224), Universidad Politécnica de Querétaro.

**App publicada:** https://examen-del-tercer-paracial-de-herramientas-de-visualizacion-o4.streamlit.app/

## Qué muestra

- **Datos:** las 400 películas más populares estrenadas desde el año 2000 con al menos 100 votos (calificación, votos, popularidad, fecha de estreno y género principal).
- **Controles (barra lateral):** rango de años de estreno, género principal y votos mínimos.
- **Indicadores:** número de películas, calificación promedio, votos por película (mediana) y género mejor calificado.
- **Gráficas:**
  1. Distribución de las calificaciones.
  2. Comparación de la calificación promedio por género.
  3. Relación entre número de votos y calificación.
  4. Evolución de la calificación promedio por año de estreno.

## Requisitos

- Python 3.10 o superior
- Una cuenta gratuita en TMDB para obtener un token de la API

## Cómo correrlo en tu equipo

### 1. Clonar el repositorio

```bash
git clone https://github.com/the-jp7/examen-del-tercer-paracial-de-herramientas-de-visualizacion.git
cd examen-del-tercer-paracial-de-herramientas-de-visualizacion
```

### 2. Crear el entorno virtual e instalar las dependencias

En Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En macOS o Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Obtener el token de TMDB

1. Crea una cuenta en https://www.themoviedb.org
2. Entra a **Configuración → API** y solicita una llave de uso personal.
3. Copia el **API Read Access Token** (el largo, que empieza con `eyJ`) o el **API Key** (32 caracteres). La app acepta cualquiera de los dos.

### 4. Guardar el token en `secrets.toml`

Crea la carpeta `.streamlit` y dentro un archivo llamado `secrets.toml` con esta línea (hay un ejemplo en `secrets.toml.ejemplo`):

```toml
tmdb_token = "AQUI_VA_TU_TOKEN"
```

Reemplaza `AQUI_VA_TU_TOKEN` por tu token real. En PowerShell puedes hacerlo así:

```powershell
mkdir .streamlit -Force
Copy-Item secrets.toml.ejemplo .streamlit\secrets.toml
```

y luego editar el archivo para poner tu token.

> **Importante:** `.streamlit/secrets.toml` está en el `.gitignore` y nunca debe subirse al repositorio.

### 5. Ejecutar la app

```bash
streamlit run app.py
```

Se abre en el navegador, normalmente en http://localhost:8501.

## Cómo publicarlo en Streamlit Cloud

1. Sube el código a un repositorio público de GitHub (sin `secrets.toml`).
2. Entra a https://share.streamlit.io y elige **Create app**.
3. Selecciona el repositorio, la rama `main` y el archivo principal `app.py`.
4. En **Advanced settings → Secrets** pega la misma línea:

   ```toml
   tmdb_token = "TU_TOKEN"
   ```
5. Da clic en **Deploy**.

El código es el mismo en tu equipo y en la nube: lee el token con `st.secrets["tmdb_token"]`.

## Manejo de errores

La app no muestra pantalla roja. Avisa con un mensaje claro y se detiene cuando:

- falta el token o todavía tiene el valor de ejemplo,
- TMDB rechaza el token (error 401) o se pasa del límite de peticiones (429),
- no hay conexión con la API,
- los filtros elegidos no dejan ninguna película.

## Estructura del repositorio

| Archivo | Para qué sirve |
| --- | --- |
| `app.py` | Código del tablero |
| `requirements.txt` | Dependencias de Python |
| `secrets.toml.ejemplo` | Forma del archivo de secretos, sin el valor real |
| `.gitignore` | Evita subir el token, el entorno virtual y archivos de datos |

## Créditos

Datos de The Movie Database (TMDB). Este producto usa la API de TMDB pero no está avalado ni certificado por TMDB.
