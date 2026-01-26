# Estructura del JSON Jerárquico

## 📊 Descripción

El script `generar_json_jerarquico.py` convierte el JSON de Docling en una estructura jerárquica optimizada para crear grafos de conocimiento.

## 🎯 Estructura del JSON Generado

```json
{
  "documento": {
    "nombre": "nombre_del_archivo",
    "schema": "DoclingDocument",
    "version": "1.8.0",
    "origen": { ... },
    "total_paginas": 12
  },
  
  "estadisticas": {
    "total_nodos": 215,
    "total_relaciones": 100,
    "nodos_por_tipo": {
      "section_header": 24,
      "text": 74,
      "list_item": 100,
      "page_header": 2,
      "list": 15
    },
    "nodos_por_nivel": { ... },
    "nodos_por_pagina": { ... },
    "nodos_raiz": 115,
    "nodos_hoja": 200
  },
  
  "nodos": [ ... ],  // Array de todos los nodos
  "relaciones": [ ... ],  // Array de relaciones padre-hijo
  "arbol_jerarquico": { ... }  // Árbol anidado visual
}
```

## 📦 Estructura de un Nodo

Cada nodo contiene:

```json
{
  "id": 0,                    // ID único numérico
  "ref": "#/texts/0",         // Referencia original en JSON de Docling
  "type": "section_header",   // Tipo de elemento
  "content": "NORMA G.030",   // Contenido textual
  "level": 1,                 // Nivel jerárquico (1, 2, 3...)
  "page": 1,                  // Número de página
  "bbox": {                   // Coordenadas en el PDF
    "l": 250.25,
    "t": 764.54,
    "r": 349.09,
    "b": 751.94,
    "coord_origin": "BOTTOMLEFT"
  },
  "parent_id": null,          // ID del nodo padre (null si es raíz)
  "children_ids": [5, 6, 7],  // IDs de nodos hijos
  "metadata": {
    "has_children": true,
    "char_count": 11
  }
}
```

## 🔗 Estructura de una Relación

Cada relación define un vínculo padre-hijo:

```json
{
  "parent_id": 208,
  "child_id": 115,
  "parent_type": "list",
  "child_type": "list_item"
}
```

## 🎭 Tipos de Nodos

- **`section_header`**: Encabezados de sección (títulos, subtítulos)
- **`text`**: Párrafos y texto normal
- **`list`**: Contenedor de lista
- **`list_item`**: Elemento individual de lista
- **`page_header`**: Encabezado de página
- **`table`**: Tabla (con metadata `num_rows`, `num_cols`)
- **`picture`**: Imagen

## 🚀 Uso

### 1. Procesar PDF directamente

```bash
$env:HF_HUB_DISABLE_SYMLINKS="1"
uv run python generar_json_jerarquico.py archivo.pdf
```

### 2. Convertir JSON de Docling existente

```bash
uv run python generar_json_jerarquico.py archivo_docling.json
```

### 3. Usar en código Python

```python
from generar_json_jerarquico import procesar_pdf_a_jerarquico, convertir_json_existente

# Desde PDF
estructura = procesar_pdf_a_jerarquico("documento.pdf")

# Desde JSON de Docling
estructura = convertir_json_existente("documento_docling.json")

# Acceder a los datos
nodos = estructura['nodos']
relaciones = estructura['relaciones']
stats = estructura['estadisticas']
```

## 📈 Preparado para Grafos

La estructura está optimizada para crear grafos:

### Para NetworkX (Python)

```python
import networkx as nx
import json

# Cargar JSON
with open('output/documento_jerarquico.json', 'r', encoding='utf-8') as f:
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
        level=nodo['level']
    )

# Agregar aristas (relaciones)
for rel in data['relaciones']:
    G.add_edge(
        rel['parent_id'],
        rel['child_id'],
        parent_type=rel['parent_type'],
        child_type=rel['child_type']
    )

# Análisis
print(f"Nodos: {G.number_of_nodes()}")
print(f"Aristas: {G.number_of_edges()}")
print(f"Densidad: {nx.density(G)}")
```

### Para Neo4j (Cypher)

```cypher
// Cargar nodos
LOAD CSV WITH HEADERS FROM 'file:///nodos.csv' AS row
CREATE (n:DocumentNode {
  id: toInteger(row.id),
  type: row.type,
  content: row.content,
  page: toInteger(row.page),
  level: toInteger(row.level)
})

// Cargar relaciones
LOAD CSV WITH HEADERS FROM 'file:///relaciones.csv' AS row
MATCH (parent:DocumentNode {id: toInteger(row.parent_id)})
MATCH (child:DocumentNode {id: toInteger(row.child_id)})
CREATE (parent)-[:HAS_CHILD {
  parent_type: row.parent_type,
  child_type: row.child_type
}]->(child)
```

### Para Gephi / Graphviz

El formato está listo para exportar a formatos como:
- **GEXF** (Gephi)
- **DOT** (Graphviz)
- **GraphML**
- **CSV** (nodos.csv + relaciones.csv)

## 💡 Atributos Personalizables

Puedes modificar `generar_json_jerarquico.py` para:

1. **Agregar más metadata**: Modificar `_extraer_info_elemento()`
2. **Filtrar tipos de nodos**: Excluir `page_header`, etc.
3. **Cambiar estructura**: Ajustar `construir_estructura()`
4. **Agregar análisis**: Calcular más estadísticas

### Ejemplo de personalización

```python
# En _extraer_info_elemento(), agregar:
return {
    'text': elemento.get('text', ''),
    'label': elemento.get('label', tipo_base),
    'level': elemento.get('level'),
    'page_no': page_info.get('page_no'),
    'bbox': page_info.get('bbox'),
    # NUEVOS ATRIBUTOS:
    'char_count': len(elemento.get('text', '')),
    'word_count': len(elemento.get('text', '').split()),
    'has_numbers': any(c.isdigit() for c in elemento.get('text', '')),
    'custom_tag': 'importante' if 'articulo' in elemento.get('text', '').lower() else 'normal'
}
```

## 🎯 Ventajas de esta Estructura

1. ✅ **IDs numéricos**: Facilita referencias en grafos
2. ✅ **Relaciones explícitas**: Array separado de relaciones
3. ✅ **Metadata completa**: Página, bbox, tipo, nivel
4. ✅ **Bidireccional**: Parent_id y children_ids
5. ✅ **Estadísticas**: Análisis automático incluido
6. ✅ **Origen trazable**: Mantiene referencia al JSON original
7. ✅ **Listo para grafo**: Sin procesamiento adicional necesario

## 📝 Próximos Pasos para Grafo

1. **Visualización**: Usar NetworkX + Matplotlib o Plotly
2. **Análisis de grafos**: Centralidad, comunidades, caminos
3. **Exportación**: Convertir a formato de tu herramienta preferida
4. **Enriquecimiento**: Agregar NLP, entidades, relaciones semánticas
5. **Consultas**: Implementar búsquedas por grafo

## 🔍 Ejemplo de Consulta

```python
# Encontrar todos los list_items de una página específica
list_items_pagina_3 = [
    nodo for nodo in estructura['nodos']
    if nodo['type'] == 'list_item' and nodo['page'] == 3
]

# Encontrar todos los hijos de un nodo
def obtener_hijos(nodo_id, estructura):
    nodo = next(n for n in estructura['nodos'] if n['id'] == nodo_id)
    return [
        next(n for n in estructura['nodos'] if n['id'] == child_id)
        for child_id in nodo['children_ids']
    ]

# Construir ruta desde raíz hasta un nodo
def obtener_ruta(nodo_id, estructura):
    ruta = []
    nodo_actual = next(n for n in estructura['nodos'] if n['id'] == nodo_id)
    
    while nodo_actual:
        ruta.insert(0, nodo_actual)
        if nodo_actual['parent_id'] is None:
            break
        nodo_actual = next(
            (n for n in estructura['nodos'] if n['id'] == nodo_actual['parent_id']),
            None
        )
    
    return ruta
```




