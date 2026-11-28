# CONTEXTO DEL PROYECTO: VISIÓN MISIÓN STORE

- **Fecha de generación:** 2026-11-28 00:22:56
- **Ruta local:** `C:\Users\elzer\OneDrive\Escritorio\vision-mision-store`
- **Propósito:** Tienda de dropshipping automatizada en Colombia enfocada en hogar y organización bajo modelo **contraentrega**, con filtrado de candidatos mediante `agente_dropi.py` (Ollama/Llama3), rotación automática del catálogo cada 3 días y cortina continua de **Best Sellers** en `index.html`.

## Estado de Git

- **Rama y sincronización:** `## main...origin/main
 M README.md`
- **Últimos commits:**
```text
6fab988 docs: agregar readme de portafolio, guia operativa y generador de contexto
055301c feat: agregar agente dropi, rotacion 3 dias, cortina best sellers y catalogo real
5b4a12b Update README with live GitHub Pages URL
eb6f8ce Initial commit: Visión Misión storefront and README
```

## Métricas del Pipeline de Productos

- **Candidatos en `candidatos_dropi.json`:** 0
- **Productos aprobados en `productos_dropi.json`:** 3
- **Productos listos en `catalogo_analizado.json`:** 3

### Catálogo Analizado Actual
- Lámpara LED recargable con sensor de movimiento para clóset ($64900)
- Dispensador automático de jabón líquido sin contacto ($74900)
- Set de bolsas compresoras al vacío para ropa (6 unidades) ($69900)

## Archivos en la Carpeta del Proyecto

- `agente_dropi.py` (13520 bytes)
- `candidatos_dropi.json` (1528 bytes)
- `catalogo_analizado.json` (5561 bytes)
- `CONTEXTO_PROYECTO.md` (1988 bytes)
- `generar_contexto.py` (3566 bytes)
- `GUIA_OPERACION.txt` (1355 bytes)
- `index.html` (57222 bytes)
- `productos_dropi.json` (959 bytes)
- `README.md` (4086 bytes)
- `reporte_dropi.txt` (5527 bytes)

## Comandos Operativos Rápidos

- **Servidor local:** `py -m http.server 8000` -> `http://localhost:8000`
- **Importar y analizar candidatos:** `py agente_dropi.py --importar`
- **Actualizar este contexto:** `py generar_contexto.py`
