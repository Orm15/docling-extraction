"""
Visualiza el grafo jerárquico de diferentes formas
Requiere: pip install networkx matplotlib plotly pyvis
"""
import json
import networkx as nx
from pathlib import Path


def cargar_grafo(json_path: str):
    """Carga el grafo desde el JSON jerárquico"""
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Crear grafo dirigido
    G = nx.DiGraph()
    
    # Agregar nodos
    for nodo in data['nodos']:
        G.add_node(
            nodo['id'],
            type=nodo['type'],
            content=nodo['content'][:50] if nodo['content'] else '',
            page=nodo['page'],
            level=nodo['level']
        )
    
    # Agregar aristas
    for rel in data['relaciones']:
        G.add_edge(rel['parent_id'], rel['child_id'])
    
    return G, data


def visualizar_matplotlib(G, output_file='output/grafo_matplotlib.png'):
    """
    Visualización básica con Matplotlib
    Buena para grafos pequeños/medianos
    """
    import matplotlib.pyplot as plt
    
    print("📊 Generando visualización con Matplotlib...")
    
    # Crear figura grande
    plt.figure(figsize=(20, 16))
    
    # Layout jerárquico
    try:
        pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    except:
        pos = nx.random_layout(G, seed=42)
    
    # Colores por tipo de nodo
    tipos_unicos = list(set(nx.get_node_attributes(G, 'type').values()))
    color_map = {tipo: i for i, tipo in enumerate(tipos_unicos)}
    colors = [color_map[G.nodes[node]['type']] for node in G.nodes()]
    
    # Dibujar
    nx.draw(
        G, pos,
        node_color=colors,
        cmap=plt.cm.Set3,
        node_size=300,
        with_labels=True,
        labels={node: f"{node}\n{G.nodes[node]['type'][:4]}" for node in G.nodes()},
        font_size=6,
        font_weight='bold',
        arrows=True,
        arrowsize=10,
        edge_color='gray',
        alpha=0.7
    )
    
    plt.title("Grafo de Documento - Estructura Jerárquica", fontsize=16, fontweight='bold')
    
    # Leyenda
    legend_elements = [plt.Line2D([0], [0], marker='o', color='w', 
                                 markerfacecolor=plt.cm.Set3(color_map[tipo]), 
                                 markersize=10, label=tipo)
                      for tipo in tipos_unicos]
    plt.legend(handles=legend_elements, loc='upper left', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✅ Guardado en: {output_file}")
    
    # Mostrar
    plt.show()


def visualizar_plotly(G, data, output_file='output/grafo_interactivo.html'):
    """
    Visualización interactiva con Plotly
    Permite zoom, pan, hover
    """
    import plotly.graph_objects as go
    
    print("📊 Generando visualización interactiva con Plotly...")
    
    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)
    
    # Crear aristas
    edge_trace = []
    for edge in G.edges():
        x0, y0 = pos[edge[0]]
        x1, y1 = pos[edge[1]]
        edge_trace.append(
            go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=0.5, color='#888'),
                hoverinfo='none',
                showlegend=False
            )
        )
    
    # Crear nodos
    node_x = []
    node_y = []
    node_text = []
    node_color = []
    
    tipos_unicos = list(set(nx.get_node_attributes(G, 'type').values()))
    color_map = {tipo: i for i, tipo in enumerate(tipos_unicos)}
    
    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        
        node_data = G.nodes[node]
        texto = (f"ID: {node}<br>"
                f"Tipo: {node_data['type']}<br>"
                f"Página: {node_data['page']}<br>"
                f"Contenido: {node_data['content']}")
        node_text.append(texto)
        node_color.append(color_map[node_data['type']])
    
    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode='markers+text',
        text=[str(n) for n in G.nodes()],
        textposition='top center',
        textfont=dict(size=8),
        hovertext=node_text,
        hoverinfo='text',
        marker=dict(
            size=15,
            color=node_color,
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(
                title="Tipo de Nodo",
                tickvals=list(range(len(tipos_unicos))),
                ticktext=tipos_unicos,
                thickness=15,
                len=0.5
            ),
            line=dict(width=2, color='white')
        )
    )
    
    # Crear figura
    fig = go.Figure(data=edge_trace + [node_trace])
    
    fig.update_layout(
        title=dict(
            text=f"Grafo Interactivo: {data['documento']['nombre']}",
            font=dict(size=16)
        ),
        showlegend=False,
        hovermode='closest',
        margin=dict(b=20, l=5, r=5, t=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=800
    )
    
    fig.write_html(output_file)
    print(f"✅ Guardado en: {output_file}")
    print(f"   Abre el archivo HTML en tu navegador para interactuar")
    
    # Abrir en navegador
    import webbrowser
    webbrowser.open('file://' + str(Path(output_file).absolute()))


def visualizar_pyvis(G, data, output_file='output/grafo_pyvis.html'):
    """
    Visualización interactiva con PyVis
    Physics-based, muy interactiva
    """
    from pyvis.network import Network
    
    print("📊 Generando visualización con PyVis...")
    
    # Crear red
    net = Network(
        height='800px',
        width='100%',
        directed=True,
        bgcolor='#ffffff',
        font_color='black'
    )
    
    # Configurar física
    net.set_options('''
    {
        "physics": {
            "enabled": true,
            "stabilization": {
                "iterations": 200
            },
            "barnesHut": {
                "gravitationalConstant": -8000,
                "springLength": 150,
                "springConstant": 0.04
            }
        },
        "nodes": {
            "font": {
                "size": 12
            }
        },
        "edges": {
            "arrows": {
                "to": {
                    "enabled": true,
                    "scaleFactor": 0.5
                }
            },
            "smooth": {
                "type": "continuous"
            }
        }
    }
    ''')
    
    # Colores por tipo
    tipo_colores = {
        'section_header': '#FF6B6B',
        'text': '#4ECDC4',
        'list': '#45B7D1',
        'list_item': '#96CEB4',
        'page_header': '#FFEAA7',
        'table': '#DFE6E9',
        'picture': '#A29BFE'
    }
    
    # Agregar nodos
    for node in G.nodes():
        node_data = G.nodes[node]
        tipo = node_data['type']
        color = tipo_colores.get(tipo, '#95A5A6')
        
        titulo = (f"ID: {node}\n"
                 f"Tipo: {tipo}\n"
                 f"Página: {node_data['page']}\n"
                 f"Contenido: {node_data['content']}")
        
        # Tamaño según número de hijos
        num_hijos = G.out_degree(node)
        size = 20 + (num_hijos * 3)
        
        net.add_node(
            node,
            label=f"{node}",
            title=titulo,
            color=color,
            size=size,
            font={'size': 10}
        )
    
    # Agregar aristas
    for edge in G.edges():
        net.add_edge(edge[0], edge[1])
    
    # Guardar
    net.save_graph(output_file)
    print(f"✅ Guardado en: {output_file}")
    print(f"   Abre el archivo HTML en tu navegador para interactuar")
    
    # Abrir en navegador
    import webbrowser
    webbrowser.open('file://' + str(Path(output_file).absolute()))


def exportar_gephi(G, output_file='output/grafo.gexf'):
    """
    Exporta a formato GEXF para abrir en Gephi
    Gephi es una herramienta profesional de visualización de grafos
    """
    print("📊 Exportando a formato GEXF para Gephi...")
    
    nx.write_gexf(G, output_file)
    
    print(f"✅ Guardado en: {output_file}")
    print(f"   Descarga Gephi desde: https://gephi.org/")
    print(f"   Abre el archivo .gexf en Gephi para visualización profesional")


def visualizar_subgrafo_por_tipo(G, data, tipo_nodo='section_header', output_file='output/subgrafo_headers.html'):
    """
    Visualiza solo un tipo de nodo y sus relaciones
    """
    from pyvis.network import Network
    
    print(f"📊 Generando subgrafo de tipo '{tipo_nodo}'...")
    
    # Filtrar nodos
    nodos_filtrados = [n for n in G.nodes() if G.nodes[n]['type'] == tipo_nodo]
    
    if not nodos_filtrados:
        print(f"⚠️  No se encontraron nodos de tipo '{tipo_nodo}'")
        return
    
    # Crear subgrafo
    subG = G.subgraph(nodos_filtrados).copy()
    
    # Si no hay conexiones, agregar todos como nodos independientes
    if subG.number_of_edges() == 0:
        print(f"   Los nodos de tipo '{tipo_nodo}' no tienen conexiones entre sí")
    
    # Visualizar con PyVis
    net = Network(height='600px', width='100%', directed=True)
    
    for node in subG.nodes():
        node_data = subG.nodes[node]
        net.add_node(
            node,
            label=f"{node}\n{node_data['content'][:30]}",
            title=node_data['content'],
            size=25
        )
    
    for edge in subG.edges():
        net.add_edge(edge[0], edge[1])
    
    net.save_graph(output_file)
    print(f"✅ Guardado en: {output_file}")


if __name__ == "__main__":
    import sys
    
    # Buscar JSON jerárquico
    json_files = list(Path("output").glob("*_jerarquico.json"))
    
    if not json_files:
        print("❌ No se encontraron archivos JSON jerárquicos")
        print("Ejecuta primero: python generar_json_jerarquico.py")
        sys.exit(1)
    
    json_file = str(json_files[0])
    print(f"📂 Cargando: {json_file}\n")
    
    # Cargar grafo
    G, data = cargar_grafo(json_file)
    
    print(f"📊 Grafo cargado:")
    print(f"   • Nodos: {G.number_of_nodes()}")
    print(f"   • Aristas: {G.number_of_edges()}\n")
    
    # Menú de opciones
    print("🎨 Opciones de visualización:")
    print("  1. Matplotlib (imagen PNG)")
    print("  2. Plotly (HTML interactivo)")
    print("  3. PyVis (HTML interactivo con física)")
    print("  4. Exportar a Gephi (GEXF)")
    print("  5. Todas las anteriores")
    
    opcion = input("\nElige una opción (1-5): ").strip()
    
    if opcion == '1' or opcion == '5':
        try:
            visualizar_matplotlib(G)
        except Exception as e:
            print(f"⚠️  Error en Matplotlib: {e}")
    
    if opcion == '2' or opcion == '5':
        try:
            visualizar_plotly(G, data)
        except Exception as e:
            print(f"⚠️  Error en Plotly: {e}")
    
    if opcion == '3' or opcion == '5':
        try:
            visualizar_pyvis(G, data)
        except Exception as e:
            print(f"⚠️  Error en PyVis: {e}")
    
    if opcion == '4' or opcion == '5':
        try:
            exportar_gephi(G)
        except Exception as e:
            print(f"⚠️  Error en Gephi: {e}")
    
    print("\n✨ ¡Visualización completada!")




