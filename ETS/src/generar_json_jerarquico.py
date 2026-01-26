"""
Genera un JSON jerárquico a partir del output de Docling
Resuelve referencias y crea estructura clara de padre-hijo
Preparado para grafo de conocimiento
"""
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict


class ConstructorJerarquico:
    """
    Construye una estructura jerárquica a partir del JSON de Docling
    """
    
    def __init__(self, docling_json: Dict):
        self.docling_data = docling_json
        self.elementos = {}  # Cache de elementos por referencia
        self.nodos = []  # Lista de nodos del grafo
        self.relaciones = []  # Lista de relaciones padre-hijo
        
    def _obtener_referencia(self, ref: str) -> Optional[Dict]:
        """Resuelve una referencia $ref"""
        if not ref.startswith("#/"):
            return None
        
        partes = ref[2:].split("/")
        dato = self.docling_data
        
        for parte in partes:
            if isinstance(dato, list):
                dato = dato[int(parte)]
            else:
                dato = dato.get(parte)
            
            if dato is None:
                return None
        
        return dato
    
    def _extraer_info_elemento(self, elemento: Dict, tipo_base: str) -> Dict:
        """Extrae información relevante de un elemento"""
        # Obtener proveniencia (página, bbox)
        prov = elemento.get('prov', [])
        page_info = prov[0] if prov else {}
        
        return {
            'text': elemento.get('text', elemento.get('orig', '')),
            'label': elemento.get('label', tipo_base),
            'level': elemento.get('level'),
            'page_no': page_info.get('page_no'),
            'bbox': page_info.get('bbox'),
            'self_ref': elemento.get('self_ref', ''),
            'parent_ref': elemento.get('parent', {}).get('$ref') if elemento.get('parent') else None,
            'children_refs': [
                child.get('$ref') 
                for child in elemento.get('children', []) 
                if isinstance(child, dict) and '$ref' in child
            ]
        }
    
    def _procesar_elemento(self, ref: str, elemento: Dict, tipo: str, node_id: int) -> Dict:
        """Procesa un elemento y retorna un nodo para el grafo"""
        info = self._extraer_info_elemento(elemento, tipo)
        
        nodo = {
            'id': node_id,
            'ref': ref,
            'type': info['label'],
            'content': info['text'],
            'level': info['level'],
            'page': info['page_no'],
            'bbox': info['bbox'],
            'parent_ref': info['parent_ref'],
            'children_refs': info['children_refs'],
            'metadata': {
                'has_children': len(info['children_refs']) > 0,
                'char_count': len(info['text']) if info['text'] else 0
            }
        }
        
        return nodo
    
    def construir_estructura(self) -> Dict:
        """
        Construye la estructura jerárquica completa
        """
        # Información del documento
        doc_info = {
            'nombre': self.docling_data.get('name', 'documento'),
            'schema': self.docling_data.get('schema_name', 'DoclingDocument'),
            'version': self.docling_data.get('version', ''),
            'origen': self.docling_data.get('origin', {}),
            'total_paginas': len(self.docling_data.get('pages', []))
        }
        
        # Procesar todos los elementos
        node_id = 0
        ref_to_id = {}  # Mapeo de ref a node_id
        
        # Procesar textos
        for idx, text_elem in enumerate(self.docling_data.get('texts', [])):
            ref = f"#/texts/{idx}"
            nodo = self._procesar_elemento(ref, text_elem, 'text', node_id)
            self.nodos.append(nodo)
            ref_to_id[ref] = node_id
            node_id += 1
        
        # Procesar grupos/listas
        for idx, group_elem in enumerate(self.docling_data.get('groups', [])):
            ref = f"#/groups/{idx}"
            nodo = self._procesar_elemento(ref, group_elem, 'group', node_id)
            self.nodos.append(nodo)
            ref_to_id[ref] = node_id
            node_id += 1
        
        # Procesar tablas
        for idx, table_elem in enumerate(self.docling_data.get('tables', [])):
            ref = f"#/tables/{idx}"
            # Para tablas, extraer información específica
            nodo = {
                'id': node_id,
                'ref': ref,
                'type': 'table',
                'content': f"Tabla {idx + 1}",
                'level': None,
                'page': table_elem.get('prov', [{}])[0].get('page_no') if table_elem.get('prov') else None,
                'bbox': table_elem.get('prov', [{}])[0].get('bbox') if table_elem.get('prov') else None,
                'parent_ref': table_elem.get('parent', {}).get('$ref') if table_elem.get('parent') else None,
                'children_refs': [],
                'metadata': {
                    'num_rows': table_elem.get('num_rows'),
                    'num_cols': table_elem.get('num_cols'),
                    'has_children': False
                }
            }
            self.nodos.append(nodo)
            ref_to_id[ref] = node_id
            node_id += 1
        
        # Procesar imágenes
        for idx, picture_elem in enumerate(self.docling_data.get('pictures', [])):
            ref = f"#/pictures/{idx}"
            nodo = {
                'id': node_id,
                'ref': ref,
                'type': 'picture',
                'content': f"Imagen {idx + 1}",
                'level': None,
                'page': picture_elem.get('prov', [{}])[0].get('page_no') if picture_elem.get('prov') else None,
                'bbox': picture_elem.get('prov', [{}])[0].get('bbox') if picture_elem.get('prov') else None,
                'parent_ref': picture_elem.get('parent', {}).get('$ref') if picture_elem.get('parent') else None,
                'children_refs': [],
                'metadata': {
                    'has_children': False
                }
            }
            self.nodos.append(nodo)
            ref_to_id[ref] = node_id
            node_id += 1
        
        # Convertir refs a IDs numéricos y crear relaciones
        for nodo in self.nodos:
            # Convertir parent_ref a parent_id
            if nodo['parent_ref'] and nodo['parent_ref'] in ref_to_id:
                nodo['parent_id'] = ref_to_id[nodo['parent_ref']]
            else:
                nodo['parent_id'] = None
            
            # Convertir children_refs a children_ids
            nodo['children_ids'] = [
                ref_to_id[child_ref] 
                for child_ref in nodo['children_refs'] 
                if child_ref in ref_to_id
            ]
            
            # Crear relaciones explícitas
            for child_id in nodo['children_ids']:
                self.relaciones.append({
                    'parent_id': nodo['id'],
                    'child_id': child_id,
                    'parent_type': nodo['type'],
                    'child_type': next(n['type'] for n in self.nodos if n['id'] == child_id)
                })
            
            # Limpiar refs temporales
            del nodo['parent_ref']
            del nodo['children_refs']
        
        # Construir árbol jerárquico
        arbol = self._construir_arbol_recursivo(ref_to_id.get('#/body'))
        
        # Estadísticas
        stats = self._generar_estadisticas()
        
        return {
            'documento': doc_info,
            'estadisticas': stats,
            'nodos': self.nodos,
            'relaciones': self.relaciones,
            'arbol_jerarquico': arbol
        }
    
    def _construir_arbol_recursivo(self, nodo_id: Optional[int]) -> Optional[Dict]:
        """Construye un árbol jerárquico recursivamente"""
        if nodo_id is None:
            # Buscar nodo raíz (body)
            body_ref = self.docling_data.get('body', {}).get('self_ref')
            if not body_ref:
                return None
            nodo_id = next((n['id'] for n in self.nodos if n['ref'] == body_ref), None)
            if nodo_id is None:
                return None
        
        nodo = next((n for n in self.nodos if n['id'] == nodo_id), None)
        if not nodo:
            return None
        
        arbol_nodo = {
            'id': nodo['id'],
            'type': nodo['type'],
            'content': nodo['content'][:100] if nodo['content'] else '',  # Limitar para legibilidad
            'level': nodo['level'],
            'page': nodo['page'],
            'children': []
        }
        
        # Agregar hijos recursivamente
        for child_id in nodo.get('children_ids', []):
            child_arbol = self._construir_arbol_recursivo(child_id)
            if child_arbol:
                arbol_nodo['children'].append(child_arbol)
        
        return arbol_nodo
    
    def _generar_estadisticas(self) -> Dict:
        """Genera estadísticas del grafo"""
        tipos = defaultdict(int)
        niveles = defaultdict(int)
        paginas = defaultdict(int)
        
        for nodo in self.nodos:
            tipos[nodo['type']] += 1
            if nodo['level'] is not None:
                niveles[nodo['level']] += 1
            if nodo['page'] is not None:
                paginas[nodo['page']] += 1
        
        return {
            'total_nodos': len(self.nodos),
            'total_relaciones': len(self.relaciones),
            'nodos_por_tipo': dict(tipos),
            'nodos_por_nivel': dict(niveles),
            'nodos_por_pagina': dict(paginas),
            'nodos_raiz': len([n for n in self.nodos if n['parent_id'] is None]),
            'nodos_hoja': len([n for n in self.nodos if not n.get('children_ids')])
        }


def procesar_pdf_a_jerarquico(pdf_path: str, output_path: str = None):
    """
    Procesa un PDF con Docling y genera JSON jerárquico
    """
    try:
        from docling.document_converter import DocumentConverter
    except ImportError:
        print("❌ Error: Docling no está instalado")
        print("Ejecuta: uv pip install docling")
        return None
    
    print(f"📄 Procesando PDF: {pdf_path}")
    
    # Convertir con Docling
    converter = DocumentConverter()
    result = converter.convert(pdf_path)
    docling_json = result.document.export_to_dict()
    
    print("🔨 Construyendo estructura jerárquica...")
    
    # Construir jerarquía
    constructor = ConstructorJerarquico(docling_json)
    estructura = constructor.construir_estructura()
    
    # Determinar ruta de salida
    if output_path is None:
        pdf_name = Path(pdf_path).stem
        output_path = f"output/{pdf_name}_jerarquico.json"
    
    # Guardar
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(estructura, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Estructura jerárquica generada!")
    print(f"📊 Estadísticas:")
    print(f"   • Total nodos: {estructura['estadisticas']['total_nodos']}")
    print(f"   • Total relaciones: {estructura['estadisticas']['total_relaciones']}")
    print(f"   • Nodos por tipo: {estructura['estadisticas']['nodos_por_tipo']}")
    print(f"\n💾 Guardado en: {output_path}")
    
    return estructura


def convertir_json_existente(docling_json_path: str, output_path: str = None):
    """
    Convierte un JSON de Docling ya generado a formato jerárquico
    """
    print(f"📄 Leyendo JSON de Docling: {docling_json_path}")
    
    with open(docling_json_path, 'r', encoding='utf-8') as f:
        docling_json = json.load(f)
    
    print("🔨 Construyendo estructura jerárquica...")
    
    constructor = ConstructorJerarquico(docling_json)
    estructura = constructor.construir_estructura()
    
    # Determinar ruta de salida
    if output_path is None:
        json_name = Path(docling_json_path).stem
        output_path = f"output/{json_name}_jerarquico.json"
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(estructura, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Estructura jerárquica generada!")
    print(f"📊 Estadísticas:")
    print(f"   • Total nodos: {estructura['estadisticas']['total_nodos']}")
    print(f"   • Total relaciones: {estructura['estadisticas']['total_relaciones']}")
    print(f"   • Nodos por tipo: {estructura['estadisticas']['nodos_por_tipo']}")
    print(f"\n💾 Guardado en: {output_path}")
    
    return estructura


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        archivo = sys.argv[1]
        
        # Detectar si es PDF o JSON
        if archivo.endswith('.pdf'):
            procesar_pdf_a_jerarquico(archivo)
        elif archivo.endswith('.json'):
            convertir_json_existente(archivo)
        else:
            print("❌ El archivo debe ser PDF o JSON")
    else:
        # Usar archivo de ejemplo
        pdf_file = "ETS/data/EETT EST.pdf"
        
        if Path(pdf_file).exists():
            print("🚀 Procesando archivo de ejemplo...\n")
            procesar_pdf_a_jerarquico(pdf_file)
        else:
            print("❌ No se encontró archivo para procesar")
            print("\nUso:")
            print("  python generar_json_jerarquico.py <archivo.pdf>")
            print("  python generar_json_jerarquico.py <archivo_docling.json>")




