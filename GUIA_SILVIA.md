# 📖 Guía para Silvia - Asistente Académico

## 🎯 ¿Qué es esto?

Un chatbot que responde preguntas sobre tus materias. Le preguntás como si fuera Google, pero busca **solo en tus PDFs del campus**.

---

## 🚀 Primera vez (solo hacerlo una vez)

### Paso 1: Instalar Ollama

1. Descargá desde: https://ollama.ai/download
2. Instalá normalmente (siguiente, siguiente, siguiente)
3. Abrí una terminal (Win+R → escribí `cmd` → Enter)
4. Escribí: `ollama pull llama3.2:3b`
5. Esperá 10 minutos (descarga 2GB)

✅ **Listo, nunca más tenés que tocar Ollama**

---

### Paso 2: Configurar credenciales

1. Abrí la carpeta del proyecto
2. Buscá el archivo `.env.example`
3. Renombralo a `.env` (sacale el ".example")
4. Abrilo con Bloc de notas
5. Completá con tus datos del campus:

```
MOODLE_URL=https://campus.tuuniversidad.edu.ar
MOODLE_USERNAME=tu_usuario
MOODLE_PASSWORD=tu_contraseña
```

6. Guardá y cerrá

✅ **Listo, esto tampoco lo vas a tocar más**

---

## 📥 Descargar material del campus

### Primera vez:

1. Abrí terminal en la carpeta del proyecto
2. Escribí: `python scraper.py`
3. Esperá 5-10 minutos
4. Se descargan TODOS los PDFs de todas tus materias

### Cuando haya material nuevo:

1. Ejecutá de nuevo: `python scraper.py`
2. Solo descarga los que no están

---

## 🔄 Procesar los PDFs

**Solo después de descargar PDFs**, ejecutá:

```
python ingest.py
```

Esperá 5-15 minutos. Esto crea la "base de datos" para que el chatbot funcione.

---

## 💬 Usar el asistente

### Windows:
Doble click en `run.bat`

### Mac/Linux:
Terminal → `./run.sh`

Se abre el navegador automáticamente.

---

## 📱 Cómo hacer preguntas

### 1. Elegí materia (o "Todas")

```
📖 Filtrar por materia: [▼ Salud Ambiental]
```

### 2. Escribí tu pregunta

Ejemplos:
- "¿Cuáles son los factores de riesgo químicos?"
- "Explicame el concepto de ergonomía"
- "Resumime el tema de contaminación del agua"
- "¿Qué dice el material sobre ISO 45001?"

### 3. Presioná Enter

El asistente busca en tus PDFs y responde.

### 4. Ver las fuentes

Hacé click en "📄 Ver fuentes" para saber de qué archivo sacó la info.

---

## ❓ Preguntas frecuentes

**P: ¿Necesito internet?**  
R: Solo para la instalación inicial. Después funciona sin internet.

**P: ¿Cuánto cuesta?**  
R: $0, todo es gratis.

**P: ¿Mis datos están seguros?**  
R: Sí, todo es local. Nada sale de tu compu.

**P: ¿Puedo cambiar de materia en medio de una conversación?**  
R: Sí, cambiá el filtro cuando quieras.

**P: ¿Cómo cierro la aplicación?**  
R: Cerrá el navegador y la terminal.

**P: Subieron PDFs nuevos al campus, ¿qué hago?**  
R: 
1. `python scraper.py` (descarga los nuevos)
2. `python ingest.py` (los procesa)
3. Listo

---

## 🆘 Ayuda

Si algo no funciona, contactá a Rodrigo.

---

**¡A estudiar!** 📚
