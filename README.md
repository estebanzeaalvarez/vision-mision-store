# Visión Misión Store — E-commerce & Automatización Contraentrega (Colombia)

Tienda de dropshipping enfocada en **hogar y organización** para el mercado colombiano bajo modelo **pago contraentrega**, combinando un frontend dinámico en HTML/Tailwind con un agente local en Python + Ollama (`Llama3`) para filtrar candidatos, generar copy comercial y rotar el catálogo automáticamente cada 3 días.

## Propuesta de Valor y Caso de Uso (Portafolio)

- **Operación de bajo mantenimiento ("hands-off"):** separación entre productos candidatos (`candidatos_dropi.json`), inventario aprobado (`productos_dropi.json`) y catálogo analizado (`catalogo_analizado.json`).
- **Filtrado inteligente y copy comercial:** evaluación de viabilidad y redacción persuasiva asistida por modelo local vía Ollama (`agente_dropi.py`), exportando reportes legibles (`reporte_dropi.txt`).
- **Experiencia de compra orientada a conversión en Colombia:** carrito lateral con formulario contraentrega (departamento, ciudad, dirección, WhatsApp), vista rápida de producto, rastreo de guía y vitrina con **rotación cada 3 días** + **cortina continua de Best Sellers**.

## Arquitectura del Proyecto

- `index.html` — Vitrine frontend con Tailwind CSS, renderizado dinámico desde `catalogo_analizado.json`, rotación por ciclo de 3 días y cortina animada de Best Sellers.
- `agente_dropi.py` — Script en Python para importar candidatos, validar viabilidad/margen y generar el catálogo analizado.
- `candidatos_dropi.json` — Entrada de productos candidatos a evaluar.
- `productos_dropi.json` — Registro de productos aprobados.
- `catalogo_analizado.json` — Salida estructurada consumida por el frontend.
- `reporte_dropi.txt` — Resumen textual de la ejecución del agente.
- `generar_contexto.py` — Generador automático de `CONTEXTO_PROYECTO.md` para auditorías rápidas del estado del repo y del pipeline.
- `GUIA_OPERACION.txt` — Referencia rápida de comandos cotidianos.

## Puesta en Marcha Local

1. **Levantar servidor HTTP local** (necesario para que `index.html` cargue `catalogo_analizado.json` vía `fetch` sin bloqueos de archivo local):
   - Comando: `py -m http.server 8000`
   - Abrir en navegador: `http://localhost:8000`

2. **Ejecutar el agente de importación y análisis:**
   - Comando: `py agente_dropi.py --importar`

3. **Generar snapshot de contexto para auditoría:**
   - Comando: `py generar_contexto.py`

## Stack Técnico

- **Frontend:** HTML5, Tailwind CSS, JavaScript (ES6+), Lucide Icons.
- **Backend / Automatización:** Python 3.12, JSON pipelines, Ollama (`Llama3`).
- **Control de versiones:** Git & GitHub.
