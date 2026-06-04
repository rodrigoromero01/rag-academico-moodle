#!/usr/bin/env python3
"""
Scraper de Moodle UNER - Versión inteligente
Explora recursivamente cursos y descarga todos los PDFs/PPTXs
"""

import os
import time
import re
from pathlib import Path
from typing import List, Dict, Set
from dotenv import load_dotenv

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

load_dotenv()

class MoodleScraperUNER:
    """Scraper inteligente para Moodle UNER"""
    
    def __init__(self):
        self.moodle_url = os.getenv("MOODLE_URL")
        self.username = os.getenv("MOODLE_USERNAME")
        self.password = os.getenv("MOODLE_PASSWORD")
        self.download_dir = os.path.abspath("data/pdfs")
        self.delay = int(os.getenv("DOWNLOAD_DELAY", 2))
        
        if not all([self.moodle_url, self.username, self.password]):
            raise ValueError("Falta configuración en .env")
        
        self.driver = None
        self.visited_urls: Set[str] = set()  # Evitar loops infinitos
    
    def _setup_driver(self):
        """Configura Chrome"""
        print("🌐 Configurando navegador...")
        
        #si comento la seg. linea no muestra los movimientos del navegador
        
        chrome_options = Options()
        # Descomentá para ver el navegador funcionando:
        # chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "plugins.always_open_pdf_externally": True
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.maximize_window()
        print("✅ Navegador listo")
    
    def _login(self):
        """Login en Moodle UNER"""
        print(f"\n🔐 Iniciando sesión...")
        
        try:
            self.driver.get(f"{self.moodle_url}/login/index.php")
            
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            
            self.driver.find_element(By.ID, "username").send_keys(self.username)
            self.driver.find_element(By.ID, "password").send_keys(self.password)
            self.driver.find_element(By.ID, "loginbtn").click()
            
            time.sleep(3)
            
            if "login" in self.driver.current_url:
                raise Exception("Login falló")
            
            print("✅ Login exitoso")
            
        except Exception as e:
            print(f"❌ Error en login: {e}")
            raise
    
    def _get_courses(self) -> List[Dict]:
        """Lista de cursos configurados"""
        print("\n📚 Cursos configurados:")
        
        courses = [
            {
                "name": "Organizacion_y_Gestion_Cdel_U13",
                "url": "https://campus.uner.edu.ar/fcs/course/view.php?id=1521"
            },
            {
                "name": "Observacion_y_Practica_Cdelu_12",
                "url": "https://campus.uner.edu.ar/fcs/course/view.php?id=1518"
            },
            {
                "name": "Procesos_Quirurgicos_III",
                "url": "https://campus.uner.edu.ar/fcs/course/view.php?id=1501"
            },
            {
                "name": "Introduccion_a_la_Instrumentacion_Quirurgica_2026",
                "url": "https://campus.uner.edu.ar/fcs/course/view.php?id=1199"
            }
        ]
        
        for i, course in enumerate(courses, 1):
            print(f"   {i}. {course['name']}")
        
        return courses
    
    def _clean_filename(self, filename: str) -> str:
        """Limpia nombre de archivo"""
        # Quitar caracteres inválidos
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        filename = re.sub(r'\s+', ' ', filename).strip()
        
        # Limitar largo
        if len(filename) > 200:
            name, ext = os.path.splitext(filename)
            filename = name[:196] + ext
        
        return filename
    
    def _is_downloadable_file(self, filename: str) -> bool:
        """Verifica si es un archivo descargable"""
        extensions = ['.pdf', '.pptx', '.docx', '.xlsx', '.doc', '.ppt']
        return any(filename.lower().endswith(ext) for ext in extensions)
    
    def _download_file(self, file_url: str, filename: str, course_dir: str) -> bool:
        """Descarga un archivo individual"""
        try:
            filename = self._clean_filename(filename)
            
            # Asegurar extensión
            if not self._is_downloadable_file(filename):
                # Intentar detectar extensión de la URL
                if '.pdf' in file_url.lower():
                    filename += '.pdf'
                elif '.pptx' in file_url.lower() or '.ppt' in file_url.lower():
                    filename += '.pptx'
                else:
                    return False
            
            file_path = os.path.join(course_dir, filename)
            
            # Saltar si existe
            if os.path.exists(file_path):
                print(f"      ✓ Existe: {filename}")
                return True
            
            # Evitar URLs duplicadas
            if file_url in self.visited_urls:
                return False
            
            self.visited_urls.add(file_url)
            
            print(f"      ⬇️  {filename}")
            
            # Abrir en nueva pestaña
            original_window = self.driver.current_window_handle
            self.driver.execute_script(f"window.open('{file_url}', '_blank');")
            time.sleep(self.delay)
            
            # Cerrar pestaña extra
            if len(self.driver.window_handles) > 1:
                self.driver.switch_to.window(self.driver.window_handles[-1])
                self.driver.close()
                self.driver.switch_to.window(original_window)
            
            return True
            
        except Exception as e:
            print(f"      ⚠️  Error descargando: {e}")
            return False
    
    def _explore_folder(self, folder_url: str, course_dir: str) -> int:
        """Explora una carpeta Moodle y descarga archivos"""
        if folder_url in self.visited_urls:
            return 0
        
        self.visited_urls.add(folder_url)
        
        try:
            print(f"   📁 Explorando carpeta...")
            
            original_window = self.driver.current_window_handle
            self.driver.execute_script(f"window.open('{folder_url}', '_blank');")
            time.sleep(2)
            
            # Cambiar a nueva pestaña
            self.driver.switch_to.window(self.driver.window_handles[-1])
            
            downloaded = 0
            
            # Buscar archivos en la carpeta
            file_selectors = [
                "a.fp-filename",
                "span.fp-filename a",
                "div.fp-filename-icon a"
            ]
            
            file_links = []
            for selector in file_selectors:
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    file_links = elements
                    break
            
            for link in file_links:
                try:
                    filename = link.text.strip()
                    file_url = link.get_attribute("href")
                    
                    if filename and file_url and self._is_downloadable_file(filename):
                        if self._download_file(file_url, filename, course_dir):
                            downloaded += 1
                
                except Exception as e:
                    continue
            
            # Cerrar pestaña y volver
            self.driver.close()
            self.driver.switch_to.window(original_window)
            
            return downloaded
            
        except Exception as e:
            print(f"      ⚠️  Error en carpeta: {e}")
            # Asegurar que volvemos a la ventana original
            try:
                self.driver.switch_to.window(self.driver.window_handles[0])
            except:
                pass
            return 0
    
    def _explore_course(self, course: Dict) -> int:
        """Explora un curso completo recursivamente"""
        course_name = course["name"]
        course_url = course["url"]
        
        print(f"\n📚 Procesando: {course_name}")
        print(f"   URL: {course_url}")
        
        # Crear carpeta
        course_dir = os.path.join(self.download_dir, course_name)
        os.makedirs(course_dir, exist_ok=True)
        
        try:
            # Ir al curso
            self.driver.get(course_url)
            time.sleep(3)
            
            downloaded = 0
            
            # Buscar todos los recursos y actividades
            activity_selectors = [
                "li.activity a",  # Actividades genéricas
                "a.aalink",       # Links de recursos
                "div.activityinstance a"  # Instancias de actividades
            ]
            
            all_links = []
            for selector in activity_selectors:
                links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                all_links.extend(links)
            
            print(f"   Encontrados {len(all_links)} elementos")
            
            # Procesar cada link
            processed = 0
            for link in all_links:
                try:
                    text = link.text.strip()
                    url = link.get_attribute("href")
                    
                    if not url or url in self.visited_urls:
                        continue
                    
                    # Recursos directos (PDFs, etc.)
                    if "/mod/resource/" in url:
                        filename = text if text else "archivo"
                        if self._download_file(url, filename, course_dir):
                            downloaded += 1
                            processed += 1
                    
                    # Carpetas
                    elif "/mod/folder/" in url:
                        print(f"   📂 {text}")
                        downloaded += self._explore_folder(url, course_dir)
                        processed += 1
                    
                    # URLs (pueden ser PDFs externos)
                    elif "/mod/url/" in url:
                        # Explorar para ver si apunta a un PDF
                        if text and self._is_downloadable_file(text):
                            if self._download_file(url, text, course_dir):
                                downloaded += 1
                                processed += 1
                
                except Exception as e:
                    continue
            
            print(f"   ✅ {downloaded} archivos descargados de {processed} recursos procesados")
            return downloaded
            
        except Exception as e:
            print(f"   ❌ Error en curso: {e}")
            return 0
    
    def run(self):
        """Ejecuta el scraper completo"""
        print("=" * 70)
        print("SCRAPER INTELIGENTE MOODLE UNER")
        print("=" * 70)
        
        try:
            self._setup_driver()
            self._login()
            
            courses = self._get_courses()
            
            total_downloaded = 0
            for course in courses:
                downloaded = self._explore_course(course)
                total_downloaded += downloaded
            
            print("\n" + "=" * 70)
            print("✅ DESCARGA COMPLETADA")
            print("=" * 70)
            print(f"Total de archivos descargados: {total_downloaded}")
            print(f"Ubicación: {self.download_dir}")
            print(f"\n📌 Próximo paso: python ingest.py")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            if self.driver:
                self.driver.quit()
                print("\n🔒 Navegador cerrado")


def main():
    if not os.path.exists(".env"):
        print("❌ No se encontró .env")
        print("\n1. Copiá .env.example a .env")
        print("2. Configurá credenciales")
        print("3. Ejecutá de nuevo")
        return
    
    scraper = MoodleScraperUNER()
    scraper.run()


if __name__ == "__main__":
    main()
