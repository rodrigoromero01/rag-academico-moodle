# 📚 RAG Académico v2 - Con Scraper Moodle

Sistema inteligente de búsqueda en material académico con descarga automática desde Moodle.

**Características:**
- ✅ Descarga automática de PDFs desde campus Moodle
- ✅ Organización por materia
- ✅ Filtros de búsqueda por materia
- ✅ 100% local, privado y gratuito

---

## 🚀 Instalación (primera vez)

### 1. Instalar Ollama

**Windows**: https://ollama.ai/download  
**Linux**: `curl -fsSL https://ollama.ai/install.sh | sh`

Luego descargar el modelo:
```bash
ollama pull llama3.2:3b
```

### 2. Instalar Python (si no está)

Python 3.10+: https://www.python.org/downloads/

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuración

### 1. Crear archivo `.env`

```bash
cp .env.example .env
```

### 2. Editar `.env` con credenciales de Silvia

```bash
MOODLE_URL=https://campus.universidad.edu.ar
MOODLE_USERNAME=silvia@universidad.edu.ar
MOODLE_PASSWORD=su_password
```

**IMPORTANTE:** El archivo `.env` NO se sube a GitHub (está en .gitignore)

---

## 📥 Uso: Descarga automática

### Paso 1: Descargar PDFs del campus

```bash
python scraper.py
```

**Qué hace:**
1. Se conecta al campus Moodle
2. Login con credenciales de `.env`
3. Busca todas las materias de Silvia
4. Descarga todos los PDFs
5. Los organiza en carpetas por materia

**Resultado:**
```
data/pdfs/
├── Salud_Ambiental/
│   ├── Tema1_Introduccion.pdf
│   ├── Tema2_Factores_Riesgo.pdf
│   └── ...
├── Seguridad_Laboral/
│   ├── Normativa.pdf
│   └── ...
└── Higiene_Industrial/
    └── ...
```

**Tiempo:** 2-5 minutos dependiendo de cuántos PDFs haya.

---

### Paso 2: Procesar los PDFs

```bash
python ingest.py
```

**Qué hace:**
1. Lee todos los PDFs descargados
2. Los divide en chunks
3. Genera embeddings
4. Crea base de datos vectorial en `data/chroma_db/`

**Tiempo:** 5-15 minutos.

---

### Paso 3: Ejecutar la aplicación

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
./run.sh
```

Se abre automáticamente en el navegador.

---

## 💬 Cómo lo usa Silvia

### Interfaz:

```
┌──────────────────────────────────────────┐
│        📚 Asistente Académico            │
├──────────────────────────────────────────┤
│                                          │
│  📖 Filtrar por materia: [▼ Todas    ]  │
│                          ├─ Salud Ambiental
│                          ├─ Seguridad Laboral
│                          └─ Higiene Industrial
│                                          │
│  💬 Pregunta:                           │
│  ¿Cuáles son los factores de riesgo    │
│  en el trabajo?                         │
│                                          │
│  [Enviar]                               │
│                                          │
└──────────────────────────────────────────┘
```

### Ejemplo de respuesta:

```
🤖 Asistente:

Los principales factores de riesgo laboral son:

1. **Físicos**: Ruido, vibraciones, temperatura...
2. **Químicos**: Exposición a sustancias tóxicas...
3. **Biológicos**: Virus, bacterias, hongos...
4. **Ergonómicos**: Posturas incorrectas...
5. **Psicosociales**: Estrés laboral...

📄 Ver fuentes ▼
  [Seguridad Laboral] Normativa.pdf - Pág 12
  [Higiene Industrial] Riesgos_Ocupacionales.pdf - Pág 45
```

---

## 🔄 Actualizar material

Cuando Silvia tenga PDFs nuevos en Moodle:

```bash
# 1. Descargar nuevos PDFs
python scraper.py

# 2. Re-procesar (solo los nuevos)
python ingest.py

# 3. Listo, ya están disponibles
```

---

## 📂 Estructura del proyecto

```
rag-academico-silvia-v2/
├── scraper.py          # Descarga PDFs de Moodle
├── ingest.py           # Procesa PDFs
├── rag_engine.py       # Motor RAG con filtros
├── app.py              # Interfaz Streamlit
├── requirements.txt    # Dependencias
├── .env                # Credenciales (no subir a GitHub)
├── run.bat / run.sh    # Ejecutar app
└── data/
    ├── pdfs/           # PDFs organizados por materia
    └── chroma_db/      # Base vectorial
```

---

## 🔐 Seguridad

- ✅ Credenciales en `.env` (nunca en el código)
- ✅ `.env` está en `.gitignore` (no se sube a GitHub)
- ✅ Todo es local (nada sube a internet)

---

## 🐛 Solución de problemas

### Error: "Login falló"
→ Verificá usuario/contraseña en `.env`

### Error: "No se encontraron materias"
→ El campus puede tener un diseño diferente. Avisame y ajusto el scraper.

### Error: "Ollama no está corriendo"
→ Ejecutá: `ollama serve`

### La app va muy lenta
→ Usá modelo más chico: `ollama pull llama3.2:1b`  
→ Editá `rag_engine.py`, línea 47: `model="llama3.2:1b"`

---

## 🎯 Features adicionales (opcionales)

Si querés expandir el proyecto:

- [ ] **Sync automático**: Script que corre cada semana y descarga PDFs nuevos
- [ ] **Exportar conversaciones**: Guardar chats como PDF
- [ ] **Resúmenes automáticos**: Generar resumen de cada PDF
- [ ] **Modo estudio**: Generar preguntas de autoevaluación
- [ ] **Deploy en la nube**: Subir a Streamlit Cloud (gratis)

---

## 📊 Ventajas de esta versión

| Característica | v1 (manual) | v2 (con scraper) |
|---------------|-------------|------------------|
| Descarga PDFs | Manual | Automática |
| Organización | Manual | Por materia |
| Actualización | Re-copiar todo | `python scraper.py` |
| Filtros | No | Sí (por materia) |
| Complejidad usuario | Baja | Media |

---

## 💡 Para tu CV

Este proyecto es **mucho más completo** que el v1:

```
RAG Académico con Scraper Moodle — Sistema de Búsqueda Inteligente
→ Código: github.com/tu-usuario/rag-academico-moodle
• Sistema RAG con descarga automática de material desde Moodle
• Web scraping con Selenium, procesamiento con LangChain
• Organización automática por materia y filtros de búsqueda
• Interfaz Streamlit con UX optimizada para usuarios no técnicos
• Stack: Python · Selenium · LangChain · ChromaDB · Streamlit · Ollama
```

---

**Versión 2.0** | Desarrollado por Rodrigo Romero
