"""
Script avanzado para explorar PDFs con Docling
Muestra estadísticas detalladas y permite exportar en múltiples formatos
"""
import json
from pathlib import Path
from docling.document_converter import DocumentConverter
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

console = Console()


def analizar_pdf_detallado(pdf_path: str):
    """
    Analiza un PDF con Docling y muestra estadísticas detalladas
    """
    console.print(f"\n[bold cyan]📄 Analizando:[/bold cyan] {pdf_path}")
    
    # Crear el convertidor
    converter = DocumentConverter()
    
    # Convertir el documento
    with console.status("[bold green]Procesando PDF..."):
        result = converter.convert(pdf_path)
    
    console.print("[bold green]✅ Conversión completada![/bold green]\n")
    
    # Obtener datos del documento
    doc_dict = result.document.export_to_dict()
    
    # Crear tabla de estadísticas
    table = Table(title="📊 Estadísticas del Documento", show_header=True)
    table.add_column("Categoría", style="cyan", width=30)
    table.add_column("Cantidad", style="magenta", justify="right")
    table.add_column("Detalles", style="green")
    
    # Información básica
    table.add_row("Nombre", "-", doc_dict.get('name', 'N/A'))
    table.add_row("Páginas", str(len(doc_dict.get('pages', []))), "")
    table.add_row("Elementos de texto", str(len(doc_dict.get('texts', []))), "")
    table.add_row("Grupos/Listas", str(len(doc_dict.get('groups', []))), "")
    table.add_row("Tablas", str(len(doc_dict.get('tables', []))), "")
    table.add_row("Imágenes", str(len(doc_dict.get('pictures', []))), "")
    
    # Analizar tipos de elementos
    texts = doc_dict.get('texts', [])
    tipos_texto = {}
    for text in texts:
        label = text.get('label', 'unknown')
        tipos_texto[label] = tipos_texto.get(label, 0) + 1
    
    # Agregar tipos de texto a la tabla
    for tipo, count in sorted(tipos_texto.items(), key=lambda x: x[1], reverse=True):
        table.add_row(f"  └─ {tipo}", str(count), "tipo de texto")
    
    console.print(table)
    
    # Mostrar primeros elementos
    if texts:
        console.print("\n[bold cyan]📝 Primeros 5 elementos de texto:[/bold cyan]")
        for i, text in enumerate(texts[:5]):
            label = text.get('label', 'unknown')
            content = text.get('text', '')[:100]
            console.print(f"\n[yellow]{i+1}.[/yellow] [{label}] [dim]{content}...[/dim]")
    
    # Guardar en diferentes formatos
    pdf_name = Path(pdf_path).stem
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    
    # JSON
    json_path = output_dir / f"{pdf_name}_docling.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(doc_dict, f, ensure_ascii=False, indent=2)
    console.print(f"\n[green]💾 JSON guardado:[/green] {json_path}")
    
    # Markdown
    markdown_content = result.document.export_to_markdown()
    md_path = output_dir / f"{pdf_name}_docling.md"
    with open(md_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    console.print(f"[green]💾 Markdown guardado:[/green] {md_path}")
    
    # HTML (si está disponible)
    try:
        html_content = result.document.export_to_html()
        html_path = output_dir / f"{pdf_name}_docling.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        console.print(f"[green]💾 HTML guardado:[/green] {html_path}")
    except Exception as e:
        console.print(f"[yellow]⚠️  HTML no disponible: {e}[/yellow]")
    
    return doc_dict


def listar_elementos_por_tipo(doc_dict: dict, tipo_label: str):
    """
    Lista todos los elementos de un tipo específico
    """
    texts = doc_dict.get('texts', [])
    elementos = [t for t in texts if t.get('label') == tipo_label]
    
    console.print(f"\n[bold cyan]🔍 Elementos de tipo '{tipo_label}': {len(elementos)}[/bold cyan]\n")
    
    for i, elem in enumerate(elementos[:10]):  # Limitar a 10 para no saturar
        content = elem.get('text', '')
        page = elem.get('prov', [{}])[0].get('page_no', '?')
        console.print(f"[yellow]{i+1}.[/yellow] (Pág. {page}) {content}")
    
    if len(elementos) > 10:
        console.print(f"\n[dim]... y {len(elementos) - 10} más[/dim]")


def buscar_texto(doc_dict: dict, query: str):
    """
    Busca texto en el documento
    """
    texts = doc_dict.get('texts', [])
    resultados = []
    
    for text in texts:
        content = text.get('text', '')
        if query.lower() in content.lower():
            resultados.append(text)
    
    console.print(f"\n[bold cyan]🔍 Resultados de búsqueda para '{query}': {len(resultados)}[/bold cyan]\n")
    
    for i, res in enumerate(resultados[:10]):
        content = res.get('text', '')
        page = res.get('prov', [{}])[0].get('page_no', '?')
        label = res.get('label', 'unknown')
        
        # Resaltar la query en el texto
        highlighted = content.replace(
            query, 
            f"[bold yellow]{query}[/bold yellow]"
        )
        
        console.print(f"[yellow]{i+1}.[/yellow] (Pág. {page}) [{label}]")
        console.print(f"   {highlighted}\n")


if __name__ == "__main__":
    import sys
    
    # Obtener PDF de los argumentos o usar el default
    if len(sys.argv) > 1:
        pdf_file = sys.argv[1]
    else:
        pdf_file = "data/03 NORMA G.030 DERECHOS Y RESPONSABILIDADES - RM N°341-2018-VIVIENDA.pdf"
    
    if not Path(pdf_file).exists():
        console.print(f"[bold red]❌ Error:[/bold red] No se encontró el archivo {pdf_file}")
        sys.exit(1)
    
    # Analizar el PDF
    doc_dict = analizar_pdf_detallado(pdf_file)
    
    # Menú interactivo (opcional)
    console.print("\n[bold green]✨ Análisis completado![/bold green]")
    console.print("\n[dim]Puedes usar las funciones adicionales:[/dim]")
    console.print("[dim]  - listar_elementos_por_tipo(doc_dict, 'section_header')[/dim]")
    console.print("[dim]  - buscar_texto(doc_dict, 'tu búsqueda')[/dim]")
    
    # Ejemplos de uso
    # listar_elementos_por_tipo(doc_dict, 'section_header')
    # buscar_texto(doc_dict, 'responsabilidades')

