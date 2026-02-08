import streamlit as st
import pandas as pd
import os
from duckduckgo_search import DDGS

st.set_page_config(page_title="Mi Biblioteca Gamer", layout="wide")

# --- BASE DE DATOS LOCAL ---
DB_FILE = "biblioteca_juegos.csv"
if not os.path.exists(DB_FILE):
    pd.DataFrame(columns=["Título", "Plataforma", "Platinado", "Imagen"]).to_csv(DB_FILE, index=False)
df = pd.read_csv(DB_FILE)

st.title("🎮 Mi Biblioteca Gamer (Buscador Directo)")

# --- BUSCADOR INTELIGENTE ---
with st.sidebar:
    st.header("🔍 Registrar Juego")
    query = st.text_input("Nombre del juego y consola:")
    
    if query:
        with st.spinner('Buscando información...'):
            try:
                # Buscamos la imagen y el nombre real en internet
                with DDGS() as ddgs:
                    # Buscamos imágenes del juego
                    busqueda_img = list(ddgs.images(query, max_results=1))
                    url_imagen = busqueda_img[0]['image'] if busqueda_img else ""
                
                if url_imagen:
                    st.image(url_imagen, width=200)
                
                nombre_confirmado = query.title()
                st.success(f"Listo para añadir: {nombre_confirmado}")
                
                # Selección de plataforma manual (más fiable sin API)
                consola = st.selectbox("¿En qué plataforma?", ["PS5", "PS4", "Xbox", "Switch", "PC", "Retro"])
                
                # Lógica de Trofeos
                es_ps = "PS" in consola
                platinado = st.checkbox("¿Tienes el Platino? 🏆") if es_ps else False

                if st.button("➕ Añadir a mi Lista"):
                    nueva_fila = pd.DataFrame([[nombre_confirmado, consola, platinado, url_imagen]], columns=df.columns)
                    df = pd.concat([df, nueva_fila], ignore_index=True)
                    df.to_csv(DB_FILE, index=False)
                    st.success("¡Guardado!")
                    st.rerun()
            except Exception as e:
                st.error("Error al buscar. Intenta escribir el nombre más simple.")

# --- TU BIBLIOTECA ---
st.subheader("📦 Mi Estantería")
busqueda_local = st.text_input("🔍 Buscar en mi lista...")

df_ver = df[df["Título"].str.contains(busqueda_local, case=False, na=False)] if busqueda_local else df

if not df_ver.empty:
    cols = st.columns(4)
    for idx, row in df_ver.iterrows():
        with cols[idx % 4]:
            if row["Imagen"]: st.image(row["Imagen"], use_container_width=True)
            platino = " 🏆" if str(row["Platinado"]) == "True" else ""
            st.markdown(f"**{row['Título']}{platino}**")
            st.caption(f"🕹️ {row['Plataforma']}")
            if st.button("🗑️", key=f"del_{idx}"):
                df = df.drop(idx)
                df.to_csv(DB_FILE, index=False)
                st.rerun()
