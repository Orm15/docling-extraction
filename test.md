# 🏗️ Modelo de Base de Datos Escalable - Multi-Proyecto

## 📋 Arquitectura General

### Stack Tecnológico
- **Backend**: Python + FastAPI
- **Frontend**: TypeScript + React
- **Base de Datos Operativa**: Firebase Firestore (tiempo real, transacciones)
- **Base de Datos Analítica**: Google BigQuery (reportes, analytics, historial)
- **Sincronización**: Firestore → BigQuery (streaming o batch)

### Estrategia de Datos

```
┌─────────────────────────────────────────────────────────┐
│                    ARQUITECTURA DE DATOS                │
└─────────────────────────────────────────────────────────┘

Firestore (Operacional)              BigQuery (Analítico)
├── Transacciones en tiempo real     ├── Historial completo
├── Consultas rápidas                 ├── Reportes complejos
├── Validaciones en tiempo real       ├── Analytics avanzados
└── Escrituras frecuentes             └── Lecturas masivas
```

---

## 🎯 Workflow y Orden de Entidades

### Secuencia de Creación (Workflow)

```
PASO 1: Generar Proyecto
    ↓
PASO 2: Asignar Partidas de Control (Diccionario)
    ↓
PASO 3: Listar Ingreso de Stock a Inventario
    ↓
PASO 4: Asignar Lista de Trabajadores
    ↓
PASO 5: Generar Registro de Préstamo y Devolución
```

**Importante**: Este orden define las dependencias entre entidades.

---

## 📊 MODELO DE DATOS COMPLETO

### Jerarquía de Entidades

```
1. PROYECTOS (Raíz)
   │
   ├── 2. PARTIDAS (Por proyecto)
   │
   ├── 3. INVENTARIO (Por proyecto)
   │   └── 3.1. LOTES (Por item)
   │
   ├── 4. TRABAJADORES (Asignados a proyecto)
   │
   └── 5. MOVIMIENTOS (Por proyecto)
       ├── 5.1. PRÉSTAMOS
       │   └── 5.1.1. DEVOLUCIONES (Por préstamo)
       └── 5.2. INGRESOS
```

---

## 🗂️ ENTIDADES Y ATRIBUTOS DETALLADOS

### 1. PROYECTOS (Paso 1)

#### Firestore: `proyectos/{proyectoId}`
#### BigQuery: `proyectos`

```typescript
interface Proyecto {
  // Identificación
  id: string;                    // UUID o código único
  codigo: string;                // Código del proyecto (ej: "PRJ-2024-001")
  nombre: string;                // Nombre del proyecto
  descripcion?: string;          // Descripción opcional
  
  // Estado y Fechas
  estado: 'activo' | 'pausado' | 'finalizado' | 'cancelado';
  fechaInicio: Timestamp;
  fechaFin?: Timestamp;          // Fecha estimada o real de finalización
  fechaCreacion: Timestamp;
  fechaActualizacion: Timestamp;
  
  // Ubicación
  ubicacion: {
    ciudad: string;
    direccion: string;
    coordenadas?: {
      latitud: number;
      longitud: number;
    };
    region?: string;
    pais: string;                // Default: "Perú"
  };
  
  // Configuración
  configuracion: {
    monedaDefault: 'PEN' | 'USD' | 'EUR';
    zonaHoraria: string;        // Default: "America/Lima"
    formatoFecha: string;        // Default: "DD/MM/YYYY"
    puntoReordenDefault: number; // Stock mínimo por defecto
  };
  
  // Almacenes del Proyecto
  almacenes: {
    id: string;
    codigo: string;
    nombre: string;
    ubicacion: string;
    responsableId?: string;      // ID del usuario responsable
    estado: 'activo' | 'inactivo';
    fechaCreacion: Timestamp;
  }[];
  
  // Metadata
  metadata: {
    creadoPor: string;          // userId
    ultimaModificacionPor?: string;
    version: number;            // Para control de versiones
    tags?: string[];            // Para búsqueda y filtrado
  };
  
  // Estadísticas (calculadas)
  estadisticas?: {
    totalTrabajadores: number;
    totalItems: number;
    totalPrestamos: number;
    totalDevoluciones: number;
    valorInventario: number;
    ultimaActualizacion: Timestamp;
  };
}
```

**Índices Firestore:**
- `estado` (ascending)
- `fechaCreacion` (descending)
- `ubicacion.ciudad` (ascending)

**Tabla BigQuery:**
```sql
CREATE TABLE proyectos (
  id STRING,
  codigo STRING,
  nombre STRING,
  descripcion STRING,
  estado STRING,
  fecha_inicio TIMESTAMP,
  fecha_fin TIMESTAMP,
  fecha_creacion TIMESTAMP,
  fecha_actualizacion TIMESTAMP,
  ciudad STRING,
  direccion STRING,
  latitud FLOAT64,
  longitud FLOAT64,
  moneda_default STRING,
  zona_horaria STRING,
  creado_por STRING,
  -- ... más campos
) PARTITION BY DATE(fecha_creacion);
```

---

### 2. PARTIDAS (Paso 2)

#### Firestore: `proyectos/{proyectoId}/partidas/{partidaId}`
#### BigQuery: `partidas`

```typescript
interface Partida {
  // Identificación
  id: string;                    // UUID
  codigo: string;                // Código de partida (ej: "PART-001")
  nombre: string;                // Nombre de la partida
  descripcion?: string;
  
  // Relación con Proyecto
  proyectoId: string;            // Referencia al proyecto
  
  // Categorización
  categoria: string;             // Categoría de la partida
  subcategoria?: string;
  tipo: 'obra' | 'servicio' | 'suministro' | 'otro';
  
  // Estado
  estado: 'activa' | 'pausada' | 'finalizada' | 'cancelada';
  fechaInicio?: Timestamp;
  fechaFin?: Timestamp;
  
  // Presupuesto (opcional)
  presupuesto?: {
    monto: number;
    moneda: string;
    tipoCambio?: number;
  };
  
  // Metadata
  fechaCreacion: Timestamp;
  fechaActualizacion: Timestamp;
  creadoPor: string;            // userId
  
  // Estadísticas (calculadas)
  estadisticas?: {
    totalPrestamos: number;
    totalConsumido: number;     // Cantidad
    valorConsumido: number;     // Valor en moneda
    ultimaActualizacion: Timestamp;
  };
}
```

**Índices Firestore:**
- `proyectoId` + `estado` (composite)
- `categoria` (ascending)
- `fechaCreacion` (descending)

**Tabla BigQuery:**
```sql
CREATE TABLE partidas (
  id STRING,
  codigo STRING,
  nombre STRING,
  proyecto_id STRING,
  categoria STRING,
  tipo STRING,
  estado STRING,
  fecha_creacion TIMESTAMP,
  fecha_actualizacion TIMESTAMP,
  creado_por STRING,
  -- ... más campos
) PARTITION BY DATE(fecha_creacion)
CLUSTER BY proyecto_id, estado;
```

---

### 3. INVENTARIO (Paso 3)

#### Firestore: `proyectos/{proyectoId}/inventario/{itemId}`
#### BigQuery: `inventario`

```typescript
interface ItemInventario {
  // Identificación
  id: string;                    // ID del item (referencia al catálogo)
  itemCatalogoId: string;        // Referencia al catálogo global
  
  // Relación con Proyecto
  proyectoId: string;
  almacenId: string;             // Almacén donde está ubicado
  
  // Stock
  stockActual: number;           // Cantidad actual disponible
  stockMaximo: number;           // Capacidad máxima
  stockMinimo: number;           // Punto de reorden
  puntoReorden: number;          // Alerta de reorden
  
  // Costos
  costoUnitario: number;         // Costo promedio o último
  costoUnitarioPromedio?: number; // Costo promedio ponderado
  moneda: string;               // Moneda del costo
  
  // Unidad de Medida
  unidadMedida: string;         // "saco", "kg", "unidad", etc.
  
  // Estado
  estado: 'activo' | 'inactivo' | 'agotado' | 'sobrestock';
  
  // Fechas
  fechaCreacion: Timestamp;
  fechaUltimaActualizacion: Timestamp;
  fechaUltimoMovimiento?: Timestamp;
  
  // Lotes (subcolección)
  lotes?: Lote[];
  
  // Metadata
  observaciones?: string;
  ubicacionFisica?: string;     // Ubicación física en almacén
}
```

#### 3.1. LOTES (Subcolección)

#### Firestore: `proyectos/{proyectoId}/inventario/{itemId}/lotes/{loteId}`
#### BigQuery: `lotes`

```typescript
interface Lote {
  // Identificación
  id: string;                    // UUID
  numeroLote: string;            // Número de lote (ej: "LOTE-2024-001")
  
  // Relaciones
  proyectoId: string;
  itemId: string;
  ingresoId?: string;            // Referencia al ingreso que creó el lote
  
  // Cantidad
  cantidadInicial: number;       // Cantidad al crear el lote
  cantidadDisponible: number;    // Cantidad disponible actual
  cantidadConsumida: number;      // Cantidad ya consumida
  
  // Costos
  costoUnitario: number;         // Costo por unidad del lote
  valorTotal: number;            // costoUnitario * cantidadInicial
  moneda: string;
  tipoCambio?: number;           // Si la moneda es diferente a la del proyecto
  
  // Fechas
  fechaIngreso: Timestamp;       // Fecha de ingreso al inventario
  fechaVencimiento?: Timestamp; // Si aplica (materiales perecederos)
  fechaCreacion: Timestamp;
  
  // Origen
  ordenCompra?: string;          // Número de orden de compra
  proveedor?: string;            // Nombre del proveedor
  factura?: string;              // Número de factura
  
  // Estado
  estado: 'disponible' | 'agotado' | 'vencido' | 'reservado';
  
  // Trazabilidad
  rawRowId?: string;             // Referencia a datos originales
  usuarioId: string;             // Usuario que creó el lote
}
```

**Índices Firestore:**
- `proyectoId` + `itemId` (composite)
- `estado` (ascending)
- `fechaIngreso` (ascending) - Para FIFO
- `fechaVencimiento` (ascending) - Para alertas

**Tabla BigQuery:**
```sql
CREATE TABLE inventario (
  id STRING,
  item_catalogo_id STRING,
  proyecto_id STRING,
  almacen_id STRING,
  stock_actual FLOAT64,
  stock_maximo FLOAT64,
  stock_minimo FLOAT64,
  costo_unitario FLOAT64,
  moneda STRING,
  unidad_medida STRING,
  estado STRING,
  fecha_creacion TIMESTAMP,
  fecha_ultima_actualizacion TIMESTAMP,
  -- ... más campos
) PARTITION BY DATE(fecha_creacion)
CLUSTER BY proyecto_id, item_catalogo_id;

CREATE TABLE lotes (
  id STRING,
  numero_lote STRING,
  proyecto_id STRING,
  item_id STRING,
  cantidad_inicial FLOAT64,
  cantidad_disponible FLOAT64,
  costo_unitario FLOAT64,
  fecha_ingreso TIMESTAMP,
  fecha_vencimiento TIMESTAMP,
  estado STRING,
  -- ... más campos
) PARTITION BY DATE(fecha_ingreso)
CLUSTER BY proyecto_id, item_id;
```

---

### 4. TRABAJADORES (Paso 4)

#### Firestore: `catalogos/trabajadores/{trabajadorId}` (Global)
#### Firestore: `proyectos/{proyectoId}/trabajadores/{trabajadorId}` (Asignación)
#### BigQuery: `trabajadores` y `trabajadores_proyectos`

```typescript
interface Trabajador {
  // Identificación
  id: string;                    // DNI o ID único
  dni: string;                   // DNI (8 dígitos)
  codigoQR: string;              // Código QR (12 dígitos)
  
  // Datos Personales
  nombres: string;
  apellidos: string;
  nombreCompleto: string;        // Calculado: nombres + apellidos
  tipoDocumento: 'DNI' | 'CE' | 'PASAPORTE';
  
  // Contacto
  celular?: string;
  email?: string;
  direccion?: string;
  
  // Laboral
  cargo: string;                 // "Obrero", "Maestro", etc.
  categoria: string;             // "Oficial", "Ayudante", etc.
  especialidad?: string;         // "Albañil", "Carpintero", etc.
  
  // Estado
  estado: 'activo' | 'inactivo' | 'suspendido';
  fechaIngreso: Timestamp;       // Fecha de ingreso a la empresa
  fechaBaja?: Timestamp;         // Si está inactivo
  
  // Asignaciones a Proyectos
  proyectos: string[];           // Array de proyectoIds donde está asignado
  
  // Metadata
  fechaCreacion: Timestamp;
  fechaActualizacion: Timestamp;
  creadoPor: string;            // userId
}
```

#### Asignación a Proyecto

#### Firestore: `proyectos/{proyectoId}/trabajadores/{trabajadorId}`

```typescript
interface TrabajadorProyecto {
  // Relaciones
  trabajadorId: string;          // Referencia al catálogo
  proyectoId: string;
  
  // Asignación
  fechaAsignacion: Timestamp;
  fechaFinAsignacion?: Timestamp;
  estado: 'activo' | 'finalizado' | 'transferido';
  
  // Rol en el Proyecto
  rol?: string;                  // "Obrero", "Encargado", etc.
  partidaAsignada?: string;     // Partida principal asignada
  
  // Metadata
  asignadoPor: string;          // userId
  observaciones?: string;
}
```

**Índices Firestore:**
- `codigoQR` (ascending) - Para búsqueda rápida
- `dni` (ascending)
- `estado` (ascending)
- `proyectos` (array-contains) - Para buscar por proyecto

**Tabla BigQuery:**
```sql
CREATE TABLE trabajadores (
  id STRING,
  dni STRING,
  codigo_qr STRING,
  nombres STRING,
  apellidos STRING,
  nombre_completo STRING,
  cargo STRING,
  categoria STRING,
  estado STRING,
  fecha_ingreso TIMESTAMP,
  fecha_creacion TIMESTAMP,
  -- ... más campos
) PARTITION BY DATE(fecha_creacion)
CLUSTER BY estado, cargo;

CREATE TABLE trabajadores_proyectos (
  trabajador_id STRING,
  proyecto_id STRING,
  fecha_asignacion TIMESTAMP,
  fecha_fin_asignacion TIMESTAMP,
  estado STRING,
  -- ... más campos
) PARTITION BY DATE(fecha_asignacion)
CLUSTER BY proyecto_id, trabajador_id;
```

---

### 5. MOVIMIENTOS (Paso 5)

#### 5.1. PRÉSTAMOS

#### Firestore: `proyectos/{proyectoId}/movimientos/prestamos/{prestamoId}`
#### BigQuery: `prestamos`

```typescript
interface Prestamo {
  // Identificación
  id: string;                    // UUID
  
  // Relaciones
  proyectoId: string;
  trabajadorId: string;          // Referencia al catálogo
  itemId: string;                // Referencia al inventario del proyecto
  almacenId: string;
  partidaId?: string;            // Referencia a partida
  encargadoId?: string;           // Referencia a encargado
  subcontratistaId?: string;     // Referencia a subcontratista
  
  // Cantidades
  cantidad: number;              // Cantidad prestada
  cantidadPendiente: number;     // Cantidad aún pendiente de devolver
  cantidadDevuelta: number;      // Cantidad ya devuelta (calculada)
  unidadMedida: string;
  
  // Estado
  estado: 'Activo' | 'Parcialmente Devuelto' | 'Devuelto' | 'Cancelado';
  
  // Fechas
  fechaHoraPrestamo: Timestamp;
  fechaHoraDevolucion?: Timestamp; // Fecha de devolución total
  fechaLimiteDevolucion?: Timestamp; // Si aplica
  
  // Información Adicional
  vale?: string;                 // Número de vale
  observaciones?: string;
  motivo?: string;               // Motivo del préstamo
  
  // Trazabilidad
  usuarioId: string;            // Usuario que registró el préstamo
  fechaCreacion: Timestamp;
  fechaActualizacion: Timestamp;
  
  // Costos (para reportes)
  costoUnitario?: number;       // Costo al momento del préstamo
  valorTotal?: number;           // costoUnitario * cantidad
  
  // Devoluciones (subcolección)
  devoluciones?: Devolucion[];
}
```

#### 5.1.1. DEVOLUCIONES

#### Firestore: `proyectos/{proyectoId}/movimientos/prestamos/{prestamoId}/devoluciones/{devolucionId}`
#### BigQuery: `devoluciones`

```typescript
interface Devolucion {
  // Identificación
  id: string;                    // UUID
  
  // Relaciones
  prestamoId: string;            // Referencia al préstamo
  proyectoId: string;
  trabajadorId: string;
  itemId: string;
  almacenId: string;
  
  // Cantidad
  cantidadDevuelta: number;
  unidadMedida: string;
  
  // Estado del Material
  estadoItem: 'Bueno' | 'Regular' | 'Malo' | 'Perdido';
  esDevolucionTotal: boolean;    // Si completa el préstamo
  
  // Fechas
  fechaHoraDevolucion: Timestamp;
  
  // Información
  observaciones?: string;
  motivo?: string;               // Si hay daño o pérdida
  
  // Trazabilidad
  usuarioId: string;            // Usuario que registró la devolución
  fechaCreacion: Timestamp;
  
  // Costos (para reportes)
  costoUnitario?: number;       // Costo al momento de la devolución
  valorDevuelto?: number;       // costoUnitario * cantidadDevuelta
}
```

#### 5.2. INGRESOS

#### Firestore: `proyectos/{proyectoId}/movimientos/ingresos/{ingresoId}`
#### BigQuery: `ingresos`

```typescript
interface Ingreso {
  // Identificación
  id: string;                    // UUID
  
  // Relaciones
  proyectoId: string;
  itemId: string;                // Referencia al inventario
  almacenId: string;
  loteId?: string;               // Lote creado por este ingreso
  
  // Cantidad
  cantidad: number;
  unidadMedida: string;
  
  // Costos
  precioUnitario: number;
  valorTotal: number;            // precioUnitario * cantidad
  moneda: string;
  tipoCambio?: number;          // Si la moneda es diferente
  
  // Origen
  tipo: 'manual' | 'excel' | 'pdf' | 'api';
  ordenCompra?: string;
  proveedor?: string;
  factura?: string;
  guiaRemision?: string;
  
  // Fechas
  fechaHoraIngreso: Timestamp;
  fechaDocumento?: Timestamp;   // Fecha del documento origen
  
  // Trazabilidad
  usuarioId: string;
  fechaCreacion: Timestamp;
  
  // Datos Originales
  rawRowId?: string;            // Referencia a datos originales
  pdfAnalysisId?: string;       // Si vino de análisis de PDF
  
  // Metadata
  observaciones?: string;
  centroCosto?: string;
}
```

**Índices Firestore:**
- `proyectoId` + `estado` (composite) - Para préstamos activos
- `trabajadorId` + `estado` (composite)
- `itemId` + `fechaHoraPrestamo` (composite)
- `partidaId` (ascending)
- `fechaHoraPrestamo` (descending)
- `fechaHoraIngreso` (descending)

**Tabla BigQuery:**
```sql
CREATE TABLE prestamos (
  id STRING,
  proyecto_id STRING,
  trabajador_id STRING,
  item_id STRING,
  partida_id STRING,
  cantidad FLOAT64,
  cantidad_pendiente FLOAT64,
  estado STRING,
  fecha_hora_prestamo TIMESTAMP,
  fecha_hora_devolucion TIMESTAMP,
  costo_unitario FLOAT64,
  valor_total FLOAT64,
  usuario_id STRING,
  -- ... más campos
) PARTITION BY DATE(fecha_hora_prestamo)
CLUSTER BY proyecto_id, trabajador_id, estado;

CREATE TABLE devoluciones (
  id STRING,
  prestamo_id STRING,
  proyecto_id STRING,
  cantidad_devuelta FLOAT64,
  estado_item STRING,
  fecha_hora_devolucion TIMESTAMP,
  -- ... más campos
) PARTITION BY DATE(fecha_hora_devolucion)
CLUSTER BY prestamo_id, proyecto_id;

CREATE TABLE ingresos (
  id STRING,
  proyecto_id STRING,
  item_id STRING,
  cantidad FLOAT64,
  precio_unitario FLOAT64,
  valor_total FLOAT64,
  tipo STRING,
  fecha_hora_ingreso TIMESTAMP,
  -- ... más campos
) PARTITION BY DATE(fecha_hora_ingreso)
CLUSTER BY proyecto_id, item_id;
```

---

## 📚 CATÁLOGOS GLOBALES

### Items (Materiales/Equipos/Herramientas)

#### Firestore: `catalogos/items/{itemId}`
#### BigQuery: `items_catalogo`

```typescript
interface ItemCatalogo {
  // Identificación
  id: string;                    // Código único del material
  codigo: string;                // Código SKU o interno
  nombre: string;
  descripcion?: string;
  
  // Categorización
  tipo: 'Consumible' | 'Herramienta' | 'Equipo' | 'Material';
  categoria: string;             // "Construcción", "Electricidad", etc.
  subcategoria?: string;
  
  // Unidad de Medida
  unidadBase: string;            // "saco", "kg", "unidad", etc.
  unidadesAlternativas?: {       // Conversiones
    unidad: string;
    factor: number;              // Factor de conversión
  }[];
  
  // Especificaciones
  marca?: string;
  modelo?: string;
  especificaciones?: Record<string, any>; // JSON flexible
  
  // Imágenes
  imagenes?: string[];           // URLs de imágenes
  
  // Estado
  estado: 'activo' | 'inactivo' | 'descontinuado';
  
  // Metadata
  fechaCreacion: Timestamp;
  fechaActualizacion: Timestamp;
  creadoPor: string;
}
```

### Encargados

#### Firestore: `catalogos/encargados/{encargadoId}`
#### BigQuery: `encargados`

```typescript
interface Encargado {
  id: string;
  codigo: string;
  nombre: string;
  cargo: string;
  estado: 'activo' | 'inactivo';
  proyectos: string[];           // Proyectos asignados
  fechaCreacion: Timestamp;
}
```

### Subcontratistas

#### Firestore: `catalogos/subcontratistas/{subcontratistaId}`
#### BigQuery: `subcontratistas`

```typescript
interface Subcontratista {
  id: string;
  ruc: string;
  razonSocial: string;
  nombreComercial?: string;
  contacto: {
    telefono?: string;
    email?: string;
    direccion?: string;
  };
  estado: 'activo' | 'inactivo';
  proyectos: string[];           // Proyectos donde trabaja
  fechaCreacion: Timestamp;
}
```

---

## 🔄 SINCRONIZACIÓN FIRESTORE → BIGQUERY

### Estrategia de Sincronización

1. **Streaming (Tiempo Real)**
   - Usar Cloud Functions triggers
   - Sincronizar inmediatamente después de escritura
   - Para datos críticos de reportes

2. **Batch (Programado)**
   - Ejecutar cada hora o diariamente
   - Para datos históricos masivos
   - Optimizar costos

### Cloud Function Example

```typescript
// functions/syncToBigQuery.ts
export const syncPrestamoToBigQuery = functions.firestore
  .document('proyectos/{proyectoId}/movimientos/prestamos/{prestamoId}')
  .onWrite(async (change, context) => {
    const prestamo = change.after.data();
    const bigquery = new BigQuery();
    
    await bigquery
      .dataset('materiales')
      .table('prestamos')
      .insert([{
        ...prestamo,
        proyecto_id: context.params.proyectoId,
        id: context.params.prestamoId,
        fecha_sincronizacion: new Date()
      }]);
  });
```

---

## 🔍 CONSULTAS OPTIMIZADAS

### Consultas Frecuentes en Firestore

1. **Préstamos activos de un proyecto**
```typescript
const prestamosActivos = await getDocs(
  query(
    collection(db, 'proyectos', proyectoId, 'movimientos', 'prestamos'),
    where('estado', 'in', ['Activo', 'Parcialmente Devuelto']),
    orderBy('fechaHoraPrestamo', 'desc')
  )
);
```

2. **Stock bajo mínimo**
```typescript
const stockBajo = await getDocs(
  query(
    collection(db, 'proyectos', proyectoId, 'inventario'),
    where('stockActual', '<=', 'stockMinimo'),
    where('estado', '==', 'activo')
  )
);
```

### Consultas Analíticas en BigQuery

1. **Consumo por partida (último mes)**
```sql
SELECT 
  p.partida_id,
  pt.nombre as partida_nombre,
  SUM(p.cantidad) as total_consumido,
  SUM(p.valor_total) as valor_consumido
FROM `materiales.prestamos` p
JOIN `materiales.partidas` pt ON p.partida_id = pt.id
WHERE p.fecha_hora_prestamo >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 MONTH)
  AND p.proyecto_id = @proyecto_id
GROUP BY p.partida_id, pt.nombre
ORDER BY valor_consumido DESC;
```

2. **Reporte FIFO por proyecto**
```sql
WITH lotes_ordenados AS (
  SELECT 
    l.*,
    ROW_NUMBER() OVER (
      PARTITION BY l.item_id 
      ORDER BY l.fecha_ingreso ASC
    ) as orden_fifo
  FROM `materiales.lotes` l
  WHERE l.proyecto_id = @proyecto_id
    AND l.estado = 'disponible'
)
SELECT 
  p.id as prestamo_id,
  p.item_id,
  p.cantidad,
  l.costo_unitario,
  l.cantidad_disponible,
  l.numero_lote
FROM `materiales.prestamos` p
JOIN lotes_ordenados l ON p.item_id = l.item_id
WHERE p.proyecto_id = @proyecto_id
  AND p.estado = 'Activo'
ORDER BY p.fecha_hora_prestamo ASC, l.orden_fifo ASC;
```

---

## ✅ INTEGRIDAD Y TRAZABILIDAD

### Reglas de Integridad

1. **Referencial**
   - No eliminar proyecto si tiene movimientos
   - No eliminar item si tiene stock
   - Validar trabajador existe antes de préstamo

2. **Transaccional**
   - Préstamo y actualización de stock en transacción
   - Devolución y actualización de préstamo en transacción
   - Ingreso y creación de lote en transacción

3. **Auditoría**
   - Todos los cambios tienen `usuarioId` y `timestamp`
   - Historial completo en BigQuery
   - Raw rows preservados para auditoría

---

## 📊 RESUMEN DE ENTIDADES

| Entidad | Firestore Path | BigQuery Table | Prioridad |
|---------|---------------|----------------|-----------|
| Proyectos | `proyectos/{id}` | `proyectos` | 1 |
| Partidas | `proyectos/{id}/partidas/{id}` | `partidas` | 2 |
| Inventario | `proyectos/{id}/inventario/{id}` | `inventario` | 3 |
| Lotes | `proyectos/{id}/inventario/{id}/lotes/{id}` | `lotes` | 3.1 |
| Trabajadores | `catalogos/trabajadores/{id}` | `trabajadores` | 4 |
| Trabajadores-Proyecto | `proyectos/{id}/trabajadores/{id}` | `trabajadores_proyectos` | 4.1 |
| Préstamos | `proyectos/{id}/movimientos/prestamos/{id}` | `prestamos` | 5 |
| Devoluciones | `proyectos/{id}/movimientos/prestamos/{id}/devoluciones/{id}` | `devoluciones` | 5.1 |
| Ingresos | `proyectos/{id}/movimientos/ingresos/{id}` | `ingresos` | 5.2 |
| Items Catálogo | `catalogos/items/{id}` | `items_catalogo` | Global |
| Encargados | `catalogos/encargados/{id}` | `encargados` | Global |
| Subcontratistas | `catalogos/subcontratistas/{id}` | `subcontratistas` | Global |

---

**Versión**: 1.0  
**Fecha**: 2024  
**Autor**: Sistema de Control de Materiales Escalable

