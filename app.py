import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime
import base64
from PIL import Image
import io

# 1. CONFIGURACIÓN DE PÁGINA
st.set_page_config(page_title="Land Rover Global Atlas", page_icon="🚜", layout="wide")

# 2. CONEXIÓN A BASE DE DATOS (GOOGLE SHEETS)
conn = st.connection("gsheets", type=GSheetsConnection)

def load_data():
    # ttl=0 para que siempre refresque los datos al actualizar
    return conn.read(ttl=0)

def imagen_a_base64(uploaded_file):
    if uploaded_file is not None:
        img = Image.open(uploaded_file)
        img.thumbnail((400, 400)) # Tamaño optimizado para la base de datos
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode()
    return ""

df_vehicles = load_data()

# 3. BARRA LATERAL: FILTROS
st.sidebar.header("🔍 Filtros del Atlas")
modelos_disponibles = ["Todos"]
if not df_vehicles.empty and 'model' in df_vehicles.columns:
    modelos_disponibles += sorted(df_vehicles["model"].unique().tolist())

filtro_modelo = st.sidebar.selectbox("Selecciona un Modelo", modelos_disponibles)

# 4. TABS PRINCIPALES
tab1, tab2, tab3 = st.tabs(["🌍 Mapa de Expediciones", "📝 Registrar mi Landy", "🔐 Panel de Gestión"])

# --- TAB 1: EL MAPA ---
with tab1:
    st.subheader("Explora la red mundial")
    
    # CORRECCIÓN DEFINITIVA: Mapa base estándar sin error de atribución
    m = folium.Map(location=[20, 0], zoom_start=2)
    
    if not df_vehicles.empty:
        # Filtrar solo aprobados y por modelo si aplica
        df_mostrar = df_vehicles[df_vehicles['status'] == 'Aprobado']
        if filtro_modelo != "Todos":
            df_mostrar = df_mostrar[df_mostrar['model'] == filtro_modelo]
        
        for _, v in df_mostrar.iterrows():
            # Crear contenido del Popup con imagen
            html_foto = f'<img src="data:image/jpeg;base64,{v["photo"]}" width="150px"><br>' if str(v["photo"]) != "nan" and v["photo"] else ""
            popup_content = f"""
                <div style='width: 160px; font-family: sans-serif;'>
                    {html_foto}
                    <b>Modelo:</b> {v['model']}<br>
                    <b>Dueño:</b> {v['owner']}<br>
                    <p style='font-size: 11