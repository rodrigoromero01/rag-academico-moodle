#!/usr/bin/env python3
"""
Interfaz Streamlit - Con Modo Profesor
"""

import streamlit as st
from rag_engine import RAGEngine

st.set_page_config(
    page_title="Asistente Académico - Con Modo Profesor",
    page_icon="📚",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E75B6;
        text-align: center;
        margin-bottom: 1rem;
    }
    .source-box {
        background-color: #f0f8ff;
        border-left: 4px solid #2E75B6;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    .answer-box {
        background-color: #f9f9f9;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        line-height: 1.6;
    }
    .materia-badge {
        display: inline-block;
        background-color: #2E75B6;
        color: white;
        padding: 0.2rem 0.8rem;
        border-radius: 12px;
        font-size: 0.85rem;
        margin-right: 0.5rem;
    }
    .profesor-mode {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 4px;
    }
    .button-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_rag_engine():
    """Carga el motor RAG"""
    try:
        return RAGEngine()
    except Exception as e:
        st.error(f"❌ Error al cargar el motor RAG: {e}")
        st.info("Asegurate de haber ejecutado `python ingest.py` primero")
        st.stop()

# Header
st.markdown('<h1 class="main-header">📚 Asistente Académico</h1>', unsafe_allow_html=True)

# Cargar engine
engine = load_rag_engine()

# Obtener materias disponibles
materias_disponibles = ["Todas"] + engine.get_materias()

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuración")
    
    # MODO: Estudiante o Profesor
    modo = st.radio(
        "🎭 Modo:",
        options=["👨‍🎓 Estudiante", "👨‍🏫 Profesor"],
        help="Estudiante: responder consultas | Profesor: generar material"
    )
    
    is_profesor_mode = "Profesor" in modo
    
    st.markdown("---")
    
    # Selector de materia
    selected_materia = st.selectbox(
        "📖 Materia:",
        options=materias_disponibles,
        index=0,
        help="Filtrar contenido por materia específica"
    )
    
    st.markdown("---")
    
    # Instrucciones según modo
    if is_profesor_mode:
        st.header("👨‍🏫 Modo Profesor")
        st.markdown("""
        ### Generá material académico:
        
        Usá los botones para generar:
        - Exámenes multiple choice
        - Preguntas de desarrollo
        - Casos prácticos
        - Guías de estudio
        - Resúmenes
        
        El contenido se genera basándose en los PDFs de la materia seleccionada.
        """)
    else:
        st.header("👨‍🎓 Modo Estudiante")
        st.markdown("""
        ### Cómo usar:
        1. Seleccioná una materia (o "Todas")
        2. Escribí tu pregunta
        3. Presioná Enter
        
        ### Ejemplos:
        - ¿Cuáles son los factores de riesgo?
        - Explicame el concepto de...
        - ¿Qué dice el material sobre...?
        """)
    
    st.markdown("---")
    
    # Mostrar materias disponibles
    if len(materias_disponibles) > 1:
        st.subheader("📚 Materias cargadas:")
        for materia in materias_disponibles[1:]:
            st.markdown(f"• {materia}")
    
    st.markdown("---")
    st.caption("Versión 2.0 | Con Modo Profesor")

# Main content
st.markdown("---")

# Info sobre modo activo
if is_profesor_mode:
    st.markdown("""
    <div class="profesor-mode">
        <strong>🎓 MODO PROFESOR ACTIVO</strong><br>
        Generá material académico basado en los PDFs de la materia.
    </div>
    """, unsafe_allow_html=True)
    
    if selected_materia != "Todas":
        st.info(f"📖 Generando contenido para: **{selected_materia}**")

# MODO PROFESOR - Botones de generación
if is_profesor_mode:
    st.subheader("🎯 ¿Qué querés generar?")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📝 Examen Multiple Choice", use_container_width=True):
            st.session_state.profesor_action = "examen_mc"
        
        if st.button("✍️ Preguntas de Desarrollo", use_container_width=True):
            st.session_state.profesor_action = "preguntas_desarrollo"
        
        if st.button("🎯 Caso Práctico", use_container_width=True):
            st.session_state.profesor_action = "caso_practico"
    
    with col2:
        if st.button("📋 Guía de Estudio", use_container_width=True):
            st.session_state.profesor_action = "guia_estudio"
        
        if st.button("📊 Resumen del Tema", use_container_width=True):
            st.session_state.profesor_action = "resumen"
        
        if st.button("🎲 Preguntas de Autoevaluación", use_container_width=True):
            st.session_state.profesor_action = "autoevaluacion"
    
    # Procesar acción del profesor
    if "profesor_action" in st.session_state:
        action = st.session_state.profesor_action
        
        # Construir prompt según la acción
        prompts = {
            "examen_mc": f"""Generá un examen de opción múltiple para la materia {selected_materia}.

FORMATO REQUERIDO:
- 10 preguntas
- 4 opciones cada una (a, b, c, d)
- Indicar respuesta correcta
- Citar fuente (PDF y página)

El examen debe cubrir los temas principales del material disponible.""",

            "preguntas_desarrollo": f"""Generá 5 preguntas de desarrollo para evaluar comprensión profunda en {selected_materia}.

FORMATO REQUERIDO:
- Pregunta clara y específica
- Puntos asignados (sugeridos)
- Criterios de evaluación
- Referencias al material

Las preguntas deben requerir análisis, no solo memorización.""",

            "caso_practico": f"""Generá un caso clínico/práctico realista para {selected_materia}.

FORMATO REQUERIDO:
- Presentación del caso (contexto, datos)
- 3-5 preguntas sobre el caso
- Rúbrica de evaluación sugerida
- Referencias al material teórico

El caso debe integrar múltiples conceptos.""",

            "guia_estudio": f"""Generá una guía de estudio completa para {selected_materia}.

FORMATO REQUERIDO:
- Objetivos de aprendizaje
- Contenidos clave organizados por temas
- Tips de estudio
- Preguntas de autoevaluación
- Referencias al material (PDFs)
- Tiempo de estudio estimado

Debe ser práctica y orientada a preparar un examen.""",

            "resumen": f"""Generá un resumen ejecutivo de los temas principales en {selected_materia}.

FORMATO REQUERIDO:
- Conceptos fundamentales
- Clasificaciones/tipos
- Procedimientos clave
- Indicaciones/contraindicaciones (si aplica)
- Puntos importantes a recordar
- Referencias

Máximo 2 páginas de contenido.""",

            "autoevaluacion": f"""Generá 15 preguntas de autoevaluación tipo verdadero/falso y opción múltiple para {selected_materia}.

FORMATO REQUERIDO:
- Mix de V/F y múltiple choice
- Respuestas correctas al final
- Justificación breve de cada respuesta
- Referencias

Deben ayudar al estudiante a identificar qué temas necesita repasar."""
        }
        
        prompt = prompts.get(action, "")
        
        # Generar contenido
        with st.spinner("🎓 Generando material académico..."):
            try:
                result = engine.query(prompt, materia=selected_materia)
                
                # Mostrar resultado
                st.markdown("---")
                st.markdown(f'<div class="answer-box">{result["answer"]}</div>', 
                           unsafe_allow_html=True)
                
                # Mostrar fuentes
                if result["sources"]:
                    with st.expander("📄 Material utilizado", expanded=False):
                        for source in result["sources"]:
                            materia_badge = f'<span class="materia-badge">{source["materia"]}</span>'
                            st.markdown(f"""
                            <div class="source-box">
                                {materia_badge}
                                <strong>📁 {source['file']}</strong> - Página {source['page']}
                            </div>
                            """, unsafe_allow_html=True)
                
                # Botón para copiar
                st.text_area(
                    "📋 Contenido generado (copiá desde acá):",
                    value=result["answer"],
                    height=300
                )
                
            except Exception as e:
                st.error(f"❌ Error: {e}")
        
        # Limpiar acción
        del st.session_state.profesor_action

else:
    # MODO ESTUDIANTE - Chat normal
    st.markdown("---")
    
    # Info sobre filtro activo
    if selected_materia != "Todas":
        st.info(f"🔍 Buscando solo en: **{selected_materia}**")
    
    # Historial de chat
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Mostrar historial
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and "sources" in message:
                with st.expander("📄 Ver fuentes"):
                    for source in message["sources"]:
                        materia_badge = f'<span class="materia-badge">{source["materia"]}</span>'
                        st.markdown(f"""
                        <div class="source-box">
                            {materia_badge}
                            <strong>📁 {source['file']}</strong> - Página {source['page']}<br>
                            <em style="color: #666;">{source['content']}</em>
                        </div>
                        """, unsafe_allow_html=True)
    
    # Input del usuario
    if prompt := st.chat_input("Escribí tu pregunta aquí..."):
        # Agregar mensaje del usuario
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generar respuesta
        with st.chat_message("assistant"):
            with st.spinner("🤔 Buscando en el material..."):
                try:
                    # Consultar al RAG con filtro de materia
                    result = engine.query(prompt, materia=selected_materia)
                    
                    # Mostrar respuesta
                    st.markdown(f'<div class="answer-box">{result["answer"]}</div>', 
                               unsafe_allow_html=True)
                    
                    # Mostrar fuentes
                    if result["sources"]:
                        with st.expander("📄 Ver fuentes", expanded=False):
                            for source in result["sources"]:
                                materia_badge = f'<span class="materia-badge">{source["materia"]}</span>'
                                st.markdown(f"""
                                <div class="source-box">
                                    {materia_badge}
                                    <strong>📁 {source['file']}</strong> - Página {source['page']}<br>
                                    <em style="color: #666;">{source['content']}</em>
                                </div>
                                """, unsafe_allow_html=True)
                    else:
                        st.warning("No se encontraron fuentes específicas para esta respuesta.")
                    
                    # Guardar en historial
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["answer"],
                        "sources": result["sources"]
                    })
                    
                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    st.info("Si el error persiste, verificá que Ollama esté corriendo: `ollama serve`")

# Botones de acción (sidebar)
with st.sidebar:
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗑️ Limpiar", use_container_width=True):
            st.session_state.messages = []
            if "profesor_action" in st.session_state:
                del st.session_state.profesor_action
            st.rerun()
    
    with col2:
        if st.button("🔄 Recargar", use_container_width=True):
            st.cache_resource.clear()
            st.rerun()

# Footer
st.markdown("---")
if is_profesor_mode:
    st.caption("💡 Tip: El contenido generado se basa en los PDFs. Revisalo antes de entregarlo a los alumnos.")
else:
    st.caption("💡 Tip: Cambiá el filtro de materia en cualquier momento para refinar tus búsquedas")
