import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Configuración de la página web
st.set_page_config(page_title="Dashboard Energías Avanzado", layout="wide")

st.title("🌎 Dashboard Global de Transición Energética Avanzado")
st.markdown("Analizando la evolución, distribución y factores socioeconómicos de las energías limpias.")

# 2. Cargar los datos
@st.cache_data
def cargar_datos():
    # ⚠️ RECUERDA: Cambia "tu_archivo.csv" por el nombre real de tu archivo de Kaggle
    df = pd.read_csv("renewable_energy_share_2000_2025.csv") 
    
    # Limpieza: dejamos solo filas con código ISO válido (elimina filas vacías o agregados raros)
    df = df.dropna(subset=['iso_code'])
    # Eliminar códigos ISO que corresponden a regiones completas (ej. OWID_WRL para el mundo)
    df = df[~df['iso_code'].str.startswith('OWID')]
    return df

try:
    df = cargar_datos()

    # Crear Pestañas para organizar el contenido
    tab1, tab2 = st.tabs(["📊 Análisis por País", "🗺️ Vista Global y Correlaciones"])

    # ==========================================
    # PESTAÑA 1: ANÁLISIS POR PAÍS (Tu código original mejorado)
    # ==========================================
    with tab1:
        st.sidebar.header("⚙️ Filtros de Búsqueda")
        paises = sorted(df['country'].unique())
        pais_seleccionado = st.sidebar.selectbox("Selecciona un País o Región:", paises)

        df_filtrado = df[df['country'] == pais_seleccionado].sort_values('year')

        st.header(f"Indicadores Clave - {pais_seleccionado}")
        
        ultimo_anio = df_filtrado['year'].max()
        df_ultimo = df_filtrado[df_filtrado['year'] == ultimo_anio].iloc[0]

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(label="Último Año Disponible", value=int(ultimo_anio))
        with col2:
            share_renovable = df_ultimo['renewables_share_elec']
            st.metric(label="Cuota de Electricidad Renovable", value=f"{share_renovable:.2f} %" if not pd.isna(share_renovable) else "Sin datos")
        with col3:
            pob = df_ultimo['population']
            st.metric(label="Población Estimada", value=f"{pob:,.0f}" if not pd.isna(pob) else "Sin datos")

        st.markdown("---")

        # Gráficos de la Pestaña 1
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            st.subheader("📈 Evolución de la Matriz Eléctrica")
            fig_share = px.line(
                df_filtrado, x='year', y=['renewables_share_elec', 'fossil_share_elec', 'low_carbon_share_elec'],
                title=f"Participación en la generación de electricidad en {pais_seleccionado} (%)",
                labels={'value': 'Porcentaje (%)', 'year': 'Año', 'variable': 'Tipo'},
                markers=True
            )
            st.plotly_chart(fig_share, use_container_width=True)

        with col_g2:
            st.subheader("⚡ Desglose de Generación Renovable (TWh)")
            fuentes_limpias = ['solar_electricity', 'wind_electricity', 'hydro_electricity', 'nuclear_electricity']
            fig_fuentes = px.bar(
                df_filtrado, x='year', y=fuentes_limpias,
                title=f"Generación por fuente limpia en {pais_seleccionado} (TWh)",
                labels={'value': 'Generación (TWh)', 'year': 'Año', 'variable': 'Fuente'},
            )
            st.plotly_chart(fig_fuentes, use_container_width=True)

    # ==========================================
    # PESTAÑA 2: VISTA GLOBAL (MAPAS Y CORRELACIONES)
    # ==========================================
    with tab2:
        st.header("🗺️ Distribución Mundial y Factores Económicos")
        
        # Filtro de año exclusivo para la vista global
        anios_disponibles = sorted(df['year'].unique(), reverse=True)
        anio_global = st.selectbox("Selecciona el año para analizar el mapa mundial:", anios_disponibles, index=0)
        
        df_global_anio = df[df['year'] == anio_global]

        st.markdown("---")
        st.subheader(f"🌍 Mapa de Calor: Cuota de Electricidad Renovable en el año {anio_global}")
        
        # Generar el Mapa Coroplético (Choropleth Map)
        fig_mapa = px.choropleth(
            df_global_anio,
            locations="iso_code",          # Columna con códigos de país (ej. CHL, USA, ESP)
            color="renewables_share_elec",  # Columna que define el color del mapa
            hover_name="country",          # Texto al pasar el mouse
            color_continuous_scale=px.colors.sequential.YlGn, # Escala de colores (Amarillo a Verde)
            labels={'renewables_share_elec': '% Renovables'},
            title=f"Porcentaje de electricidad proveniente de fuentes renovables ({anio_global})"
        )
        # Ajustes de diseño del mapa
        fig_mapa.update_layout(geo=dict(showframe=False, showcoastlines=True, projection_type='equirectangular'))
        st.plotly_chart(fig_mapa, use_container_width=True)

        st.markdown("---")
        
        # Gráfico de Correlación: Economía vs Energía
        st.subheader("💰 ¿Existe relación entre la riqueza de un país (PIB) y su adopción de energías limpias?")
        st.markdown("Cada burbuja representa un país. El tamaño indica su población.")
        
        # Limpiamos datos que no tengan GDP para este gráfico
        df_scatter = df_global_anio.dropna(subset=['gdp', 'renewables_share_elec', 'population'])
        
        fig_scatter = px.scatter(
            df_scatter,
            x="gdp",
            y="renewables_share_elec",
            size="population",          # El tamaño de la burbuja depende de la población
            color="country",            # Color individual por país
            hover_name="country",
            log_x=True,                 # Escala logarítmica para el PIB porque las diferencias son gigantes
            title=f"PIB vs Porcentaje de Electricidad Renovable ({anio_global})",
            labels={'gdp': 'Producto Interno Bruto (PIB - Escala Logarítmica)', 'renewables_share_elec': 'Cuota Renovable (%)'},
        )
        fig_scatter.update_layout(showlegend=False) # Quitamos la leyenda para que no se sature de países
        st.plotly_chart(fig_scatter, use_container_width=True)

except FileNotFoundError:
    st.error("⚠️ Error: No se encontró el archivo CSV. Asegúrate de colocar el nombre exacto de tu archivo en la línea 16 del código.")
except Exception as e:
    st.error(f"Ocurrió un error inesperado: {e}")