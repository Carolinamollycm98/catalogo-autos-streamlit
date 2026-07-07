import pandas as pd
import streamlit as st
import os
import glob

st.set_page_config(page_title="Catálogo de Autos", page_icon="🏎️", layout="wide")

# ----------------------------------------------------------------
# Estilos personalizados
# ----------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700;800&display=swap');

html, body, [class*="css"]  {
    font-family: 'Poppins', sans-serif;
}

.hero {
    background: linear-gradient(120deg, #0f172a 0%, #1e293b 40%, #ea580c 130%);
    padding: 2.2rem 2.5rem;
    border-radius: 18px;
    margin-bottom: 1.6rem;
    box-shadow: 0 10px 30px rgba(0,0,0,0.25);
}
.hero h1 {
    color: #ffffff;
    font-weight: 800;
    font-size: 2.4rem;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero p {
    color: #cbd5e1;
    font-size: 1.05rem;
    margin-top: 0.4rem;
    margin-bottom: 0;
}

.metric-card {
    background: #ffffff;
    border-radius: 14px;
    padding: 1.1rem 1.3rem;
    box-shadow: 0 4px 14px rgba(0,0,0,0.08);
    border-left: 5px solid #ea580c;
    text-align: left;
}
.metric-card .label {
    color: #64748b;
    font-size: 0.8rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
.metric-card .value {
    color: #0f172a;
    font-size: 1.7rem;
    font-weight: 800;
    margin-top: 0.15rem;
}

section[data-testid="stSidebar"] {
    background: #0f172a;
}
section[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

.stTabs [data-baseweb="tab"] {
    font-weight: 600;
    font-size: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------
# Carga de datos (con caché para no releer el CSV en cada acción)
# ----------------------------------------------------------------
@st.cache_data
def cargar_datos():
    posibles = ["Datos.csv"] + glob.glob("Datos*.csv")
    ruta = next((p for p in posibles if os.path.exists(p)), None)
    if ruta is None:
        st.error(
            "No se encontró el archivo Datos.csv en /content. "
            "Sube el archivo con la celda de 'files.upload()' antes de ejecutar la app."
        )
        st.stop()
    df = pd.read_csv(ruta)
    coords = df["Map"].str.strip("()").str.split(",", expand=True)
    df["lat"] = pd.to_numeric(coords[0], errors="coerce")
    df["lon"] = pd.to_numeric(coords[1], errors="coerce")
    return df

df = cargar_datos()

# ----------------------------------------------------------------
# Encabezado tipo "hero"
# ----------------------------------------------------------------
st.markdown("""
<div class="hero">
    <h1>🏎️ Catálogo de Autos en México</h1>
    <p>Explora, filtra y visualiza el inventario de vehículos disponibles en tiempo real.</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------
# Filtros (barra lateral)
# ----------------------------------------------------------------
st.sidebar.markdown("## 🎛️ Filtros de búsqueda")

marcas = st.sidebar.multiselect("Marca", sorted(df["Make"].unique()))
ciudades = st.sidebar.multiselect("Ubicación", sorted(df["Location"].unique()))
tipo_carroceria = st.sidebar.multiselect("Tipo de carrocería", sorted(df["Body Type"].unique()))
combustible = st.sidebar.multiselect("Tipo de combustible", sorted(df["Fuel Type"].unique()))

anio_min, anio_max = int(df["Year"].min()), int(df["Year"].max())
rango_anio = st.sidebar.slider("Año del vehículo", anio_min, anio_max, (anio_min, anio_max))

precio_min, precio_max = int(df["Price"].min()), int(df["Price"].max())
rango_precio = st.sidebar.slider("Precio (MXN)", precio_min, precio_max, (precio_min, precio_max))

# ----------------------------------------------------------------
# Aplicar filtros
# ----------------------------------------------------------------
df_filtrado = df.copy()

if marcas:
    df_filtrado = df_filtrado[df_filtrado["Make"].isin(marcas)]
if ciudades:
    df_filtrado = df_filtrado[df_filtrado["Location"].isin(ciudades)]
if tipo_carroceria:
    df_filtrado = df_filtrado[df_filtrado["Body Type"].isin(tipo_carroceria)]
if combustible:
    df_filtrado = df_filtrado[df_filtrado["Fuel Type"].isin(combustible)]

df_filtrado = df_filtrado[
    (df_filtrado["Year"].between(*rango_anio)) &
    (df_filtrado["Price"].between(*rango_precio))
]

# ----------------------------------------------------------------
# Métricas principales (tarjetas custom)
# ----------------------------------------------------------------
precio_promedio = df_filtrado["Price"].mean() if len(df_filtrado) else None
km_promedio = df_filtrado["Mileage"].mean() if len(df_filtrado) else None
anio_reciente = df_filtrado["Year"].max() if len(df_filtrado) else None

m1, m2, m3, m4 = st.columns(4)
tarjetas = [
    (m1, "Vehículos encontrados", f"{len(df_filtrado):,}"),
    (m2, "Precio promedio", f"${precio_promedio:,.0f}" if precio_promedio is not None else "N/A"),
    (m3, "Kilometraje promedio", f"{km_promedio:,.0f} km" if km_promedio is not None else "N/A"),
    (m4, "Año más reciente", f"{anio_reciente}" if anio_reciente is not None else "N/A"),
]
for col, label, valor in tarjetas:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="label">{label}</div>
            <div class="value">{valor}</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# ----------------------------------------------------------------
# Pestañas: Resultados / Gráficas / Mapa
# ----------------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📋 Resultados", "📊 Gráficas", "🗺️ Mapa"])

with tab1:
    st.dataframe(
        df_filtrado[[
            "Make", "Model", "Year", "Price", "Mileage", "Body Type",
            "Transmission", "Fuel Type", "Color", "Location"
        ]],
        use_container_width=True,
        hide_index=True
    )

with tab2:
    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Cantidad de autos por marca**")
        st.bar_chart(df_filtrado["Make"].value_counts().head(10))
    with g2:
        st.markdown("**Precio promedio por tipo de carrocería**")
        st.bar_chart(df_filtrado.groupby("Body Type")["Price"].mean().sort_values(ascending=False))
    st.markdown("**Distribución de precios**")
    st.bar_chart(df_filtrado["Price"])

with tab3:
    mapa_df = df_filtrado.dropna(subset=["lat", "lon"])
    if len(mapa_df):
        st.map(mapa_df[["lat", "lon"]])
    else:
        st.info("No hay datos de ubicación para los filtros seleccionados.")

# ----------------------------------------------------------------
# Pie de página
# ----------------------------------------------------------------
st.divider()
st.caption("Aplicación desarrollada con Python y Streamlit — actividad de despliegue en la Web.")
