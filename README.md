# Visión Misión Store — E-commerce & Automatización Contraentrega (Colombia)

Tienda de dropshipping enfocada en **hogar y organización** para el mercado colombiano bajo modelo **pago contraentrega**, combinando un frontend dinámico en HTML/Tailwind con un agente local en Python + Ollama (`Llama3`) para filtrar candidatos, generar copy comercial y rotar el catálogo automáticamente cada 3 días.

- **Sitio en vivo (GitHub Pages):** https://estebanzeaalvarez.github.io/vision-mision-store/
- **Repositorio:** https://github.com/estebanzeaalvarez/vision-mision-store

## Propuesta de Valor y Caso de Uso (Portafolio)

- **Operación de bajo mantenimiento ("hands-off"):** separación entre productos candidatos (`candidatos_dropi.json`), inventario aprobado (`productos_dropi.json`) y catálogo analizado (`catalogo_analizado.json`).
- **Filtrado inteligente y copy comercial:** evaluación de viabilidad y redacción persuasiva asistida por modelo local vía Ollama (`agente_dropi.py`), exportando reportes legibles (`reporte_dropi.txt`).
- **Experiencia de compra orientada a conversión en Colombia:** carrito lateral con formulario contraentrega (departamento, ciudad, dirección, WhatsApp), vista rápida de producto, rastreo de guía y vitrina con **rotación cada 3 días** + **cortina continua de Best Sellers**.

## Detalle Técnico del Desarrollo

### 1. Pipeline de Datos y Agente (`agente_dropi.py`)
- **Etapas JSON desacopladas:** los candidatos ingresan en `candidatos_dropi.json`, pasan por evaluación de viabilidad/margen y análisis con **Ollama (`Llama3`)**, y se consolidan en `productos_dropi.json` y `catalogo_analizado.json` junto con un resumen en `reporte_dropi.txt`.
- **Ventaja técnica:** evita mezclar datos crudos con el catálogo listo para producción y permite auditar o re-ejecutar el análisis sin tocar el frontend.

### 2. Frontend Dinámico y Rotación (`index.html`)
- **Carga asíncrona del catálogo:** consume `catalogo_analizado.json` mediante `fetch` (requiere servidor HTTP como `py -m http.server 8000` en local para evitar bloqueos de origen/CORS al abrir `file://`).
- **Rotación cada 3 días:** calcula ventanas temporales de 3 días para rotar qué productos destacan en la vitrina principal sin intervención manual constante.
- **Cortina de Best Sellers:** muestra productos destacados en un carrusel/cortina continua con acceso a vista rápida y carrito contraentrega.

### 3. Auditoría y Trazabilidad (`generar_contexto.py` y `GUIA_OPERACION.txt`)
- `generar_contexto.py` inspecciona el directorio, lee el estado de Git (`status -sb` y últimos commits) y cuenta registros en los JSON para generar `CONTEXTO_PROYECTO.md`.
- `GUIA_OPERACION.txt` centraliza los comandos diarios de servidor local, agente, auditoría y sincronización con GitHub.

## Arquitectura de Archivos

- `index.html` — Vitrine frontend con Tailwind CSS, carga de catálogo, rotación de 3 días y cortina de Best Sellers.
- `agente_dropi.py` — Importación, reglas/evaluación de viabilidad con Ollama (`Llama3`) y generación de catálogo/reporte.
- `candidatos_dropi.json` — Lote inicial de productos candidatos.
- `productos_dropi.json` — Inventario aprobado.
- `catalogo_analizado.json` — Catálogo estructurado consumido por `index.html`.
- `reporte_dropi.txt` — Reporte legible de ejecución.
- `generar_contexto.py` — Script de auditoría que genera `CONTEXTO_PROYECTO.md`.
- `GUIA_OPERACION.txt` — Guía rápida de comandos operativos.

## Puesta en Marcha Local

1. **Levantar servidor HTTP local:**
   - Comando: `py -m http.server 8000`
   - Abrir en navegador: `http://localhost:8000`

2. **Ejecutar el agente de importación y análisis:**
   - Comando: `py agente_dropi.py --importar`

3. **Generar snapshot de contexto para auditoría:**
   - Comando: `py generar_contexto.py`

## Stack Técnico

- **Frontend:** HTML5, Tailwind CSS, JavaScript (ES6+), Lucide Icons.
- **Backend / Automatización:** Python, JSON pipelines, Ollama (`Llama3`).
- **Control de versiones y despliegue:** Git, GitHub y GitHub Pages.
