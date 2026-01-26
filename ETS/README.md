# Proyecto ETS - Extracción y Análisis de PDFs

Este proyecto extrae información estructurada de documentos PDF y genera grafos jerárquicos para análisis.

## 📁 Estructura del Proyecto

```
ETS/
├── data/              # Coloca aquí tus PDFs para procesar
├── output/            # Aquí se generan los JSONs y visualizaciones
├── src/               # Código fuente
│   ├── generar_json_jerarquico.py    # Genera JSON jerárquico
│   ├── visualizar_grafo.py           # Crea visualizaciones
│   └── analizar_grafo.py             # Analiza el grafo
└── README.md          # Este archivo
```

## 🚀 Inicio Rápido

### 1. Configurar Variable de Entorno (Windows)

```powershell
$env:HF_HUB_DISABLE_SYMLINKS="1"
```

### 2. Procesar un PDF

Coloca tu PDF en `data/` y ejecuta:

```powershell
cd ETS
uv run python src/generar_json_jerarquico.py data/tu_archivo.pdf
```

Esto generará:
- `output/tu_archivo_jerarquico.json` - JSON con estructura de grafo

### 3. Visualizar el Grafo

```powershell
cd ETS
uv run python src/visualizar_grafo.py
```

Opciones:
1. **Matplotlib** - Imagen PNG estática
2. **Plotly** - HTML interactivo con zoom
3. **PyVis** - HTML interactivo con física (RECOMENDADO)
4. **Gephi** - Exportar para herramienta profesional
5. **Todas** - Genera todas las visualizaciones

### 4. Analizar el Grafo

```powershell
cd ETS
uv run python src/analizar_grafo.py
```

Muestra:
- Estadísticas del documento
- Distribución por tipo de nodo
- Análisis de jerarquía
- Nodos por página

## 📊 Estructura del JSON Generado

El JSON jerárquico contiene:

```json
{
  "documento": {
    "nombre": "nombre_archivo",
    "total_paginas": 12
  },
  "estadisticas": {
    "total_nodos": 215,
    "total_relaciones": 100,
    "nodos_por_tipo": {...}
  },
  "nodos": [
    {
      "id": 0,
      "type": "section_header",
      "content": "Título del documento",
      "level": 1,
      "page": 1,
      "bbox": {...},
      "parent_id": null,
      "children_ids": [5, 6, 7]
    }
  ],
  "relaciones": [
    {
      "parent_id": 0,
      "child_id": 5,
      "parent_type": "section_header",
      "child_type": "text"
    }
  ]
}
```

## 🎯 Tipos de Nodos

- **section_header**: Títulos y encabezados
- **text**: Párrafos de texto
- **list**: Contenedor de lista
- **list_item**: Elemento de lista
- **table**: Tablas
- **picture**: Imágenes
- **page_header**: Encabezados de página

## 🔧 Archivos Generados

### En `output/`:

1. **`archivo_jerarquico.json`** - Grafo estructurado con nodos y relaciones
2. **`grafo_pyvis.html`** - Visualización interactiva (abre en navegador)
3. **`grafo_interactivo.html`** - Visualización Plotly
4. **`grafo_matplotlib.png`** - Imagen estática
5. **`grafo_networkx.py`** - Código Python para análisis avanzado
6. **`grafo.gexf`** - Para importar en Gephi

## 💡 Casos de Uso

### Buscar información específica

```python
from generar_json_jerarquico import convertir_json_existente
import json

# Cargar JSON jerárquico
with open('output/archivo_jerarquico.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Buscar todos los encabezados
headers = [n for n in data['nodos'] if n['type'] == 'section_header']
for h in headers:
    print(f"Página {h['page']}: {h['content']}")

# Buscar por contenido
keyword = "responsabilidad"
resultados = [n for n in data['nodos'] 
              if keyword.lower() in n['content'].lower()]
```

### Análisis con NetworkX

```python
import networkx as nx
import json

# Cargar y crear grafo
with open('output/archivo_jerarquico.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

G = nx.DiGraph()

# Agregar nodos y aristas
for nodo in data['nodos']:
    G.add_node(nodo['id'], **nodo)

for rel in data['relaciones']:
    G.add_edge(rel['parent_id'], rel['child_id'])

# Análisis
print(f"Nodos: {G.number_of_nodes()}")
print(f"Densidad: {nx.density(G)}")

# Nodos más importantes (más conexiones)
centrality = nx.degree_centrality(G)
top = sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:5]
```

## 📚 Próximos Pasos

1. **Procesa tu PDF** en `data/`
2. **Genera el JSON** jerárquico
3. **Visualiza** el grafo en tu navegador
4. **Analiza** la estructura
5. **Exporta** a tu herramienta favorita

## 🛠️ Requisitos

- Python 3.8+
- uv (gestor de paquetes)
- Docling (ya instalado)
- NetworkX, Matplotlib, Plotly, PyVis (ya instalados)

## 🆘 Solución de Problemas

### Error de symlinks en Windows
```powershell
$env:HF_HUB_DISABLE_SYMLINKS="1"
```

### El grafo es muy grande
- Usa PyVis que permite zoom y pan
- Filtra por tipo de nodo
- Exporta a Gephi para análisis profesional

### No se ven las conexiones
- Verifica que el PDF tenga estructura jerárquica
- Algunos nodos pueden estar aislados
- Usa el análisis para entender la distribución

## 📖 Documentación Completa

Ver `../README.md` y `../ESTRUCTURA_JSON.md` en el directorio raíz para documentación completa.

