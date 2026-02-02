import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

# Configuración de la página
st.set_page_config(page_title="Consultoría AireQuito AI", layout="wide", page_icon="🌬️")

# --- FUNCIÓN PARA EL ICONO ADAPTATIVO (Lucide Cloud-Fog) ---
def render_lucide_icon():
    # El SVG usa stroke="currentColor" para adaptarse al tema de Streamlit
    icon_svg = """
    <div style="display: flex; justify-content: center; margin-bottom: 18px;">
        <svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 24 24" fill="none" 
             stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" 
             style="opacity: 0.8;">
            <path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/>
            <path d="M16 17H7"/>
            <path d="M17 21H9"/>
        </svg>
    </div>
    """
    st.sidebar.markdown(icon_svg, unsafe_allow_html=True)

# --- CARGA DE ACTIVOS ---
@st.cache_resource
def load_assets():
    modelo = joblib.load('modelo_xgboost_quito.pkl')
    df_m = pd.read_csv('Prevision_Municipio_5anios.csv')
    df_h = pd.read_csv('Alerta_Ciudadano_10dias.csv')
    df_m['FECHA'] = pd.to_datetime(df_m['FECHA'])
    df_h['FECHA'] = pd.to_datetime(df_h['FECHA'])
    return modelo, df_m, df_h

modelo, df_m, df_h = load_assets()

# --- SIDEBAR ---
render_lucide_icon() # Llamada al icono adaptativo
st.sidebar.title("Consultoría AI")
st.sidebar.markdown("---")

estaciones_lista = sorted(df_h['ESTACION'].unique())
estacion = st.sidebar.selectbox("📍 Seleccione Estación:", estaciones_lista)

horizonte = st.sidebar.radio(
    "📅 Horizonte de Análisis:",
    ["Ciudadano (Alertas 10 Días)", "Municipio (Tendencia 10 Años)"]
)

# --- CUERPO PRINCIPAL ---
st.title("🌬️ Plataforma de Calidad del Aire - Quito")

if horizonte == "Ciudadano (Alertas 10 Días)":
    st.subheader(f"🚀 Pronóstico de Impacto Inmediato: {estacion}")
    
    data = df_h[df_h['ESTACION'] == estacion]
    
    fig = px.line(data, x='FECHA', y='Alerta_PM25', 
                  title=f"Evolución Horaria de PM2.5 en {estacion}",
                  labels={'Alerta_PM25': 'PM2.5 (µg/m³)', 'FECHA': 'Tiempo'})

    fig.add_hrect(y0=0, y1=15, fillcolor="green", opacity=0.15, line_width=0, annotation_text="ÓPTIMO")
    fig.add_hrect(y0=15, y1=35, fillcolor="yellow", opacity=0.15, line_width=0, annotation_text="MODERADO")
    fig.add_hrect(y0=35, y1=max(data['Alerta_PM25'].max() + 10, 50), fillcolor="red", opacity=0.15, line_width=0, annotation_text="ALERTA")

    st.plotly_chart(fig, use_container_width=True)
    
    c1, c2 = st.columns(2)
    c1.metric("Máximo Previsto", f"{data['Alerta_PM25'].max():.1f} µg/m³")
    c2.metric("Nivel Promedio", f"{data['Alerta_PM25'].mean():.1f} µg/m³")

else:
    st.subheader("🏢 Análisis Comparativo Inter-estacional (2026-2036)")
    st.write("Visualización de tendencia global. La línea azul resalta la estación seleccionada.")

    fig = px.line(df_m, x='FECHA', y='Pronostico_PM25', color='ESTACION',
                  title="Proyección Decenal Multiestación",
                  labels={'Pronostico_PM25': 'PM2.5 Promedio', 'FECHA': 'Año'},
                  color_discrete_sequence=px.colors.qualitative.Pastel)

    fig.update_traces(line=dict(width=1.5), opacity=0.3)
    fig.update_traces(selector=dict(name=estacion), line=dict(width=5, color="blue"), opacity=1.0)

    fig.add_hrect(y0=0, y1=15, fillcolor="green", opacity=0.1, line_width=0, annotation_text="ZONA SEGURA")
    fig.add_hrect(y0=15, y1=35, fillcolor="yellow", opacity=0.1, line_width=0, annotation_text="ZONA DE RIESGO")
    fig.add_hrect(y0=35, y1=max(df_m['Pronostico_PM25'].max() + 5, 45), fillcolor="red", opacity=0.1, line_width=0)

    st.plotly_chart(fig, use_container_width=True)