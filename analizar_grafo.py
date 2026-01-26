"""
Analiza el JSON jerárquico y muestra información útil para grafos
"""
import json
from pathlib import Path
from collections import Counter, defaultdict
from rich.console import Console
from rich.table import Table
from rich.tree import Tree

console = Console()


def cargar_json_jerarquico(ruta: str):
    """Carga el JSON jerárquico"""
    with open(ruta, 'r', encoding='utf-8') as f:
        return json.load(f)


def analizar_estructura(data: dict):
    """Analiza la estructura del grafo"""
    console.print("\n[bold cyan]📊 ANÁLISIS DE ESTRUCTURA[/bold cyan]\n")
    
    # Información del documento
    doc = data['documento']
    console.print(f"[yellow]Documento:[/yellow] {doc['nombre']}")
    console.print(f"[yellow]Páginas:[/yellow] {doc['total_paginas']}")
    
    # Estadísticas generales
    stats = data['estadisticas']
    console.print(f"\n[green]Total de nodos:[/green] {stats['total_nodos']}")
    console.print(f"[green]Total de relaciones:[/green] {stats['total_relaciones']}")
    console.print(f"[green]Nodos raíz:[/green] {stats['nodos_raiz']}")
    console.print(f"[green]Nodos hoja:[/green] {stats['nodos_hoja']}")
    
    # Tabla de tipos
    table = Table(title="Distribución por Tipo de Nodo")
    table.add_column("Tipo", style="cyan")
    table.add_column("Cantidad", justify="right", style="magenta")
    table.add_column("Porcentaje", justify="right", style="green")
    
    total = stats['total_nodos']
    for tipo, cantidad in sorted(stats['nodos_por_tipo'].items(), key=lambda x: x[1], reverse=True):
        porcentaje = (cantidad / total) * 100
        table.add_row(tipo, str(cantidad), f"{porcentaje:.1f}%")
    
    console.print()
    console.print(table)


def analizar_jerarquia(data: dict):
    """Analiza la jerarquía y profundidad del grafo"""
    console.print("\n[bold cyan]🌳 ANÁLISIS DE JERARQUÍA[/bold cyan]\n")
    
    nodos = data['nodos']
    
    # Calcular profundidades
    def calcular_profundidad(nodo_id, nodos_dict):
        nodo = nodos_dict.get(nodo_id)
        if not nodo or nodo['parent_id'] is None:
            return 0
        return 1 + calcular_profundidad(nodo['parent_id'], nodos_dict)
    
    nodos_dict = {n['id']: n for n in nodos}
    profundidades = {n['id']: calcular_profundidad(n['id'], nodos_dict) for n in nodos}
    
    # Profundidad máxima
    max_prof = max(profundidades.values())
    console.print(f"[yellow]Profundidad máxima del grafo:[/yellow] {max_prof}")
    
    # Distribución por profundidad
    dist_prof = Counter(profundidades.values())
    
    table = Table(title="Nodos por Nivel de Profundidad")
    table.add_column("Profundidad", justify="right", style="cyan")
    table.add_column("Cantidad", justify="right", style="magenta")
    
    for prof in sorted(dist_prof.keys()):
        table.add_row(str(prof), str(dist_prof[prof]))
    
    console.print()
    console.print(table)
    
    # Nodos con más hijos
    nodos_con_hijos = [(n['id'], len(n['children_ids']), n['type'], n['content'][:50]) 
                       for n in nodos if n['children_ids']]
    nodos_con_hijos.sort(key=lambda x: x[1], reverse=True)
    
    console.print(f"\n[yellow]Top 10 nodos con más hijos:[/yellow]")
    for i, (nodo_id, num_hijos, tipo, contenido) in enumerate(nodos_con_hijos[:10], 1):
        console.print(f"  {i}. [cyan]ID {nodo_id}[/cyan] ({tipo}): {num_hijos} hijos - {contenido}...")


def analizar_por_pagina(data: dict):
    """Analiza distribución por página"""
    console.print("\n[bold cyan]📄 ANÁLISIS POR PÁGINA[/bold cyan]\n")
    
    nodos = data['nodos']
    stats = data['estadisticas']
    
    # Crear tabla
    table = Table(title="Nodos por Página")
    table.add_column("Página", justify="right", style="cyan")
    table.add_column("Nodos", justify="right", style="magenta")
    table.add_column("% del Total", justify="right", style="green")
    
    total = stats['total_nodos']
    for pagina in sorted(stats['nodos_por_pagina'].keys(), key=int):
        cantidad = stats['nodos_por_pagina'][pagina]
        porcentaje = (cantidad / total) * 100
        table.add_row(str(pagina), str(cantidad), f"{porcentaje:.1f}%")
    
    console.print(table)


def buscar_nodos(data: dict, query: str = None, tipo: str = None, pagina: int = None):
    """Busca nodos según criterios"""
    console.print("\n[bold cyan]🔍 BÚSQUEDA DE NODOS[/bold cyan]\n")
    
    nodos = data['nodos']
    resultados = nodos
    
    # Filtrar por query
    if query:
        resultados = [n for n in resultados if query.lower() in n['content'].lower()]
        console.print(f"[yellow]Filtro texto:[/yellow] '{query}'")
    
    # Filtrar por tipo
    if tipo:
        resultados = [n for n in resultados if n['type'] == tipo]
        console.print(f"[yellow]Filtro tipo:[/yellow] {tipo}")
    
    # Filtrar por página
    if pagina:
        resultados = [n for n in resultados if n['page'] == pagina]
        console.print(f"[yellow]Filtro página:[/yellow] {pagina}")
    
    console.print(f"\n[green]Resultados encontrados:[/green] {len(resultados)}\n")
    
    # Mostrar primeros 10
    for i, nodo in enumerate(resultados[:10], 1):
        console.print(f"{i}. [cyan]ID {nodo['id']}[/cyan] ({nodo['type']}) - Pág. {nodo['page']}")
        console.print(f"   {nodo['content'][:100]}...")
        console.print()
    
    if len(resultados) > 10:
        console.print(f"[dim]... y {len(resultados) - 10} más[/dim]")
    
    return resultados


def visualizar_arbol_seccion(data: dict, nodo_id: int, max_depth: int = 3):
    """Visualiza un sub-árbol desde un nodo"""
    console.print(f"\n[bold cyan]🌳 ÁRBOL DESDE NODO {nodo_id}[/bold cyan]\n")
    
    nodos_dict = {n['id']: n for n in data['nodos']}
    
    def construir_tree(nodo_id, tree_node, depth=0):
        if depth >= max_depth:
            return
        
        nodo = nodos_dict.get(nodo_id)
        if not nodo:
            return
        
        for child_id in nodo['children_ids']:
            child = nodos_dict[child_id]
            content_preview = child['content'][:60] if child['content'] else '[sin contenido]'
            child_label = f"[{child['type']}] {content_preview}... (ID: {child_id})"
            child_tree = tree_node.add(child_label)
            construir_tree(child_id, child_tree, depth + 1)
    
    # Nodo raíz
    nodo_raiz = nodos_dict.get(nodo_id)
    if not nodo_raiz:
        console.print(f"[red]Nodo {nodo_id} no encontrado[/red]")
        return
    
    tree = Tree(f"[bold]{nodo_raiz['type']}[/bold]: {nodo_raiz['content'][:80]}...")
    construir_tree(nodo_id, tree)
    
    console.print(tree)


def obtener_ruta_a_raiz(data: dict, nodo_id: int):
    """Obtiene la ruta desde un nodo hasta la raíz"""
    console.print(f"\n[bold cyan]🔗 RUTA DESDE NODO {nodo_id} A RAÍZ[/bold cyan]\n")
    
    nodos_dict = {n['id']: n for n in data['nodos']}
    ruta = []
    
    nodo_actual = nodos_dict.get(nodo_id)
    if not nodo_actual:
        console.print(f"[red]Nodo {nodo_id} no encontrado[/red]")
        return []
    
    while nodo_actual:
        ruta.insert(0, nodo_actual)
        if nodo_actual['parent_id'] is None:
            break
        nodo_actual = nodos_dict.get(nodo_actual['parent_id'])
    
    # Mostrar ruta
    for i, nodo in enumerate(ruta):
        indent = "  " * i
        arrow = "└─> " if i > 0 else ""
        console.print(f"{indent}{arrow}[cyan]ID {nodo['id']}[/cyan] ({nodo['type']}): {nodo['content'][:60]}...")
    
    console.print(f"\n[yellow]Longitud de la ruta:[/yellow] {len(ruta)} nodos")
    
    return ruta


def exportar_para_networkx(data: dict, output_path: str = "output/grafo_networkx.py"):
    """Genera código para crear el grafo en NetworkX"""
    codigo = '''"""
Código generado automáticamente para crear el grafo en NetworkX
"""
import networkx as nx
import json

# Cargar datos
with open('{}', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Crear grafo dirigido
G = nx.DiGraph()

# Agregar nodos
for nodo in data['nodos']:
    G.add_node(
        nodo['id'],
        type=nodo['type'],
        content=nodo['content'],
        page=nodo['page'],
        level=nodo['level'],
        bbox=str(nodo['bbox'])
    )

# Agregar aristas
for rel in data['relaciones']:
    G.add_edge(
        rel['parent_id'],
        rel['child_id'],
        parent_type=rel['parent_type'],
        child_type=rel['child_type']
    )

# Información básica
print(f"Nodos: {{G.number_of_nodes()}}")
print(f"Aristas: {{G.number_of_edges()}}")
print(f"Densidad: {{nx.density(G):.4f}}")

# Nodos más conectados (más hijos)
degree_dict = dict(G.out_degree())
top_nodes = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)[:10]
print("\\nTop 10 nodos con más hijos:")
for node_id, degree in top_nodes:
    node_data = G.nodes[node_id]
    print(f"  ID {{node_id}}: {{degree}} hijos - {{node_data['type']}} - {{node_data['content'][:50]}}...")

# Guardar para análisis posterior
# nx.write_gexf(G, 'grafo.gexf')  # Para Gephi
# nx.write_graphml(G, 'grafo.graphml')
'''.format(data['documento']['nombre'] + '_jerarquico.json')
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(codigo)
    
    console.print(f"\n[green]✅ Código NetworkX exportado a:[/green] {output_path}")


if __name__ == "__main__":
    import sys
    
    # Buscar archivo JSON jerárquico
    json_files = list(Path("output").glob("*_jerarquico.json"))
    
    if not json_files:
        console.print("[red]❌ No se encontraron archivos JSON jerárquicos en output/[/red]")
        console.print("\nEjecuta primero: [cyan]python generar_json_jerarquico.py[/cyan]")
        sys.exit(1)
    
    # Usar el primer archivo encontrado o el especificado
    if len(sys.argv) > 1:
        archivo = sys.argv[1]
    else:
        archivo = str(json_files[0])
    
    console.print(f"[bold green]📂 Cargando:[/bold green] {archivo}\n")
    
    # Cargar datos
    data = cargar_json_jerarquico(archivo)
    
    # Realizar análisis
    analizar_estructura(data)
    analizar_jerarquia(data)
    analizar_por_pagina(data)
    
    # Ejemplos de búsqueda
    # buscar_nodos(data, query="responsabilidad")
    # buscar_nodos(data, tipo="section_header")
    # buscar_nodos(data, pagina=1)
    
    # Visualizar árbol de un nodo con hijos
    nodos_con_hijos = [n for n in data['nodos'] if n['children_ids']]
    if nodos_con_hijos:
        primer_nodo = nodos_con_hijos[0]
        visualizar_arbol_seccion(data, primer_nodo['id'], max_depth=2)
    
    # Exportar código NetworkX
    exportar_para_networkx(data)
    
    console.print("\n[bold green]✨ Análisis completado![/bold green]")




