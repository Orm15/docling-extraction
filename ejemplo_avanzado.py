"""
Ejemplo avanzado de uso de Docling con configuraciones personalizadas
Muestra cómo configurar OCR, detección de tablas y otras opciones
"""
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.pipeline.standard_pdf_pipeline import StandardPdfPipeline
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    TableFormerMode,
    EasyOcrOptions,
)
import json


def ejemplo_configuracion_basica():
    """
    Ejemplo 1: Configuración básica (más rápida, menos precisa)
    """
    print("📝 Ejemplo 1: Configuración básica")
    
    converter = DocumentConverter()
    result = converter.convert("data/tu_archivo.pdf")
    
    # Exportar a Markdown
    markdown = result.document.export_to_markdown()
    print(f"Contenido extraído: {len(markdown)} caracteres")
    return result


def ejemplo_con_ocr_activado():
    """
    Ejemplo 2: Con OCR activado para PDFs escaneados
    """
    print("📝 Ejemplo 2: Con OCR para documentos escaneados")
    
    # Configurar opciones del pipeline
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_ocr = True  # Activar OCR
    pipeline_options.do_table_structure = True  # Detectar estructura de tablas
    
    # Crear convertidor con opciones
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline_options
            )
        }
    )
    
    result = converter.convert("data/tu_archivo.pdf")
    return result


def ejemplo_con_deteccion_tablas_avanzada():
    """
    Ejemplo 3: Detección avanzada de tablas
    """
    print("📝 Ejemplo 3: Detección avanzada de tablas")
    
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_table_structure = True
    pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE  # Modo más preciso
    
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline_options
            )
        }
    )
    
    result = converter.convert("data/tu_archivo.pdf")
    
    # Obtener solo las tablas
    doc_dict = result.document.export_to_dict()
    tablas = doc_dict.get('tables', [])
    
    print(f"Tablas encontradas: {len(tablas)}")
    for i, tabla in enumerate(tablas):
        print(f"  Tabla {i+1}: {tabla.get('num_rows', 0)} filas x {tabla.get('num_cols', 0)} columnas")
    
    return result


def ejemplo_procesamiento_multiples_formatos():
    """
    Ejemplo 4: Procesar diferentes formatos (PDF, DOCX, etc.)
    """
    print("📝 Ejemplo 4: Múltiples formatos")
    
    converter = DocumentConverter()
    
    # Puede procesar diferentes tipos de archivos
    archivos = [
        "documento.pdf",
        "documento.docx",
        "documento.pptx",
        "documento.html"
    ]
    
    for archivo in archivos:
        if Path(archivo).exists():
            print(f"Procesando {archivo}...")
            result = converter.convert(archivo)
            print(f"  ✓ Completado")


def ejemplo_exportar_contenido_estructurado():
    """
    Ejemplo 5: Trabajar con el contenido estructurado
    """
    print("📝 Ejemplo 5: Análisis de contenido estructurado")
    
    converter = DocumentConverter()
    result = converter.convert("data/tu_archivo.pdf")
    
    doc_dict = result.document.export_to_dict()
    
    # Obtener diferentes tipos de elementos
    textos = doc_dict.get('texts', [])
    
    # Filtrar por tipo de elemento
    titulos = [t for t in textos if t.get('label') == 'section_header']
    parrafos = [t for t in textos if t.get('label') == 'text']
    listas = [t for t in textos if t.get('label') == 'list_item']
    
    print(f"Estructura del documento:")
    print(f"  • Títulos/Encabezados: {len(titulos)}")
    print(f"  • Párrafos: {len(parrafos)}")
    print(f"  • Items de lista: {len(listas)}")
    
    # Extraer solo los títulos
    print("\nTítulos encontrados:")
    for i, titulo in enumerate(titulos[:5], 1):
        print(f"  {i}. {titulo.get('text', '')}")
    
    return doc_dict


def ejemplo_extraer_metadata():
    """
    Ejemplo 6: Extraer metadata y proveniencia
    """
    print("📝 Ejemplo 6: Metadata y proveniencia")
    
    converter = DocumentConverter()
    result = converter.convert("data/tu_archivo.pdf")
    
    doc_dict = result.document.export_to_dict()
    
    # Información del documento
    print(f"\nMetadata del documento:")
    print(f"  • Nombre: {doc_dict.get('name', 'N/A')}")
    print(f"  • Tipo: {doc_dict.get('origin', {}).get('mimetype', 'N/A')}")
    print(f"  • Páginas: {len(doc_dict.get('pages', []))}")
    
    # Información de un elemento con su ubicación
    textos = doc_dict.get('texts', [])
    if textos:
        primer_texto = textos[0]
        prov = primer_texto.get('prov', [{}])[0]
        
        print(f"\nEjemplo de proveniencia del primer elemento:")
        print(f"  • Texto: {primer_texto.get('text', '')[:50]}...")
        print(f"  • Página: {prov.get('page_no', 'N/A')}")
        print(f"  • BBox: {prov.get('bbox', {})}")
        print(f"  • Tipo: {primer_texto.get('label', 'N/A')}")


def ejemplo_busqueda_y_extraccion():
    """
    Ejemplo 7: Buscar y extraer información específica
    """
    print("📝 Ejemplo 7: Búsqueda de información")
    
    converter = DocumentConverter()
    result = converter.convert("data/tu_archivo.pdf")
    
    doc_dict = result.document.export_to_dict()
    textos = doc_dict.get('texts', [])
    
    # Buscar elementos que contengan una palabra clave
    palabra_clave = "responsabilidad"
    
    resultados = [
        t for t in textos 
        if palabra_clave.lower() in t.get('text', '').lower()
    ]
    
    print(f"\nEncontrados {len(resultados)} elementos con '{palabra_clave}':")
    for i, res in enumerate(resultados[:3], 1):
        texto = res.get('text', '')[:100]
        pagina = res.get('prov', [{}])[0].get('page_no', '?')
        print(f"  {i}. (Pág. {pagina}) {texto}...")


def ejemplo_guardar_resultados_personalizados():
    """
    Ejemplo 8: Guardar resultados en formato personalizado
    """
    print("📝 Ejemplo 8: Formato personalizado")
    
    converter = DocumentConverter()
    result = converter.convert("data/tu_archivo.pdf")
    
    doc_dict = result.document.export_to_dict()
    
    # Crear estructura personalizada
    resultado_custom = {
        'metadata': {
            'nombre': doc_dict.get('name'),
            'paginas': len(doc_dict.get('pages', [])),
            'fecha_procesamiento': str(Path.cwd())
        },
        'contenido': {
            'titulos': [
                t.get('text') 
                for t in doc_dict.get('texts', []) 
                if t.get('label') == 'section_header'
            ],
            'texto_completo': result.document.export_to_markdown(),
            'estadisticas': {
                'total_elementos': len(doc_dict.get('texts', [])),
                'total_tablas': len(doc_dict.get('tables', [])),
                'total_imagenes': len(doc_dict.get('pictures', []))
            }
        }
    }
    
    # Guardar en formato personalizado
    output_path = Path("output") / "resultado_personalizado.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(resultado_custom, f, ensure_ascii=False, indent=2)
    
    print(f"Resultado guardado en: {output_path}")


if __name__ == "__main__":
    print("="*60)
    print("🚀 EJEMPLOS AVANZADOS DE DOCLING")
    print("="*60)
    
    print("\nEjemplos disponibles:")
    print("1. Configuración básica")
    print("2. Con OCR para documentos escaneados")
    print("3. Detección avanzada de tablas")
    print("4. Procesamiento de múltiples formatos")
    print("5. Análisis de contenido estructurado")
    print("6. Extracción de metadata")
    print("7. Búsqueda de información")
    print("8. Formato personalizado de resultados")
    
    print("\n" + "="*60)
    print("Modifica este archivo para ejecutar los ejemplos que necesites")
    print("="*60)
    
    # Descomenta el ejemplo que quieras probar:
    # ejemplo_configuracion_basica()
    # ejemplo_con_ocr_activado()
    # ejemplo_con_deteccion_tablas_avanzada()
    # ejemplo_procesamiento_multiples_formatos()
    # ejemplo_exportar_contenido_estructurado()
    # ejemplo_extraer_metadata()
    # ejemplo_busqueda_y_extraccion()
    # ejemplo_guardar_resultados_personalizados()

