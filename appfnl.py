import streamlit as st
import pandas as pd
import random
import os

# Configuración visual de G
st.set_page_config(page_title="Geología USS - Modo Grupal", layout="centered")

@st.cache_data
def cargar_datos():
    try:
        df = pd.read_excel("minerales.xlsx", sheet_name="Todo Junto")
        df.columns = [c.strip() for c in df.columns]
        
        # Detector de columna de imagen
        if 'Archivo_Imagen' in df.columns:
            col_img = 'Archivo_Imagen'
        elif 'Imagen' in df.columns:
            col_img = 'Imagen'
        else:
            st.error("G dice: No encuentro la columna de imágenes.")
            return None, None
            
        df = df.dropna(subset=[col_img])
        return df, col_img
    except Exception as e:
        st.error(f"Error al leer el Excel: {e}")
        return None, None

df, col_img = cargar_datos()

# --- INICIALIZACIÓN DE VARIABLES DE SESIÓN ---
if 'game_started' not in st.session_state:
    st.session_state.game_started = False
    st.session_state.modo = "Solitario"
    st.session_state.jugadores = []
    st.session_state.idx_jugador_actual = 0
    st.session_state.puntajes = {}
    st.session_state.ronda_total = 1
    st.session_state.max_rondas = 5
    st.session_state.turnos_del_jugador = 0 # Contador para rotar cada 5
    st.session_state.evaluado = False
    st.session_state.feedback = []
    st.session_state.puntos_ronda = 0
    st.session_state.roca_actual = None

def reiniciar_todo():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# --- PANTALLA DE INICIO (CONFIGURACIÓN) ---
if not st.session_state.game_started:
    st.title("⛏️ Reconocimiento Geológico")
    st.write("Configura tu partida antes de empezar:")
    
    modo = st.radio("Selecciona modo de juego:", ["Solitario", "En Grupo"])
    
    if modo == "Solitario":
        nombre = st.text_input("Tu nombre:", value="Francisco")
        if st.button("Empezar a Estudiar"):
            st.session_state.jugadores = [nombre]
            st.session_state.puntajes = {nombre: 0}
            st.session_state.modo = "Solitario"
            st.session_state.game_started = True
            st.session_state.roca_actual = df.sample(1).to_dict('records')[0]
            st.rerun()
            
    else:
        nombres_raw = st.text_area("Nombres de jugadores (uno por línea):", placeholder="Vicente\nJJ\nFrancisco")
        cant_rondas = st.number_input("Cantidad total de rondas de la partida:", min_value=1, value=10)
        
        if st.button("Iniciar Competición"):
            lista_nombres = [n.strip() for n in nombres_raw.split('\n') if n.strip()]
            if len(lista_nombres) < 2:
                st.warning("G dice: Para jugar en grupo necesito al menos 2 nombres.")
            else:
                st.session_state.jugadores = lista_nombres
                st.session_state.puntajes = {n: 0 for n in lista_nombres}
                st.session_state.max_rondas = cant_rondas
                st.session_state.modo = "Grupo"
                st.session_state.game_started = True
                st.session_state.roca_actual = df.sample(1).to_dict('records')[0]
                st.rerun()

# --- LÓGICA DEL JUEGO ---
else:
    jugador_actual = st.session_state.jugadores[st.session_state.idx_jugador_actual]
    
    # Encabezado dinámico
    st.title("⛏️ Turno de: " + jugador_actual)
    
    if st.session_state.modo == "Grupo":
        st.write(f"Ronda global: {st.session_state.ronda_total} / {st.session_state.max_rondas}")
        st.write(f"Turno actual del jugador: {st.session_state.turnos_del_jugador + 1} de 5")
    else:
        st.write(f"Modo Solitario - Muestras reconocidas: {st.session_state.ronda_total - 1}")

    roca = st.session_state.roca_actual
    
    # Imagen
    nombre_archivo = str(roca[col_img]).strip() + ".png"
    ruta = os.path.join("fotos", nombre_archivo)
    
    if os.path.exists(ruta):
        st.image(ruta, use_container_width=True)
    else:
        st.error(f"G no encuentra: {nombre_archivo}")

    # Formulario
    if not st.session_state.evaluado:
        with st.form("quiz"):
            nombre_u = st.text_input("Nombre del Mineral:")
            clas_u = st.selectbox("Clasificación:", ["Selecciona...", "Mena de Cobre (Cu)", "Mena de Hierro (Fe)", "Mena de Azufre (S)", "Ganga", "Mena de Oro (Au)", "Mena de Flúor (F)", "Mena de Titanio (Ti)", "Mena de Manganeso (Mn)"])
            tipo_u = st.selectbox("Tipo:", ["Selecciona...", "Carbonato", "Elemento Nativo", "Fosfato", "Haluro", "Óxido", "Silicato", "Sulfato", "Sulfuro"])
            dur_u = st.text_input("Dureza (Mohs):")
            
            if st.form_submit_button("Evaluar"):
                puntos = 0
                fb = []
                # Validaciones rápidas
                if nombre_u.strip().lower() == str(roca['Nombre']).lower():
                    puntos += 5
                    fb.append(f"✅ Nombre correcto (+5)")
                else: fb.append(f"❌ Era {roca['Nombre']}")
                
                if clas_u == str(roca['Clasificación (Mena/Ganga)']):
                    puntos += 3
                    fb.append(f"✅ Clasificación correcta (+3)")
                else: fb.append(f"❌ Era {roca['Clasificación (Mena/Ganga)']}")
                
                if tipo_u == str(roca['Tipo']):
                    puntos += 2
                    fb.append(f"✅ Tipo correcto (+2)")
                else: fb.append(f"❌ Era {roca['Tipo']}")

                if dur_u.strip() == str(roca['Dureza']):
                    puntos += 1
                    fb.append(f"✅ Dureza correcta (+1)")
                else: fb.append(f"❌ Era {roca['Dureza']}")
                
                st.session_state.puntajes[jugador_actual] += puntos
                st.session_state.puntos_ronda = puntos
                st.session_state.feedback = fb
                st.session_state.evaluado = True
                st.rerun()
    else:
        st.info(f"Puntos ganados: {st.session_state.puntos_ronda}")
        for msg in st.session_state.feedback:
            st.write(msg)
        
        if st.button("Siguiente Muestra ➡️"):
            st.session_state.evaluado = False
            st.session_state.ronda_total += 1
            st.session_state.turnos_del_jugador += 1
            st.session_state.roca_actual = df.sample(1).to_dict('records')[0]
            
            # Lógica de rotación (cada 5) y fin de juego
            if st.session_state.modo == "Grupo":
                if st.session_state.ronda_total > st.session_state.max_rondas:
                    st.session_state.finalizado = True
                    st.rerun()
                
                if st.session_state.turnos_del_jugador >= 5:
                    st.session_state.turnos_del_jugador = 0
                    st.session_state.idx_jugador_actual = (st.session_state.idx_jugador_actual + 1) % len(st.session_state.jugadores)
                    st.toast(f"¡Cambio de turno! Ahora le toca a {st.session_state.jugadores[st.session_state.idx_jugador_actual]}")
            
            st.rerun()

    # Botón de salida para Solitario
    if st.session_state.modo == "Solitario":
        if st.button("Terminar Ronda y ver Resultado"):
            st.session_state.finalizado = True
            st.rerun()

# --- PANTALLA DE RESULTADOS ---
if 'finalizado' in st.session_state:
    st.balloons()
    st.title("🏆 Resultados Finales")
    
    # Crear ranking
    ranking = sorted(st.session_state.puntajes.items(), key=lambda x: x[1], reverse=True)
    
    for i, (nombre, puntos) in enumerate(ranking):
        medalla = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "👤"
        st.subheader(f"{medalla} {nombre}: {puntos} puntos")
    
    if st.button("Volver al Menú Principal"):
        reiniciar_todo()
# Usa "uv run streamlit run appfnl.py" para iniciar el codigo!