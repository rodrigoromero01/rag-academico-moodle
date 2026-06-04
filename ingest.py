#!/usr/bin/env python3
"""
Script de ingestión de PDFs - Versión mejorada con soporte para materias
"""

import os
import sys
from pathlib import Path
from typing import List, Dict

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Configuración
PDF_DIR = "data/pdfs"
CHROMA_DIR = "data/chroma_db"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

def get_materias() -> List[str]:
    """Obtiene lista de carpetas de materias"""
    pdf_path = Path(PDF_DIR)
    
    if not pdf_path.exists():
        return []
    
    materias = [
        d.name for d in pdf_path.iterdir() 
        if d.is_dir() and not d.name.startswith('.')
    ]
    
    return sorted(materias)

def load_pdfs_by_materia() -> Dict[str, List]:
    """Carga PDFs organizados por materia"""
    print(f"\n📂 Buscando PDFs en {PDF_DIR}/...")
    
    materias = get_materias()
    
    if not materias:
        # Si no hay carpetas, buscar PDFs directamente
        print("   No se encontraron carpetas de materias")
        print("   Buscando PDFs en la raíz...")
        return load_pdfs_flat()
    
    print(f"✅ Encontradas {len(materias)} materias:")
    for materia in materias:
        print(f"   - {materia}")
    
    all_documents = []
    materia_count = {}
    
    for materia in materias:
        materia_path = Path(PDF_DIR) / materia
        pdf_files = list(materia_path.glob("*.pdf"))
        
        if not pdf_files:
            print(f"\n⚠️  {materia}: sin PDFs")
            continue
        
        print(f"\n📚 {materia}: {len(pdf_files)} PDFs")
        materia_docs = []
        
        for pdf_file in pdf_files:
            print(f"   📄 {pdf_file.name}...", end=" ")
            try:
                loader = PyPDFLoader(str(pdf_file))
                docs = loader.load()
                
                # Agregar metadata de materia
                for doc in docs:
                    doc.metadata["materia"] = materia
                    doc.metadata["source_file"] = pdf_file.name
                
                materia_docs.extend(docs)
                all_documents.extend(docs)
                print(f"✓ {len(docs)} páginas")
                
            except Exception as e:
                print(f"✗ Error: {e}")
                continue
        
        materia_count[materia] = len(materia_docs)
    
    print(f"\n📊 Resumen:")
    for materia, count in materia_count.items():
        print(f"   {materia}: {count} páginas")
    
    print(f"\n✅ Total: {len(all_documents)} páginas de {len(materias)} materias")
    
    return all_documents

def load_pdfs_flat() -> List:
    """Carga PDFs sin organización por materia"""
    pdf_files = list(Path(PDF_DIR).glob("*.pdf"))
    
    if not pdf_files:
        print(f"❌ No se encontraron PDFs en {PDF_DIR}/")
        print(f"   Ejecutá primero: python scraper.py")
        sys.exit(1)
    
    print(f"✅ Encontrados {len(pdf_files)} PDFs")
    
    documents = []
    for pdf_file in pdf_files:
        print(f"   📄 {pdf_file.name}...", end=" ")
        try:
            loader = PyPDFLoader(str(pdf_file))
            docs = loader.load()
            
            for doc in docs:
                doc.metadata["source_file"] = pdf_file.name
                doc.metadata["materia"] = "Sin categoría"
            
            documents.extend(docs)
            print(f"✓ {len(docs)} páginas")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            continue
    
    print(f"\n✅ Total: {len(documents)} páginas")
    return documents

def split_documents(documents: List) -> List:
    """Divide documentos en chunks"""
    print(f"\n✂️  Dividiendo {len(documents)} páginas en chunks...")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    print(f"✅ {len(chunks)} chunks creados")
    
    return chunks

def create_vectorstore(chunks: List, persist_directory: str):
    """Crea la base vectorial"""
    print(f"\n🧮 Creando embeddings y base vectorial...")
    print(f"   Esto puede tardar varios minutos...")
    
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={'device': 'cpu'}
    )
    
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    
    print(f"✅ Base vectorial creada en {persist_directory}")
    print(f"   Total de vectores: {vectorstore._collection.count()}")
    
    return vectorstore

def main():
    print("=" * 60)
    print("INGESTIÓN DE PDFs - Procesamiento por materia")
    print("=" * 60)
    
    # Verificar carpeta
    if not os.path.exists(PDF_DIR):
        os.makedirs(PDF_DIR)
        print(f"\n📁 Creada carpeta {PDF_DIR}/")
        print(f"\nPara descargar PDFs automáticamente:")
        print(f"  1. Configurá .env con credenciales")
        print(f"  2. Ejecutá: python scraper.py")
        sys.exit(0)
    
    # Cargar PDFs
    documents = load_pdfs_by_materia()
    
    if not documents:
        print("\n❌ No se encontraron PDFs para procesar")
        sys.exit(1)
    
    # Dividir en chunks
    chunks = split_documents(documents)
    
    # Crear vectorstore
    vectorstore = create_vectorstore(chunks, CHROMA_DIR)
    
    print("\n" + "=" * 60)
    print("✅ PROCESO COMPLETADO")
    print("=" * 60)
    print(f"\nLa base de datos está lista.")
    print(f"Materias incluidas: {len(get_materias())}")
    print(f"\nPróximo paso: ejecutá la aplicación")
    print(f"  Windows: doble click en run.bat")
    print(f"  Linux/Mac: ./run.sh")
    print()

if __name__ == "__main__":
    main()
