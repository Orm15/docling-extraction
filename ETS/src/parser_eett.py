"""
Parser de Especificaciones Técnicas (EETT)
Extrae estructura jerárquica de partidas con sus atributos
"""
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
from docling.document_converter import DocumentConverter
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
from docling.document_converter import PdfFormatOption


class ParserEETT:
    """Parser de Especificaciones Técnicas"""
    
    # Patrones regex
    PATRON_PARTIDA = r'^## (\d{2}(?:\.\d{2})*)\s+(.+?)(?:\s+DESCRIPCI[ÓO]N\s*)?$'  # Captura código y nombre, elimina DESCRIPCIÓN al final
    PATRON_ATRIBUTO = r'^## ([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]+)$'  # ## Solo letras mayúsculas y espacios (no números, guiones, ni minúsculas al inicio)
    PATRON_INICIO_PARTIDAS = r'^## \d{2}\s+[A-Z]'  # Primera partida válida
    
    def __init__(self):
        self.markdown_content = ""
        self.json_docling = {}
        self.cabeceras_detectadas = []
        
    def procesar_pdf(self, pdf_path: str, output_dir: str = "output") -> Dict:
        """
        Procesa el PDF completo: Docling → Limpieza → Parsing
        """
        print(f"\n{'='*60}")
        print(f">> PROCESANDO EETT: {Path(pdf_path).name}")
        print(f"{'='*60}\n")
        
        # 1. Generar JSON y Markdown con Docling
        print("[PASO 1/4] Extrayendo contenido con Docling...")
        self._procesar_con_docling(pdf_path, output_dir)
        
        # 2. Detectar y limpiar cabeceras
        print("\n[PASO 2/4] Detectando y limpiando cabeceras...")
        self._detectar_cabeceras()
        self._limpiar_cabeceras()
        
        # 3. Limpiar contenido antes de primera partida
        print("\n[PASO 3/4] Limpiando contenido inicial...")
        self._limpiar_contenido_inicial()
        
        # 4. Parsear estructura de partidas
        print("\n[PASO 4/4] Construyendo estructura de partidas...")
        estructura = self._parsear_partidas()
        
        # 5. Guardar resultado
        pdf_name = Path(pdf_path).stem
        output_path = Path(output_dir) / f"{pdf_name}_EETT_estructura.json"
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(estructura, f, ensure_ascii=False, indent=2)
        
        print(f"\n[OK] COMPLETADO!")
        print(f">> Estructura guardada en: {output_path}")
        print(f"\nResumen:")
        print(f"   • Total partidas: {self._contar_partidas(estructura['partidas'])}")
        print(f"   • Páginas procesadas: {estructura['metadata']['total_paginas']}")
        
        return estructura
    
    def _procesar_con_docling(self, pdf_path: str, output_dir: str):
        """Procesa PDF con Docling"""
        # Configurar opciones
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_table_structure = False
        pipeline_options.do_ocr = False
        
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=pipeline_options
                )
            }
        )
        
        # Convertir
        result = converter.convert(pdf_path)
        
        # Guardar JSON Docling
        self.json_docling = result.document.export_to_dict()
        pdf_name = Path(pdf_path).stem
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        json_path = output_path / f"{pdf_name}_docling.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.json_docling, f, ensure_ascii=False, indent=2)
        print(f"   [OK] JSON guardado: {json_path}")
        
        # Guardar Markdown
        self.markdown_content = result.document.export_to_markdown()
        md_path = output_path / f"{pdf_name}_docling.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(self.markdown_content)
        print(f"   [OK] Markdown guardado: {md_path}")
    
    def _detectar_cabeceras(self):
        """
        Detecta cabeceras que se repiten en múltiples páginas
        con las mismas coordenadas bbox
        """
        # Agrupar textos por bbox (sin considerar página)
        bbox_groups = defaultdict(list)
        
        for texto in self.json_docling.get('texts', []):
            prov = texto.get('prov', [])
            if not prov:
                continue
            
            bbox = prov[0].get('bbox', {})
            page_no = prov[0].get('page_no')
            
            # Crear key con bbox (sin página)
            bbox_key = (
                bbox.get('l'),
                bbox.get('t'),
                bbox.get('r'),
                bbox.get('b')
            )
            
            if all(v is not None for v in bbox_key):
                bbox_groups[bbox_key].append({
                    'text': texto.get('text', ''),
                    'page': page_no,
                    'ref': texto.get('self_ref', '')
                })
        
        # Identificar cabeceras (aparecen en 90%+ de las páginas con mismo bbox)
        total_paginas = len(self.json_docling.get('pages', []))
        umbral_cabecera = max(3, int(total_paginas * 0.9))  # Al menos 90% de las páginas
        
        cabeceras = []
        for bbox_key, elementos in bbox_groups.items():
            if len(elementos) >= umbral_cabecera:  # Aparece en 90%+ de las páginas
                # Verificar que el texto es similar (puede variar ligeramente)
                textos_unicos = set(e['text'] for e in elementos)
                
                # Si hay 1-2 variantes del texto, es probablemente una cabecera
                if len(textos_unicos) <= 2:
                    cabeceras.append({
                        'bbox': bbox_key,
                        'textos': list(textos_unicos),
                        'apariciones': len(elementos),
                        'paginas': [e['page'] for e in elementos]
                    })
        
        self.cabeceras_detectadas = cabeceras
        
        print(f"   [OK] Detectadas {len(cabeceras)} cabeceras repetidas")
        for i, cab in enumerate(cabeceras[:3], 1):  # Mostrar primeras 3
            texto_preview = cab['textos'][0][:60] if cab['textos'] else ''
            print(f"     {i}. '{texto_preview}...' ({cab['apariciones']} paginas de {total_paginas} total)")
    
    def _limpiar_cabeceras(self):
        """Elimina las cabeceras del markdown"""
        markdown_limpio = self.markdown_content
        
        for cabecera in self.cabeceras_detectadas:
            for texto in cabecera['textos']:
                # Escapar caracteres especiales para regex
                texto_escaped = re.escape(texto)
                # Eliminar el texto (puede estar con o sin comillas)
                markdown_limpio = re.sub(
                    rf'[""]?{texto_escaped}[""]?\s*',
                    '',
                    markdown_limpio,
                    flags=re.MULTILINE
                )
        
        self.markdown_content = markdown_limpio
        print(f"   [OK] Cabeceras eliminadas del markdown")
    
    def _limpiar_contenido_inicial(self):
        """Elimina todo el contenido antes de la primera partida válida"""
        lineas = self.markdown_content.split('\n')
        
        # Buscar la primera línea que cumpla con ## DD NOMBRE
        indice_inicio = -1
        for i, linea in enumerate(lineas):
            if re.match(self.PATRON_INICIO_PARTIDAS, linea.strip()):
                indice_inicio = i
                break
        
        if indice_inicio > 0:
            # Eliminar todo lo anterior
            self.markdown_content = '\n'.join(lineas[indice_inicio:])
            print(f"   [OK] Eliminadas {indice_inicio} lineas iniciales")
        else:
            print(f"   [WARN] No se encontro partida inicial con patron ## DD")
    
    def _parsear_partidas(self) -> Dict:
        """
        Parsea el markdown limpio y construye estructura jerárquica
        """
        lineas = self.markdown_content.split('\n')
        
        # Estructura resultado
        estructura = {
            'nombre_proyecto': Path(self.json_docling.get('name', 'EETT')).stem,
            'metadata': {
                'total_paginas': len(self.json_docling.get('pages', [])),
                'fecha_procesamiento': self.json_docling.get('version', '')
            },
            'partidas': []
        }
        
        # Stack para mantener jerarquía
        stack = [estructura['partidas']]  # Stack de listas de partidas
        ultima_partida = None
        atributo_actual = None
        contenido_buffer = []
        
        for linea in lineas:
            linea_strip = linea.strip()
            
            if not linea_strip:
                if contenido_buffer:
                    contenido_buffer.append('')
                continue
            
            # Verificar si es una partida (## DD o ## DD.DD...)
            match_partida = re.match(self.PATRON_PARTIDA, linea_strip)
            if match_partida:
                # Guardar contenido acumulado de la partida anterior
                self._guardar_contenido_buffer(
                    contenido_buffer, ultima_partida, atributo_actual
                )
                contenido_buffer = []
                atributo_actual = None
                
                codigo = match_partida.group(1)
                nombre_completo = match_partida.group(2).strip()
                
                # PASO 1: Remover "DESCRIPCIÓN" o "DESCRIPCION" del final si existe
                nombre_sin_desc = re.sub(r'\s+DESCRIPCI[ÓO]N\s*$', '', nombre_completo)
                
                # PASO 2: Separar nombre de posible descripción pegada
                # Buscar secuencia de 11+ caracteres minúsculas consecutivas (sin espacios)
                nombre_limpio = nombre_sin_desc
                descripcion_inicial = ""
                
                # Quitar espacios y buscar secuencia larga de minúsculas
                sin_espacios = nombre_sin_desc.replace(' ', '')
                match_minusculas = re.search(r'[a-záéíóúñ]{11,}', sin_espacios)
                
                if match_minusculas:
                    # Encontramos secuencia larga, mapear posición al texto original
                    # Cortar en pos-1 para incluir la mayúscula inicial en la descripción
                    pos_sin_espacios = match_minusculas.start() - 1
                    
                    # Encontrar posición correspondiente en texto con espacios
                    contador = 0
                    for i, char in enumerate(nombre_sin_desc):
                        if char != ' ':
                            if contador == pos_sin_espacios:
                                # Aquí empieza la descripción (con mayúscula incluida)
                                nombre_limpio = nombre_sin_desc[:i].strip()
                                descripcion_inicial = nombre_sin_desc[i:].strip()
                                break
                            contador += 1
                
                nombre = nombre_limpio
                nivel = codigo.count('.') + 1
                
                # Crear nueva partida
                nueva_partida = {
                    'codigo': codigo,
                    'nombre': nombre,
                    'nivel': nivel,
                    'descripcion': descripcion_inicial if descripcion_inicial else '',
                    'atributos': {},
                    'sub_partidas': []
                }
                
                # Ajustar stack según nivel
                while len(stack) > nivel:
                    stack.pop()
                
                # Agregar partida al nivel correcto
                stack[-1].append(nueva_partida)
                
                # Actualizar stack y última partida
                stack.append(nueva_partida['sub_partidas'])
                ultima_partida = nueva_partida
                
                continue
            
            # Verificar si es un atributo (## TEXTO_MAYUSCULAS)
            # Solo si hay una partida activa
            if ultima_partida:
                match_atributo = re.match(self.PATRON_ATRIBUTO, linea_strip)
                if match_atributo:
                    atributo_nombre = match_atributo.group(1).strip()
                    
                    # Si el atributo es "DESCRIPCIÓN" o "DESCRIPCION",
                    # guardar el contenido anterior y NO crear un atributo,
                    # sino que el siguiente contenido será la descripción de la partida
                    if atributo_nombre in ['DESCRIPCIÓN', 'DESCRIPCION']:
                        # Guardar contenido acumulado del atributo anterior si existe
                        self._guardar_contenido_buffer(
                            contenido_buffer, ultima_partida, atributo_actual
                        )
                        contenido_buffer = []
                        atributo_actual = None  # Resetear para que vaya a descripción
                        continue
                    
                    # Guardar contenido acumulado del atributo anterior
                    self._guardar_contenido_buffer(
                        contenido_buffer, ultima_partida, atributo_actual
                    )
                    contenido_buffer = []
                    
                    atributo_actual = atributo_nombre
                    continue
            
            # Es contenido normal (descripción o contenido de atributo)
            contenido_buffer.append(linea_strip)
        
        # Guardar último contenido
        self._guardar_contenido_buffer(
            contenido_buffer, ultima_partida, atributo_actual
        )
        
        return estructura
    
    def _guardar_contenido_buffer(
        self, 
        buffer: List[str], 
        partida: Optional[Dict], 
        atributo: Optional[str]
    ):
        """Guarda el contenido acumulado en la partida o atributo correcto"""
        if not buffer or not partida:
            return
        
        contenido = '\n'.join(buffer).strip()
        if not contenido:
            return
        
        if atributo:
            # Es contenido de un atributo
            partida['atributos'][atributo] = contenido
        else:
            # Es descripción general de la partida
            if partida['descripcion']:
                partida['descripcion'] += '\n\n' + contenido
            else:
                partida['descripcion'] = contenido
    
    def _contar_partidas(self, partidas: List[Dict]) -> int:
        """Cuenta recursivamente el total de partidas"""
        total = len(partidas)
        for partida in partidas:
            total += self._contar_partidas(partida.get('sub_partidas', []))
        return total


def procesar_eett(pdf_path: str, output_dir: str = "output"):
    """
    Función principal para procesar una EETT
    """
    parser = ParserEETT()
    return parser.procesar_pdf(pdf_path, output_dir)


if __name__ == "__main__":
    import sys
    
    # Archivo por defecto
    pdf_file = "data/EETT EST.pdf"
    
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    
    if not Path(pdf_file).exists():
        print(f"[ERROR] No se encontro el archivo: {pdf_file}")
        sys.exit(1)
    
    # Procesar
    estructura = procesar_eett(pdf_file)
    
    print("\n" + "="*60)
    print("*** Proceso completado exitosamente ***")
    print("="*60)

