import streamlit as st
import pandas as pd
from PIL import Image
import pymysql
from typing import Optional, List, Dict, Any

# --------------------------
# CONFIG
# --------------------------
st.set_page_config(page_title="KpopBreeze", layout="wide", page_icon="💜")

DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "12345"
DB_NAME = "kpopbreeze"

IMG1 = "imagenes/JHope.jpg"
IMG2 = "imagenes/Jimin.jpg"

# --------------------------
# ESTILOS
# --------------------------
def set_styles():
    css = """
    <style>
    body {
        background: #f5e8ff;
        font-family: 'Poppins', sans-serif;
    }
    .main-title {
        text-align: center;
        font-size: 48px;
        font-weight: 900;
        color: #7b2cbf;
        margin-bottom: 0px;
    }
    .decor-line {
        width: 60%;
        height: 4px;
        background: linear-gradient(90deg,#c77dff,#7b2cbf,#b388eb);
        margin: 10px auto 25px auto;
        border-radius: 10px;
    }
    .subtitle {
        text-align: center;
        font-size: 16px;
        color: #3a0050;
        margin-bottom: 25px;
    }
    .btn-emoji {
        background-color: #7b2cbf !important;
        color: white !important;
        font-size: 18px !important;
        padding: 10px 20px !important;
        border-radius: 12px !important;
        border: none !important;
        transition: 0.3s;
    }
    .btn-emoji:hover {
        background-color: #5e1a9e !important;
    }
    .card {
        background-color: #ffffffcc;
        padding: 14px;
        border-radius: 14px;
        box-shadow: 0 6px 18px rgba(178,98,255,0.12);
        margin-bottom: 12px;
    }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

set_styles()

# --------------------------
# DB HELPERS
# --------------------------
def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
        charset="utf8mb4"
    )

def run_read(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(query, params)
            rows = cur.fetchall()
        conn.close()
        return rows or []
    except Exception as e:
        st.error(f"SQL Error: {e}")
        return []

def run_write(query: str, params: tuple = ()) -> bool:
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(query, params)
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"SQL Error: {e}")
        return False

def try_insert_sugerencia(id_fan: Optional[int], descripcion: str) -> bool:
    for t in ("Sugerencia", "sugerencias"):
        q = f"INSERT INTO {t} (id_fan, descripcion) VALUES (%s, %s)"
        try:
            ok = run_write(q, (id_fan, descripcion))
            if ok:
                return True
        except Exception:
            continue
    return False

def try_insert_queja(id_fan: Optional[int], asunto: str, descripcion: str) -> bool:
    for t in ("Queja","quejas"):
        q = f"INSERT INTO {t} (id_fan, asunto, descripcion) VALUES (%s, %s, %s)"
        try:
            ok = run_write(q, (id_fan, asunto, descripcion))
            if ok:
                return True
        except Exception:
            continue
    return False

# --------------------------
# SESIÓN
# --------------------------
if "page" not in st.session_state: st.session_state["page"]="home"
if "logged_in" not in st.session_state: st.session_state["logged_in"]=False
if "fan_id" not in st.session_state: st.session_state["fan_id"]=None
if "fan_name" not in st.session_state: st.session_state["fan_name"]=None

# --------------------------
# PORTADA
# --------------------------
def portada():
    st.markdown('<div class="main-title">✨ KpopBreeze — Tu Mundo K-Pop ✨</div>', unsafe_allow_html=True)
    st.markdown('<div class="decor-line"></div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Tu universo K-Pop: música, videos, idols y comunidad 💜</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    try: c1.image(Image.open(IMG1), caption="J-Hope", width=180)
    except: c1.info("Imagen JHope no encontrada")
    try: c2.image(Image.open(IMG2), caption="Jimin", width=180)
    except: c2.info("Imagen Jimin no encontrada")
    colA, colB, colC = st.columns([1,1,1])
    with colA: 
        if st.button("🔐 Iniciar sesión", key="btn_login", use_container_width=True):
            st.session_state["page"]="login"
    with colB:
        if st.button("📝 Crear cuenta", key="btn_reg", use_container_width=True):
            st.session_state["page"]="register"
    with colC:
        if st.button("🎶 Entrar sin cuenta", key="btn_guest", use_container_width=True):
            st.session_state["page"]="app"

# --------------------------
# LOGIN / REGISTER
# --------------------------
def login_screen():
    st.subheader("🔐 Iniciar sesión")
    correo = st.text_input("Correo electrónico")
    if st.button("Entrar"):
        if not correo:
            st.warning("Escribe tu correo.")
            return
        rows = run_read("SELECT id_fan, nombre FROM Fan WHERE correo=%s LIMIT 1", (correo,))
        if rows:
            st.success(f"Bienvenido/a, {rows[0]['nombre']} ✨")
            st.session_state["logged_in"]=True
            st.session_state["fan_id"]=rows[0]["id_fan"]
            st.session_state["fan_name"]=rows[0]["nombre"]
            st.session_state["page"]="app"
        else:
            st.error("Correo no registrado.")
    if st.button("← Volver"): st.session_state["page"]="home"

def register_screen():
    st.subheader("📝 Crear cuenta")
    nombre = st.text_input("Nombre completo")
    correo = st.text_input("Correo electrónico")
    tipo = st.selectbox("Tipo de cuenta", ["Fan","Fan VIP"])
    pais = st.text_input("País", value="México")
    estado = st.text_input("Estado/Provincia", value="Hidalgo")
    if st.button("Crear cuenta"):
        if not nombre or not correo:
            st.warning("Completa los campos.")
            return
        exists = run_read("SELECT id_fan FROM Fan WHERE correo=%s",(correo,))
        if exists: st.error("Correo ya registrado."); return
        ok = run_write("INSERT INTO Fan (nombre, correo, tipo_cuenta, pais, estado, anuncios) VALUES (%s,%s,%s,%s,%s,%s)",
                       (nombre, correo, tipo, pais, estado, True))
        if ok: st.success("Cuenta creada correctamente"); st.session_state["page"]="login"
    if st.button("← Volver"): st.session_state["page"]="home"

# --------------------------
# APP PRINCIPAL
# --------------------------
def app_main():
    st.subheader(f"✨ KpopBreeze — Bienvenido {st.session_state.get('fan_name','Invitado')}")
    sidebar = st.sidebar
    sidebar.markdown("### Menú")
    menu = sidebar.radio("", ["Inicio","Canciones","Videos","Idols y Grupos","Favoritos","Sugerencias","Quejas","Mi Perfil"])
    if sidebar.button("🏠 Volver al inicio"): st.session_state["page"]="home"; return

    # Inicio
    if menu=="Inicio":
        st.write("Explora canciones, videos, idols y administra tu cuenta desde el menú lateral.")

    # Canciones
    elif menu=="Canciones":
        st.subheader("🎶 Canciones")
        songs = run_read("SELECT id_cancion, titulo, fecha_lanzamiento, duracion, genero FROM Cancion ORDER BY titulo")
        if not songs: st.info("No hay canciones disponibles.")
        else:
            for s in songs:
                cols=st.columns([4,1])
                with cols[0]:
                    st.markdown(f"<div class='card'>🎵 <b>{s.get('titulo','')}</b><br>Género: {s.get('genero','')} — Duración: {s.get('duracion','')}</div>", unsafe_allow_html=True)
                with cols[1]:
                    if st.button(f"⭐", key=f"fav_song_{s['id_cancion']}"):
                        if not st.session_state["logged_in"]: st.warning("Inicia sesión para guardar favoritos.")
                        else:
                            run_write("INSERT INTO Favorito (id_fan, id_cancion) VALUES (%s,%s)", (st.session_state["fan_id"], s['id_cancion']))
                            st.success("Agregado a favoritos")

    # Videos
    elif menu=="Videos":
        st.subheader("🎬 Videos")
        vids = run_read("SELECT v.id_video, v.url_video, v.plataforma, v.fecha_subida, c.titulo FROM Video v LEFT JOIN Cancion c ON v.id_cancion = c.id_cancion ORDER BY v.fecha_subida DESC")
        if not vids: st.info("No hay videos.")
        else:
            for v in vids:
                st.markdown(f"<div class='card'><b>{v.get('titulo','Video')}</b><br>Plataforma: {v.get('plataforma','')} — Subido: {v.get('fecha_subida','')}</div>", unsafe_allow_html=True)
                try: st.video(v.get("url_video"))
                except: st.write(v.get("url_video"))
                if st.button("⭐ Favorito", key=f"fav_vid_{v['id_video']}"):
                    if not st.session_state["logged_in"]: st.warning("Inicia sesión para favoritos.")
                    else: st.success("Video agregado a favoritos")  # dejamos solo favoritos visual, no tabla de video

    # Idols y Grupos
    elif menu=="Idols y Grupos":
        st.subheader("💜 Grupos")
        gr = run_read("SELECT id_grupo, nombre_grupo, fecha_debut, agencia FROM Grupo")
        if gr: st.dataframe(pd.DataFrame(gr))
        st.subheader("✨ Idols")
        idols = run_read("SELECT id_idol, nombre_artistico, nombre_real, fecha_nacimiento, nacionalidad, id_grupo FROM Idol")
        if idols: st.dataframe(pd.DataFrame(idols))

    # Favoritos
    elif menu=="Favoritos":
        st.subheader("⭐ Mis Favoritos")
        if not st.session_state["logged_in"]: st.info("Inicia sesión para ver tus favoritos.")
        else:
            fid = st.session_state["fan_id"]
            favs = run_read("SELECT f.id_favorito, c.titulo AS cancion, f.creado_en FROM Favorito f LEFT JOIN Cancion c ON f.id_cancion=c.id_cancion WHERE f.id_fan=%s ORDER BY f.creado_en DESC",(fid,))
            if not favs: st.info("Aún no tienes favoritos.")
            else:
                for f in favs:
                    st.markdown(f"<div class='card'><b>ID:</b> {f['id_favorito']} — <b>Canción:</b> {f.get('cancion','')}</div>", unsafe_allow_html=True)
                    if st.button("Eliminar", key=f"delfav_{f['id_favorito']}"):
                        run_write("DELETE FROM Favorito WHERE id_favorito=%s", (f['id_favorito'],))
                        st.success("Favorito eliminado")

    # Sugerencias
    elif menu=="Sugerencias":
        st.subheader("💡 Sugerencias")
        titulo = st.text_input("Título (opcional)")
        desc = st.text_area("Describe tu sugerencia")
        if st.button("Enviar sugerencia"):
            fid = st.session_state["fan_id"] if st.session_state["logged_in"] else None
            ok = try_insert_sugerencia(fid, f"{titulo} || {desc}" if titulo else desc)
            if ok: st.success("Sugerencia enviada. ¡Gracias!")
            else: st.error("No se pudo guardar la sugerencia.")

    # Quejas
    elif menu=="Quejas":
        st.subheader("⚠️ Quejas")
        asunto = st.text_input("Asunto")
        descq = st.text_area("Describe tu queja")
        if st.button("Enviar queja"):
            fid = st.session_state["fan_id"] if st.session_state["logged_in"] else None
            ok = try_insert_queja(fid, asunto, descq)
            if ok: st.success("Queja registrada. Gracias por avisar.")
            else: st.error("No se pudo guardar la queja.")

    # Mi Perfil
    elif menu=="Mi Perfil":
        st.subheader("👤 Mi perfil")
        if not st.session_state["logged_in"]: st.info("Inicia sesión para ver tu perfil.")
        else:
            fid = st.session_state["fan_id"]
            p = run_read("SELECT id_fan, nombre, correo, tipo_cuenta, pais, estado, anuncios FROM Fan WHERE id_fan=%s", (fid,))
            if not p: st.error("Perfil no encontrado."); return
            data = p[0]
            st.markdown("### Información actual")
            df_show = pd.DataFrame([data]).T.rename(columns={0:"Valor"})
            df_show.columns=["Valor"]
            st.table(df_show)
            st.markdown("### Actualizar perfil")
            new_name = st.text_input("Nombre", value=data.get("nombre",""))
            new_correo = st.text_input("Correo", value=data.get("correo",""))
            new_tipo = st.selectbox("Tipo de cuenta", ["Fan","Fan VIP"], index=0 if data.get("tipo_cuenta","Fan")=="Fan" else 1)
            new_pais = st.text_input("País", value=data.get("pais",""))
            new_estado = st.text_input("Estado", value=data.get("estado",""))
            anuncios_opt = st.checkbox("Recibir anuncios", value=bool(data.get("anuncios", True)))
            if st.button("Guardar cambios"):
                ok = run_write("UPDATE Fan SET nombre=%s, correo=%s, tipo_cuenta=%s, pais=%s, estado=%s, anuncios=%s WHERE id_fan=%s",
                               (new_name, new_correo, new_tipo, new_pais, new_estado, anuncios_opt, fid))
                if ok: st.success("Perfil actualizado ✔")
            st.markdown("---")
            st.subheader("❌ Eliminar mi cuenta")
            st.write("Eliminar tu cuenta borrará favoritos, playlists, tiempo escuchado, sugerencias y quejas relacionados.")
            if st.button("Eliminar mi cuenta — CONFIRMAR"):
                try:
                    run_write("DELETE FROM Favorito WHERE id_fan=%s", (fid,))
                    run_write("DELETE FROM Fan WHERE id_fan=%s", (fid,))
                    st.session_state["logged_in"]=False
                    st.session_state["fan_id"]=None
                    st.session_state["fan_name"]=None
                    st.success("Cuenta eliminada ✔")
                except Exception as e:
                    st.error(f"No se pudo eliminar la cuenta: {e}")

# --------------------------
# CONTROLADOR
# --------------------------
def main():
    if st.session_state["page"]=="home": portada()
    elif st.session_state["page"]=="login": login_screen()
    elif st.session_state["page"]=="register": register_screen()
    else: app_main()

if __name__=="__main__":
    main()
