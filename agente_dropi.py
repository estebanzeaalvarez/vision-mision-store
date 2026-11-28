import json
import os
import re
import sys
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3:latest"
ARCHIVO_PRODUCTOS = "productos_dropi.json"
ARCHIVO_REPORTE = "reporte_dropi.txt"
ARCHIVO_CATALOGO_WEB = "catalogo_analizado.json"

def preguntar_agente(prompt: str) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()
    return response.json().get("response", "").strip()

def calcular_margen_cop(precio_venta: int, costo_proveedor: int, envio: int = 14000, pauta_estimada: int = 15000) -> dict:
    utilidad_neta = precio_venta - costo_proveedor - envio - pauta_estimada
    margen_pct = round((utilidad_neta / precio_venta) * 100, 1) if precio_venta > 0 else 0
    return {
        "utilidad_neta": utilidad_neta,
        "margen_pct": margen_pct
    }

def extraer_veredicto(texto_reporte: str) -> str:
    match = re.search(r"\b(APROBADO|REVISAR|DESCARTAR)\b", texto_reporte.upper())
    return match.group(1) if match else "REVISAR"

def construir_tabla_resumen(catalogo_exportable: list[dict]) -> str:
    lineas = [
        "=" * 88,
        "RESUMEN FINANCIERO DEL LOTE - VISIÓN MISIÓN (COLOMBIA)",
        "=" * 88,
        f"{'#':<3} | {'Producto':<42} | {'Utilidad':<13} | {'Margen':<7} | {'Veredicto'}",
        "-" * 88
    ]
    for item in catalogo_exportable:
        nombre_corto = item["nombre"][:39] + "..." if len(item["nombre"]) > 42 else item["nombre"]
        utilidad_str = f"${item['utilidad_neta_cop']:,}"
        margen_str = f"{item['margen_pct']}%"
        lineas.append(
            f"{item['id']:<3} | {nombre_corto:<42} | {utilidad_str:<13} | {margen_str:<7} | {item['veredicto']}"
        )
    lineas.append("=" * 88 + "\n")
    return "\n".join(lineas)

def analizar_producto(nombre: str, categoria: str, precio_venta: int, costo_proveedor: int, envio: int = 14000, pauta_estimada: int = 15000, notas_proveedor: str = "") -> str:
    numeros = calcular_margen_cop(precio_venta, costo_proveedor, envio, pauta_estimada)
    prompt = f"""
Eres un analista de e-commerce y dropshipping contraentrega en Colombia para la tienda "Visión Misión".
Analiza este producto de forma clara, directa y práctica en español:

- Producto: {nombre}
- Categoría: {categoria}
- Precio de venta al cliente: ${precio_venta:,} COP
- Costo proveedor: ${costo_proveedor:,} COP
- Envío estimado: ${envio:,} COP
- Pauta/CPA estimado: ${pauta_estimada:,} COP
- Utilidad neta estimada: ${numeros['utilidad_neta']:,} COP ({numeros['margen_pct']}%)
- Notas de proveedor/stock: {notas_proveedor or "Sin notas"}

Entrega exactamente:
1. Veredicto (APROBADO, REVISAR o DESCARTAR) y por qué en 2 líneas.
2. Riesgos de devolución o contraentrega en Colombia.
3. Título persuasivo + 3 viñetas de beneficio para la tienda.
""".strip()
    return preguntar_agente(prompt)

def cargar_productos(ruta_json: str = ARCHIVO_PRODUCTOS) -> list[dict]:
    if not os.path.exists(ruta_json):
        return []
    with open(ruta_json, "r", encoding="utf-8-sig") as f:
        datos = json.load(f)
    if not isinstance(datos, list):
        raise ValueError(f"El archivo {ruta_json} debe contener una lista de productos.")
    return datos

def guardar_productos(productos: list[dict], ruta_json: str = ARCHIVO_PRODUCTOS) -> None:
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(productos, f, ensure_ascii=False, indent=2)

def listar_productos(ruta_json: str = ARCHIVO_PRODUCTOS) -> None:
    productos = cargar_productos(ruta_json)
    if not productos:
        print(f"No hay productos en {ruta_json}.")
        return
    print(f"=== Catálogo en {ruta_json} ({len(productos)} productos) ===")
    for idx, prod in enumerate(productos, start=1):
        numeros = calcular_margen_cop(
            prod["precio_venta"],
            prod["costo_proveedor"],
            prod.get("envio", 14000),
            prod.get("pauta_estimada", 15000)
        )
        print(
            f"[{idx}] {prod['nombre']} | Venta: ${prod['precio_venta']:,} COP | "
            f"Costo: ${prod['costo_proveedor']:,} COP | Utilidad: ${numeros['utilidad_neta']:,} COP ({numeros['margen_pct']}%)"
        )

def editar_producto_interactivo(ruta_json: str = ARCHIVO_PRODUCTOS) -> None:
    productos = cargar_productos(ruta_json)
    if not productos:
        print(f"No hay productos en {ruta_json} para editar.")
        return
    listar_productos(ruta_json)
    idx = int(input("Número del producto a editar: ").strip()) - 1
    if idx < 0 or idx >= len(productos):
        print("Número fuera de rango.")
        return

    actual = productos[idx]
    print(f"Editando: {actual['nombre']} (deja en blanco y presiona Enter para mantener el valor actual)")

    nombre = input(f"Nombre [{actual['nombre']}]: ").strip() or actual["nombre"]
    categoria = input(f"Categoría [{actual.get('categoria', 'Hogar y Organización')}]: ").strip() or actual.get("categoria", "Hogar y Organización")
    venta_txt = input(f"Precio de venta [{actual['precio_venta']}]: ").strip()
    costo_txt = input(f"Costo proveedor [{actual['costo_proveedor']}]: ").strip()
    envio_txt = input(f"Envío [{actual.get('envio', 14000)}]: ").strip()
    pauta_txt = input(f"Pauta/CPA [{actual.get('pauta_estimada', 15000)}]: ").strip()
    notas = input(f"Notas [{actual.get('notas_proveedor', '')}]: ").strip()

    actual["nombre"] = nombre
    actual["categoria"] = categoria
    actual["precio_venta"] = int(venta_txt) if venta_txt else actual["precio_venta"]
    actual["costo_proveedor"] = int(costo_txt) if costo_txt else actual["costo_proveedor"]
    actual["envio"] = int(envio_txt) if envio_txt else actual.get("envio", 14000)
    actual["pauta_estimada"] = int(pauta_txt) if pauta_txt else actual.get("pauta_estimada", 15000)
    if notas:
        actual["notas_proveedor"] = notas

    productos[idx] = actual
    guardar_productos(productos, ruta_json)
    print(f"Producto [{idx + 1}] actualizado en {ruta_json}.")

def eliminar_producto_interactivo(ruta_json: str = ARCHIVO_PRODUCTOS) -> None:
    productos = cargar_productos(ruta_json)
    if not productos:
        print(f"No hay productos en {ruta_json} para eliminar.")
        return
    listar_productos(ruta_json)
    idx = int(input("Número del producto a eliminar (0 para cancelar): ").strip()) - 1
    if idx == -1:
        print("Eliminación cancelada.")
        return
    if idx < 0 or idx >= len(productos):
        print("Número fuera de rango.")
        return

    eliminado = productos.pop(idx)
    guardar_productos(productos, ruta_json)
    print(f"Producto '{eliminado['nombre']}' eliminado de {ruta_json} (total: {len(productos)}).")

def agregar_producto_interactivo(ruta_json: str = ARCHIVO_PRODUCTOS) -> None:
    print("=== Agregar producto de Dropi a productos_dropi.json ===")
    nombre = input("Nombre del producto: ").strip()
    categoria = input("Categoría [Hogar y Organización]: ").strip() or "Hogar y Organización"
    precio_venta = int(input("Precio de venta al cliente (COP, sin puntos): ").strip())
    costo_proveedor = int(input("Costo proveedor (COP, sin puntos): ").strip())
    envio = int((input("Envío estimado (COP) [14000]: ").strip() or "14000"))
    pauta_estimada = int((input("Pauta/CPA estimado (COP) [15000]: ").strip() or "15000"))
    notas_proveedor = input("Notas proveedor/stock/fragilidad: ").strip()

    nuevo = {
        "nombre": nombre,
        "categoria": categoria,
        "precio_venta": precio_venta,
        "costo_proveedor": costo_proveedor,
        "envio": envio,
        "pauta_estimada": pauta_estimada,
        "notas_proveedor": notas_proveedor
    }

    productos = cargar_productos(ruta_json)
    productos.append(nuevo)
    guardar_productos(productos, ruta_json)
    print(f"Producto '{nombre}' guardado en {ruta_json} (total: {len(productos)}).")

def analizar_lote(productos: list[dict], archivo_salida: str = ARCHIVO_REPORTE, archivo_web: str = ARCHIVO_CATALOGO_WEB) -> None:
    if not productos:
        print("No hay productos para analizar en productos_dropi.json.")
        return

    detalle_productos = []
    catalogo_exportable = []

    for idx, prod in enumerate(productos, start=1):
        precio_venta = prod["precio_venta"]
        costo_proveedor = prod["costo_proveedor"]
        envio = prod.get("envio", 14000)
        pauta_estimada = prod.get("pauta_estimada", 15000)
        categoria = prod.get("categoria", "Hogar y Organización")
        notas_proveedor = prod.get("notas_proveedor", "")
        numeros = calcular_margen_cop(precio_venta, costo_proveedor, envio, pauta_estimada)

        encabezado = "=" * 60 + f"\nPRODUCTO #{idx}: {prod['nombre']}\n" + "=" * 60
        print(encabezado)
        reporte = analizar_producto(
            nombre=prod["nombre"],
            categoria=categoria,
            precio_venta=precio_venta,
            costo_proveedor=costo_proveedor,
            envio=envio,
            pauta_estimada=pauta_estimada,
            notas_proveedor=notas_proveedor
        )
        print(reporte)
        print()
        detalle_productos.append(f"{encabezado}\n{reporte}\n")

        veredicto = extraer_veredicto(reporte)
        catalogo_exportable.append({
            "id": idx,
            "nombre": prod["nombre"],
            "categoria": categoria,
            "precio_venta_cop": precio_venta,
            "costo_proveedor_cop": costo_proveedor,
            "envio_cop": envio,
            "pauta_estimada_cop": pauta_estimada,
            "utilidad_neta_cop": numeros["utilidad_neta"],
            "margen_pct": numeros["margen_pct"],
            "veredicto": veredicto,
            "notas_proveedor": notas_proveedor,
            "analisis_markdown": reporte
        })

    tabla_resumen = construir_tabla_resumen(catalogo_exportable)
    contenido_reporte = tabla_resumen + "\n".join(detalle_productos)

    with open(archivo_salida, "w", encoding="utf-8") as f:
        f.write(contenido_reporte)

    with open(archivo_web, "w", encoding="utf-8") as f:
        json.dump(catalogo_exportable, f, ensure_ascii=False, indent=2)

    print(f"Reporte guardado en {archivo_salida}")
    print(f"Catálogo estructurado guardado en {archivo_web}")

def importar_candidatos_automatico(
    ruta_candidatos: str = "candidatos_dropi.json",
    margen_minimo_pct: float = 18.0,
    utilidad_minima_cop: int = 12000,
    ejecutar_analisis: bool = True
) -> None:
    if not os.path.exists(ruta_candidatos):
        print(f"No se encontró '{ruta_candidatos}'. Crea ese archivo con una lista de candidatos para importar.")
        return

    with open(ruta_candidatos, "r", encoding="utf-8-sig") as f:
        candidatos = json.load(f)

    if not isinstance(candidatos, list) or not candidatos:
        print(f"'{ruta_candidatos}' debe contener una lista con al menos un producto candidato.")
        return

    productos_actuales = cargar_productos()
    nombres_existentes = {p["nombre"].strip().lower() for p in productos_actuales}
    seleccionados = []

    for cand in candidatos:
        nombre = str(cand.get("nombre", "")).strip()
        if not nombre or nombre.lower() in nombres_existentes:
            continue

        costo_proveedor = int(cand.get("costo_proveedor", 0))
        envio = int(cand.get("envio", 14000))
        pauta_estimada = int(cand.get("pauta_estimada", 15000))
        precio_venta = int(cand.get("precio_venta") or round((costo_proveedor + envio + pauta_estimada) * 1.35 / 1000) * 1000)

        if costo_proveedor <= 0 or precio_venta <= 0:
            continue

        numeros = calcular_margen_cop(precio_venta, costo_proveedor, envio, pauta_estimada)
        if numeros["margen_pct"] >= margen_minimo_pct and numeros["utilidad_neta"] >= utilidad_minima_cop:
            nuevo = {
                "nombre": nombre,
                "categoria": str(cand.get("categoria", "Hogar y Organización")).strip() or "Hogar y Organización",
                "precio_venta": precio_venta,
                "costo_proveedor": costo_proveedor,
                "envio": envio,
                "pauta_estimada": pauta_estimada,
                "notas_proveedor": str(cand.get("notas_proveedor", "Seleccionado automáticamente por filtro")).strip()
            }
            productos_actuales.append(nuevo)
            nombres_existentes.add(nombre.lower())
            seleccionados.append((nuevo, numeros))

    if not seleccionados:
        print("Ningún candidato cumplió los filtros automáticos (margen/utilidad o ya existía).")
        return

    guardar_productos(productos_actuales)
    print(f"Se seleccionaron y agregaron {len(seleccionados)} producto(s) a {ARCHIVO_PRODUCTOS}:")
    for prod, num in seleccionados:
        print(f"  + {prod['nombre']} | Venta: ${prod['precio_venta']:,} | Utilidad: ${num['utilidad_neta']:,} ({num['margen_pct']}%)")

    if ejecutar_analisis:
        analizar_lote(productos_actuales)

if __name__ == "__main__":
    if "--agregar" in sys.argv:
        agregar_producto_interactivo()
    elif "--listar" in sys.argv:
        listar_productos()
    elif "--editar" in sys.argv:
        editar_producto_interactivo()
    elif "--eliminar" in sys.argv:
        eliminar_producto_interactivo()
    elif "--importar" in sys.argv:
        importar_candidatos_automatico()
    else:
        catalogo = cargar_productos()
        analizar_lote(catalogo)
