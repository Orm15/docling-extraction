# 📄 Extractor de Información EETT - Docling Parser

Sistema de extracción y estructuración de información de Especificaciones Técnicas (EETT) de proyectos de construcción, utilizando **Docling** para procesamiento de PDFs y generación de JSON jerárquico estructurado.

## 🎯 Objetivo

Convertir documentos PDF de Especificaciones Técnicas (EETT) en estructuras JSON jerárquicas que representen fielmente la organización de partidas, sub-partidas, descripciones y atributos, facilitando su análisis, consulta y posterior visualización en grafos.

## ✨ Características Principales

- ✅ **Extracción inteligente con Docling**: Convierte PDFs complejos en Markdown y JSON estructurados
- ✅ **Limpieza automática de cabeceras**: Detecta y elimina cabeceras repetitivas usando análisis de bounding boxes
- ✅ **Parsing jerárquico**: Construye estructura de partidas multinivel basada en códigos numéricos
- ✅ **Separación inteligente**: Distingue nombres, descripciones y atributos de cada partida
- ✅ **Estructura exportable**: JSON optimizado para visualización en grafos y análisis de datos

## 🏗️ Estructura del Proyecto

```
extraccionInformacionRNEdocling/
├── ETS/
│   ├── data/              # PDFs de entrada (EETT)
│   │   └── EETT EST.pdf
│   ├── output/            # Archivos generados
│   │   ├── *_docling.json
│   │   ├── *_docling.md
│   │   └── *_EETT_estructura.json
│   └── src/
│       └── parser_eett.py # Script principal ⭐
├── .venv/                 # Entorno virtual
├── .gitignore
└── README.md
```

## 🔧 Requisitos

- Python 3.10+
- `uv` (package manager)
- Librerías:
  - `docling` - Procesamiento de PDFs
  - Dependencias automáticas de docling (PyTorch, transformers, etc.)

## 📦 Instalación

### 1. Instalar UV (si no lo tienes)

```bash
# Windows (PowerShell)
irm https://astral.sh/uv/install.ps1 | iex

# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Clonar el repositorio

```bash
git clone <tu-repositorio>
cd extraccionInformacionRNEdocling
```

### 3. Crear entorno virtual e instalar dependencias

```bash
uv venv
.\.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

uv pip install docling
```

### 4. Configurar HuggingFace (Windows)

```powershell
$env:HF_HUB_DISABLE_SYMLINKS="1"
```

## 🚀 Uso

### Procesamiento básico

```powershell
# Activar entorno
.\.venv\Scripts\activate

# Configurar HuggingFace (solo Windows)
$env:HF_HUB_DISABLE_SYMLINKS="1"

# Ejecutar parser
cd ETS
python src/parser_eett.py
```

### Personalizar PDF de entrada

Edita `parser_eett.py` en la sección `__main__`:

```python
if __name__ == "__main__":
    pdf_path = Path("data/TU_ARCHIVO.pdf")  # Cambia aquí
    output_dir = Path("output")
    
    parser = EETTParser(pdf_path, output_dir)
    estructura = parser.procesar_pdf()
```

## 🧠 Lógica de Parsing

### 1. **Extracción con Docling**
Docling convierte el PDF en:
- `*_docling.json`: Estructura completa con metadatos, bounding boxes, texto por página
- `*_docling.md`: Versión Markdown limpia del contenido

### 2. **Detección de Cabeceras**
Analiza el JSON de Docling para encontrar textos que:
- Aparecen en **90%+ de las páginas**
- Tienen las **mismas coordenadas bbox** (cabeceras repetitivas)
- Son eliminados del Markdown para evitar ruido

### 3. **Limpieza Inicial**
Busca la primera partida válida con patrón:
```regex
^## (\d{2}(?:\.\d{2})*)\s+(.+)$
Ejemplo: ## 02 ESTRUCTURAS
```
Todo el contenido previo es descartado.

### 4. **Parsing Jerárquico**

#### Identificación de Partidas
```regex
## 02           ESTRUCTURAS                    (nivel 1)
## 02.01        MOVIMIENTO DE TIERRAS          (nivel 2)
## 02.01.01     NIVELACIÓN DE TERRENO          (nivel 3)
## 02.01.01.01  COMPACTACION DE PLATAFORMADO   (nivel 4)
```

La jerarquía se infiere por el **código numérico** (conteo de puntos = nivel).

#### Identificación de Atributos
```regex
Patrón: ^## ([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\s]+)$
```

Atributos comunes:
- `## EQUIPOS`
- `## MATERIALES`
- `## METODOLOGÍA DE EJECUCIÓN`
- `## UNIDAD DE MEDIDA`
- `## MÉTODO DE MEDICIÓN`
- `## FORMA DE PAGO`

#### Separación Nombre vs Descripción
Lógica inteligente que:
1. Remueve "DESCRIPCIÓN" al final del título
2. Busca primera secuencia de **11+ caracteres minúsculos consecutivos** (sin espacios)
3. Separa en `nombre` y `descripcion` en ese punto

Ejemplo:
```
Input:  "COMPACTACION DE PLATAFORMADO Esta partida comprende..."
Output: 
  nombre: "COMPACTACION DE PLATAFORMADO"
  descripcion: "Esta partida comprende..."
```

## 📊 Estructura del JSON de Salida

```json
{
  "nombre_proyecto": "EETT EST",
  "metadata": {
    "total_paginas": 86,
    "fecha_procesamiento": "2.0.0"
  },
  "partidas": [
    {
      "codigo": "02.01.01.01",
      "nombre": "COMPACTACION DE PLATAFORMADO",
      "nivel": 4,
      "descripcion": "Esta partida comprende...",
      "atributos": {
        "EQUIPOS": "- RODILLO VIB...",
        "MATERIALES": "No se requiere...",
        "METODOLOGÍA DE EJECUCIÓN": "Se realizará...",
        "UNIDAD DE MEDIDA": "M2",
        "MÉTODO DE MEDICIÓN": "Área compactada...",
        "FORMA DE PAGO": "Se pagará..."
      },
      "sub_partidas": []
    }
  ]
}
```

## 📈 Estadísticas del Proyecto EETT EST

- **Total páginas**: 86
- **Total partidas**: 154
- **Niveles jerárquicos**: 4
- **Atributos identificados**: ~6 por partida
- **Tiempo de procesamiento**: ~2-3 minutos (primera ejecución con descarga de modelos)

## 🔍 Validación

El script incluye validación automática que muestra:
```
✅ ANÁLISIS COMPLETADO
📊 Total partidas procesadas: 154
📄 Total páginas: 86
💾 Archivo guardado: output/EETT EST_EETT_estructura.json
```

## 🐛 Solución de Problemas

### Error: `OSError: [WinError 1314]` (Symlinks)
```powershell
$env:HF_HUB_DISABLE_SYMLINKS="1"
```

### Error: `ModuleNotFoundError: No module named 'docling'`
```bash
# Verificar que estás en el entorno correcto
.\.venv\Scripts\activate
uv pip install docling
```

### Error: `UnicodeEncodeError` (emojis en consola)
El script ya maneja esto automáticamente con `sys.stdout.buffer.write`.

### Parsing incorrecto
- Verifica que el PDF siga la estructura estándar de EETT
- Revisa los patrones regex en `parser_eett.py` si tu formato varía
- Ajusta el umbral de detección de cabeceras (línea `if frecuencia >= umbral`)

## 🎯 Próximos Pasos

- [ ] Visualización en grafos con NetworkX/Pyvis
- [ ] Exportación a Neo4j para consultas graph-based
- [ ] API REST para consulta de partidas
- [ ] Interfaz web para visualización interactiva
- [ ] Procesamiento batch de múltiples EETT

## 📝 Licencia

MIT

## 👨‍💻 Autor

Desarrollado para automatizar el análisis de Especificaciones Técnicas de proyectos de construcción.

---

**¿Necesitas ayuda?** Abre un issue o revisa el código en `ETS/src/parser_eett.py` 🚀
