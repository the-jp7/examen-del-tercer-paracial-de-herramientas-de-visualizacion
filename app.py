"""Tablero de cine con la API de TMDB.
Herramientas de Visualización · IDIA224 · Unidad III
"""
from datetime import date

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(page_title="Tablero de cine · TMDB", page_icon="🎬", layout="wide")

# ---------- Paleta del curso ----------
GRIS = "#B9C3D1"   # contexto
AZUL = "#1C4C9A"   # lo que destacamos

URL = "https://api.themoviedb.org/3/discover/movie"
NOMBRE_SECRETO = "tmdb_token"

# Los ids de género de TMDB son fijos
GENEROS = {
    28: "Acción", 12: "Aventura", 16: "Animación", 35: "Comedia", 80: "Crimen",
    99: "Documental", 18: "Drama", 10751: "Familia", 14: "Fantasía", 36: "Historia",
    27: "Terror", 10402: "Música", 9648: "Misterio", 10749: "Romance",
    878: "Ciencia ficción", 10770: "Película de TV", 53: "Suspenso",
    10752: "Bélica", 37: "Western",
}


# ---------- Datos ----------
def limpiar(filas: list) -> pd.DataFrame:
    """Convierte la respuesta JSON en una tabla limpia."""
    df = pd.DataFrame(filas)
    if df.empty:
        return df
    columnas = ["id", "title", "release_date", "vote_average", "vote_count",
                "popularity", "genre_ids"]
    df = df[columnas].drop_duplicates("id")
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    for c in ["vote_average", "vote_count", "popularity"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["release_date", "vote_average", "vote_count", "popularity"])
    df = df[df["vote_count"] > 0].copy()
    df["anio"] = df["release_date"].dt.year
    df["genero"] = df["genre_ids"].apply(
        lambda ids: GENEROS.get(ids[0], "Otros") if isinstance(ids, list) and ids else "Sin género"
    )
    # Máximo 9 grupos: los 8 géneros más frecuentes + "Otros"
    top = df["genero"].value_counts().head(8).index
    df["genero"] = df["genero"].where(df["genero"].isin(top), "Otros")
    return df.drop(columns=["genre_ids"]).reset_index(drop=True)


@st.cache_data(ttl=3600, show_spinner="Consultando la API de TMDB…")
def cargar_peliculas(_token: str, desde: str, hasta: str, paginas: int = 20) -> pd.DataFrame:
    """Consulta la API (20 películas por página). El guion bajo en _token evita
    que Streamlit use el token como parte de la llave de caché."""
    # TMDB tiene dos credenciales: el "API Key" corto (32 caracteres) y el
    # "API Read Access Token" largo. La app acepta cualquiera de los dos.
    headers = {"accept": "application/json"}
    extra = {}
    if len(_token) > 40:
        headers["Authorization"] = f"Bearer {_token}"
    else:
        extra["api_key"] = _token
    filas = []
    for pagina in range(1, paginas + 1):
        resp = requests.get(
            URL,
            headers=headers,
            timeout=15,
            params={
                "language": "es-MX",
                "sort_by": "popularity.desc",
                "include_adult": "false",
                "vote_count.gte": 100,
                "primary_release_date.gte": desde,
                "primary_release_date.lte": hasta,
                "page": pagina,
                **extra,
            },
        )
        resp.raise_for_status()
        resultados = resp.json().get("results", [])
        if not resultados:
            break
        filas.extend(resultados)
    return limpiar(filas)


# ---------- Estilo común de las gráficas ----------
def estilo(fig, titulo: str, eje_x: str, eje_y: str):
    fig.update_layout(
        title=dict(text=titulo, x=0, xanchor="left", font=dict(size=15)),
        template="simple_white",
        showlegend=False,
        margin=dict(l=10, r=10, t=60, b=10),
        height=380,
    )
    fig.update_xaxes(title_text=eje_x)
    fig.update_yaxes(title_text=eje_y)
    return fig


# ---------- Encabezado ----------
st.title("🎬 ¿Qué películas aprueba el público?")
st.caption(
    "Películas populares estrenadas desde 2000. Datos de The Movie Database (TMDB). "
    "Este producto usa la API de TMDB pero no está avalado ni certificado por TMDB."
)

# ---------- Token y errores ----------
try:
    TOKEN = st.secrets[NOMBRE_SECRETO]
except Exception as e:
    st.error(
        f"Falta el token de la API. Agrega `{NOMBRE_SECRETO}` en .streamlit/secrets.toml "
        "(en tu equipo) o en la sección Secrets de la app (en Streamlit Cloud). "
        f"Detalle técnico: {type(e).__name__}."
    )
    st.stop()

if not TOKEN or TOKEN == "AQUI_VA_TU_TOKEN":
    st.error("El token está vacío o todavía tiene el valor de ejemplo. Pon tu token real en los Secrets.")
    st.stop()

try:
    datos = cargar_peliculas(TOKEN, "2000-01-01", date.today().isoformat())
except requests.HTTPError as e:
    codigo = e.response.status_code if e.response is not None else "desconocido"
    if codigo == 401:
        st.error("TMDB rechazó el token (error 401). Revisa que sea el API Key (o el Read Access Token) de TMDB y que esté completo.")
    elif codigo == 429:
        st.error("Se alcanzó el límite de peticiones de TMDB (error 429). Intenta de nuevo en unos minutos.")
    else:
        st.error(f"La API respondió con un error (código {codigo}). Intenta de nuevo más tarde.")
    st.stop()
except requests.RequestException:
    st.error("No se pudo conectar con la API de TMDB. Revisa la conexión a internet e intenta de nuevo.")
    st.stop()
except Exception:
    st.error("La API devolvió una respuesta inesperada y no se pudo procesar.")
    st.stop()

if datos.empty:
    st.error("La API no devolvió películas. Intenta de nuevo más tarde.")
    st.stop()

# ---------- Barra lateral: controles ----------
st.sidebar.header("Filtros")
anio_min, anio_max = int(datos["anio"].min()), int(datos["anio"].max())
rango = st.sidebar.slider("Años de estreno", anio_min, anio_max, (anio_min, anio_max))

generos = sorted(datos["genero"].unique())
elegidos = st.sidebar.multiselect("Género principal", generos, default=generos)

votos_tope = max(150, (int(datos["vote_count"].quantile(0.9)) // 50) * 50)
min_votos = st.sidebar.slider("Votos mínimos", 100, votos_tope, 100, step=50)
st.sidebar.caption(f"Base completa: {len(datos)} películas.")

filtrado = datos[
    datos["anio"].between(*rango)
    & datos["genero"].isin(elegidos)
    & (datos["vote_count"] >= min_votos)
]

if filtrado.empty:
    st.warning("No hay películas con esos filtros. Amplía el rango de años, elige más géneros o baja los votos mínimos.")
    st.stop()

f = filtrado

# ---------- Indicadores ----------
por_genero = (
    f.groupby("genero")
    .agg(promedio=("vote_average", "mean"), n=("id", "count"))
    .reset_index()
    .sort_values("promedio")
)
promedio = f["vote_average"].mean()
promedio_total = datos["vote_average"].mean()
mejor_genero = por_genero.iloc[-1]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Películas mostradas", f"{len(f):,}")
c2.metric("Calificación promedio", f"{promedio:.2f}", f"{promedio - promedio_total:+.2f} vs. toda la base")
c3.metric("Votos por película (mediana)", f"{int(f['vote_count'].median()):,}")
c4.metric("Género mejor calificado", mejor_genero["genero"], f"{mejor_genero['promedio']:.2f} de 10", delta_color="off")

st.divider()

col_a, col_b = st.columns(2)

# ---------- 1. Distribución ----------
with col_a:
    q1, q3 = f["vote_average"].quantile([0.25, 0.75])
    limite_bajo = q1 - 1.5 * (q3 - q1)
    limite_alto = q3 + 1.5 * (q3 - q1)
    extremos = int(((f["vote_average"] < limite_bajo) | (f["vote_average"] > limite_alto)).sum())
    mediana = f["vote_average"].median()
    fig = px.histogram(f, x="vote_average", nbins=20)
    fig.update_traces(marker_color=GRIS, marker_line_color="white", marker_line_width=1)
    fig.add_vline(x=mediana, line_color=AZUL, line_width=3,
                  annotation_text=f"Mediana {mediana:.1f}", annotation_font_color=AZUL)
    estilo(fig,
           f"La mitad de las películas califica entre {q1:.1f} y {q3:.1f}; {extremos} son casos extremos",
           "Calificación del público (escala 0 a 10)", "Número de películas")
    st.plotly_chart(fig)

# ---------- 2. Comparación ----------
with col_b:
    if len(por_genero) < 2:
        st.info("Elige al menos dos géneros para comparar entre grupos.")
    else:
        g = por_genero.copy()
        g["rol"] = "Resto"
        g.loc[g["promedio"].idxmax(), "rol"] = "Mejor"
        peor = g.loc[g["promedio"].idxmin(), "genero"]
        fig = px.bar(g, x="promedio", y="genero", orientation="h", color="rol",
                     color_discrete_map={"Mejor": AZUL, "Resto": GRIS},
                     text=g["promedio"].round(2))
        fig.update_yaxes(categoryorder="total ascending")
        fig.update_xaxes(range=[0, 10])
        estilo(fig,
               f"{mejor_genero['genero']} es el género mejor calificado; {peor} es el que menos",
               "Calificación promedio (escala 0 a 10)", "Género principal")
        st.plotly_chart(fig)

col_c, col_d = st.columns(2)

# ---------- 3. Relación ----------
with col_c:
    r = f["vote_count"].rank().corr(f["vote_average"].rank())  # correlación de Spearman
    if len(f) < 5 or pd.isna(r):
        st.info("Se necesitan al menos 5 películas para estudiar la relación entre votos y calificación.")
    else:
        if abs(r) < 0.2:
            frase = "Tener más votos casi no cambia la calificación"
        elif r > 0:
            frase = "Las películas con más votos tienden a calificar mejor"
        else:
            frase = "Las películas con más votos tienden a calificar peor"
        fig = px.scatter(f, x="vote_count", y="vote_average", hover_name="title", log_x=True)
        fig.update_traces(marker=dict(color=AZUL, size=8, opacity=0.55))
        estilo(fig, f"{frase} (correlación = {r:.2f})",
               "Número de votos (escala logarítmica)", "Calificación (escala 0 a 10)")
        st.plotly_chart(fig)

# ---------- 4. Evolución ----------
with col_d:
    por_anio = f.groupby("anio", as_index=False)["vote_average"].mean()
    if len(por_anio) < 2:
        st.info("Elige un rango de al menos dos años para ver la evolución.")
    else:
        primero, ultimo = por_anio.iloc[0], por_anio.iloc[-1]
        cambio = ultimo["vote_average"] - primero["vote_average"]
        verbo = "subió" if cambio > 0.1 else "bajó" if cambio < -0.1 else "se mantuvo casi igual"
        fig = px.line(por_anio, x="anio", y="vote_average", markers=True)
        fig.update_traces(line_color=AZUL, marker_color=AZUL)
        estilo(fig,
               f"La calificación promedio {verbo}: {primero['vote_average']:.2f} en {int(primero['anio'])} "
               f"y {ultimo['vote_average']:.2f} en {int(ultimo['anio'])}",
               "Año de estreno", "Calificación promedio (escala 0 a 10)")
        st.plotly_chart(fig)

with st.expander("Ver los datos filtrados"):
    st.dataframe(
        f[["title", "anio", "genero", "vote_average", "vote_count", "popularity"]]
        .rename(columns={"title": "Título", "anio": "Año", "genero": "Género",
                         "vote_average": "Calificación", "vote_count": "Votos",
                         "popularity": "Popularidad"}),
        hide_index=True,
    )