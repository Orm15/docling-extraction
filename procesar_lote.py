"""
Script para procesar múltiples PDFs en lote con Docling
Procesa todos los PDFs de una carpeta y genera sus correspondientes JSONs
"""
import json
from pathlib import Path
from docling.document_converter import DocumentConverter
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
import time

console = Console()


def procesar_pdfs_en_lote(carpeta_input: str = "data", carpeta_output: str = "output"):
    """
    Procesa todos los PDFs de una carpeta y guarda los resultados en JSON, Markdown y HTML
    
    Args:
        carpeta_input: Carpeta donde están los PDFs
        carpeta_output: Carpeta donde se guardarán los resultados
    """
    input_path = Path(carpeta_input)
    output_path = Path(carpeta_output)
    output_path.mkdir(exist_ok=True)
    
    # Buscar todos los PDFs
    pdfs = list(input_path.glob("*.pdf"))
    
    if not pdfs:
        console.print(f"[bold red]❌ No se encontraron PDFs en {carpeta_input}[/bold red]")
        return
    
    console.print(f"\n[bold cyan]📁 Encontrados {len(pdfs)} PDFs para procesar[/bold cyan]\n")
    
    # Crear el convertidor (una sola vez, reutilizable)
    converter = DocumentConverter()
    
    # Estadísticas
    resultados = []
    errores = []
    
    # Procesar cada PDF con barra de progreso
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console
    ) as progress:
        
        task = progress.add_task("[cyan]Procesando PDFs...", total=len(pdfs))
        
        for pdf_file in pdfs:
            pdf_name = pdf_file.stem
            progress.update(task, description=f"[cyan]Procesando: {pdf_name[:40]}...")
            
            try:
                # Medir tiempo
                inicio = time.time()
                
                # Convertir
                result = converter.convert(str(pdf_file))
                doc_dict = result.document.export_to_dict()
                
                # Guardar JSON
                json_path = output_path / f"{pdf_name}_docling.json"
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(doc_dict, f, ensure_ascii=False, indent=2)
                
                # Guardar Markdown
                markdown_content = result.document.export_to_markdown()
                md_path = output_path / f"{pdf_name}_docling.md"
                with open(md_path, 'w', encoding='utf-8') as f:
                    f.write(markdown_content)
                
                # Guardar HTML
                try:
                    html_content = result.document.export_to_html()
                    html_path = output_path / f"{pdf_name}_docling.html"
                    with open(html_path, 'w', encoding='utf-8') as f:
                        f.write(html_content)
                except:
                    pass
                
                tiempo_transcurrido = time.time() - inicio
                
                # Guardar estadísticas
                resultados.append({
                    'archivo': pdf_name,
                    'tiempo': tiempo_transcurrido,
                    'paginas': len(doc_dict.get('pages', [])),
                    'textos': len(doc_dict.get('texts', [])),
                    'tablas': len(doc_dict.get('tables', [])),
                    'imagenes': len(doc_dict.get('pictures', []))
                })
                
            except Exception as e:
                errores.append({
                    'archivo': pdf_name,
                    'error': str(e)
                })
            
            progress.update(task, advance=1)
    
    # Mostrar resultados
    console.print("\n[bold green]✅ Procesamiento completado![/bold green]\n")
    
    if resultados:
        # Tabla de resultados exitosos
        table = Table(title="📊 Resultados del Procesamiento", show_header=True)
        table.add_column("Archivo", style="cyan", no_wrap=False, width=40)
        table.add_column("Tiempo", style="yellow", justify="right")
        table.add_column("Págs", style="magenta", justify="right")
        table.add_column("Textos", style="green", justify="right")
        table.add_column("Tablas", style="blue", justify="right")
        table.add_column("Imgs", style="red", justify="right")
        
        for res in resultados:
            table.add_row(
                res['archivo'][:37] + "..." if len(res['archivo']) > 40 else res['archivo'],
                f"{res['tiempo']:.1f}s",
                str(res['paginas']),
                str(res['textos']),
                str(res['tablas']),
                str(res['imagenes'])
            )
        
        console.print(table)
        
        # Estadísticas generales
        tiempo_total = sum(r['tiempo'] for r in resultados)
        console.print(f"\n[bold cyan]📈 Resumen:[/bold cyan]")
        console.print(f"  • PDFs procesados exitosamente: [green]{len(resultados)}[/green]")
        console.print(f"  • Tiempo total: [yellow]{tiempo_total:.1f}s[/yellow]")
        console.print(f"  • Tiempo promedio: [yellow]{tiempo_total/len(resultados):.1f}s[/yellow]")
        console.print(f"  • Archivos generados: [green]{len(resultados) * 3}[/green] (JSON, MD, HTML)")
    
    if errores:
        console.print(f"\n[bold red]❌ Errores ({len(errores)}):[/bold red]")
        for err in errores:
            console.print(f"  • {err['archivo']}: {err['error']}")
    
    console.print(f"\n[bold green]💾 Resultados guardados en:[/bold green] {output_path}")


if __name__ == "__main__":
    import sys
    
    # Permitir especificar carpetas por argumentos
    carpeta_in = sys.argv[1] if len(sys.argv) > 1 else "data"
    carpeta_out = sys.argv[2] if len(sys.argv) > 2 else "output"
    
    console.print("[bold cyan]🚀 Iniciando procesamiento en lote con Docling...[/bold cyan]")
    procesar_pdfs_en_lote(carpeta_in, carpeta_out)
    console.print("\n[bold green]✨ ¡Proceso completado![/bold green]")

