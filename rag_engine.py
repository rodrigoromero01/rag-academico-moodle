#!/usr/bin/env python3
"""
Motor RAG - Con soporte para filtros por materia
"""

import os
from typing import List, Dict, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import Ollama
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate

class RAGEngine:
    """Motor de Retrieval-Augmented Generation con filtros"""
    
    def __init__(self, chroma_dir: str = "data/chroma_db"):
        self.chroma_dir = chroma_dir
        self.vectorstore = None
        self.llm = None
        
        if not os.path.exists(chroma_dir):
            raise FileNotFoundError(
                f"No se encontró la base de datos en {chroma_dir}.\n"
                f"Ejecutá primero: python ingest.py"
            )
        
        self._load_vectorstore()
        self._setup_llm()
    
    def _load_vectorstore(self):
        """Carga la base vectorial"""
        print("📚 Cargando base de datos vectorial...")
        
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        
        self.vectorstore = Chroma(
            persist_directory=self.chroma_dir,
            embedding_function=embeddings
        )
        
        print(f"✅ Base cargada: {self.vectorstore._collection.count()} documentos")
    
    def _setup_llm(self):
        """Configura el LLM"""
        print("🤖 Configurando LLM local (Ollama)...")
        
        self.llm = Ollama(
            model="llama3.2:3b",
            temperature=0.3,
        )
        
        print("✅ LLM listo")
    
    def get_materias(self) -> List[str]:
        """Obtiene lista de materias disponibles"""
        # Obtener metadata de todos los documentos
        results = self.vectorstore.get()
        
        materias = set()
        if results and 'metadatas' in results:
            for metadata in results['metadatas']:
                if metadata and 'materia' in metadata:
                    materias.add(metadata['materia'])
        
        return sorted(list(materias))
    
    def query(self, question: str, materia: Optional[str] = None) -> Dict:
        """
        Realiza una consulta al RAG
        
        Args:
            question: Pregunta del usuario
            materia: Materia específica (None = buscar en todas)
        
        Returns:
            Dict con 'answer', 'sources' y 'materia_filtro'
        """
        print(f"\n🔍 Buscando: {question}")
        if materia and materia != "Todas":
            print(f"   📚 Filtrado por: {materia}")
        
        # Configurar retriever con filtro opcional
        search_kwargs = {"k": 4}
        
        if materia and materia != "Todas":
            search_kwargs["filter"] = {"materia": materia}
        
        retriever = self.vectorstore.as_retriever(
            search_kwargs=search_kwargs
        )
        
        # Prompt en español
        prompt_template = """Sos un asistente académico experto en responder preguntas sobre material de estudio.

Usá el siguiente contexto para responder la pregunta de manera clara y detallada.
Si no encontrás la respuesta en el contexto, decí que no tenés suficiente información.

Contexto:
{context}

Pregunta: {question}

Respuesta detallada en español:"""

        PROMPT = PromptTemplate(
            template=prompt_template,
            input_variables=["context", "question"]
        )
        
        # Crear cadena QA
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": PROMPT}
        )
        
        # Ejecutar query
        result = qa_chain({"query": question})
        
        # Extraer fuentes
        sources = []
        seen_sources = set()
        
        for doc in result.get("source_documents", []):
            source_file = doc.metadata.get("source_file", "Desconocido")
            source_materia = doc.metadata.get("materia", "Sin categoría")
            page = doc.metadata.get("page", 0)
            source_key = f"{source_file}_p{page}"
            
            if source_key not in seen_sources:
                sources.append({
                    "file": source_file,
                    "materia": source_materia,
                    "page": page + 1,
                    "content": doc.page_content[:200] + "..."
                })
                seen_sources.add(source_key)
        
        return {
            "answer": result["result"],
            "sources": sources,
            "materia_filtro": materia if materia else "Todas"
        }
    
    def search_similar(self, query: str, materia: Optional[str] = None, k: int = 5) -> List[Dict]:
        """Busca documentos similares sin generar respuesta"""
        search_kwargs = {"k": k}
        
        if materia and materia != "Todas":
            search_kwargs["filter"] = {"materia": materia}
        
        docs = self.vectorstore.similarity_search(query, **search_kwargs)
        
        results = []
        for doc in docs:
            results.append({
                "file": doc.metadata.get("source_file", "Desconocido"),
                "materia": doc.metadata.get("materia", "Sin categoría"),
                "page": doc.metadata.get("page", 0) + 1,
                "content": doc.page_content
            })
        
        return results
