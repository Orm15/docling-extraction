"""
Versión robusta del procesador de PDFs
Maneja errores y continúa con páginas que se puedan procesar
"""
import json
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
import sys

sys.path.append('..')
from generar_json_jerarquico import ConstructorJerarquico


def procesar_pdf_robusto(pdf_path: str, output_dir: str = "output"):
    """
    Procesa un PDF con opciones más robustas para manejar documentos complejos
    """
    print(f"📄 Procesando PDF: {pdf_path}")
    print("⚙️  Configurando opciones robustas...")
    
    # Configurar opciones más conservadoras
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_table_structure = True  # Mantener detección de tablas
    pipeline_options.do_ocr = False  # Desactivar OCR para ser más rápido
    
    # Crear convertidor con opciones
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline_options
            )
        }
    )
    
    try:
        print("🔄 Convirtiendo PDF...")
        result = converter.convert(pdf_path)
        
        print("✅ Conversión completada!")
        
        # Exportar a JSON básico
        docling_json = result.document.export_to_dict()
        
        # Guardar JSON de Docling
        pdf_name = Path(pdf_path).stem
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        docling_output = output_path / f"{pdf_name}_docling.json"
        with open(docling_output, 'w', encoding='utf-8') as f:
            json.dump(docling_json, f, ensure_ascii=False, indent=2)
        print(f"💾 JSON Docling guardado: {docling_output}")
        
        # Generar JSON jerárquico
        print("🔨 Construyendo estructura jerárquica...")
        constructor = ConstructorJerarquico(docling_json)
        estructura = constructor.construir_estructura()
        
        jerarquico_output = output_path / f"{pdf_name}_jerarquico.json"
        with open(jerarquico_output, 'w', encoding='utf-8') as f:
            json.dump(estructura, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Estructura jerárquica generada!")
        print(f"📊 Estadísticas:")
        print(f"   • Total nodos: {estructura['estadisticas']['total_nodos']}")
        print(f"   • Total relaciones: {estructura['estadisticas']['total_relaciones']}")
        print(f"   • Nodos por tipo: {estructura['estadisticas']['nodos_por_tipo']}")
        print(f"\n💾 Guardado en: {jerarquico_output}")
        
        return estructura
        
    except Exception as e:
        print(f"\n❌ Error al procesar: {e}")
        print("\n💡 Sugerencias:")
        print("   1. Verifica que el PDF no esté corrupto")
        print("   2. Intenta con un PDF más simple")
        print("   3. El PDF puede ser demasiado complejo")
        return None


def procesar_sin_tablas(pdf_path: str, output_dir: str = "output"):
    """
    Procesa desactivando la detección de tablas (más rápido y estable)
    """
    print(f"📄 Procesando PDF (sin detección de tablas): {pdf_path}")
    
    # Configurar sin tablas
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_table_structure = False  # Desactivar tablas
    pipeline_options.do_ocr = False
    
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_options=pipeline_options
            )
        }
    )
    
    try:
        print("🔄 Convirtiendo PDF...")
        result = converter.convert(pdf_path)
        
        print("✅ Conversión completada!")
        
        # Exportar
        docling_json = result.document.export_to_dict()
        
        pdf_name = Path(pdf_path).stem
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # JSON Docling
        docling_output = output_path / f"{pdf_name}_docling.json"
        with open(docling_output, 'w', encoding='utf-8') as f:
            json.dump(docling_json, f, ensure_ascii=False, indent=2)
        print(f"💾 JSON Docling guardado: {docling_output}")
        
        # Markdown
        markdown_content = result.document.export_to_markdown()
        md_output = output_path / f"{pdf_name}_docling.md"
        with open(md_output, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"💾 Markdown guardado: {md_output}")
        
        # JSON jerárquico
        print("🔨 Construyendo estructura jerárquica...")
        constructor = ConstructorJerarquico(docling_json)
        estructura = constructor.construir_estructura()
        
        jerarquico_output = output_path / f"{pdf_name}_jerarquico.json"
        with open(jerarquico_output, 'w', encoding='utf-8') as f:
            json.dump(estructura, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ Procesamiento completado!")
        print(f"📊 Estadísticas:")
        print(f"   • Total nodos: {estructura['estadisticas']['total_nodos']}")
        print(f"   • Total relaciones: {estructura['estadisticas']['total_relaciones']}")
        print(f"   • Páginas: {estructura['documento']['total_paginas']}")
        print(f"\n💾 Archivos generados en: {output_path}")
        
        return estructura
        
    except Exception as e:
        print(f"\n❌ Error al procesar: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    pdf_file = "data/EETT EST.pdf"
    
    if not Path(pdf_file).exists():
        print(f"❌ No se encontró el archivo: {pdf_file}")
        sys.exit(1)
    
    print("🎯 Método de procesamiento:")
    print("  1. Con detección de tablas (más lento, más completo)")
    print("  2. Sin detección de tablas (más rápido, más estable)")
    
    opcion = input("\nElige una opción (1-2, default=2): ").strip() or "2"
    
    if opcion == "1":
        procesar_pdf_robusto(pdf_file)
    else:
        procesar_sin_tablas(pdf_file)

