import json
import subprocess
from datetime import datetime
from pathlib import Path


def run_git(args: list[str]) -> str:
    try:
        res = subprocess.run(
            ["git", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if res.returncode == 0:
            return res.stdout.strip()
        return f"(no disponible: {res.stderr.strip()})"
    except Exception as exc:
        return f"(error ejecutando git: {exc})"


def safe_load_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"_error": str(exc)}


def main() -> None:
    root = Path(__file__).resolve().parent
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    archivos = []
    for p in sorted(root.iterdir(), key=lambda x: x.name.lower()):
        if p.name.startswith(".git"):
            continue
        if p.is_file():
            archivos.append(f"- `{p.name}` ({p.stat().st_size} bytes)")

    candidatos = safe_load_json(root / "candidatos_dropi.json")
    productos = safe_load_json(root / "productos_dropi.json")
    catalogo = safe_load_json(root / "catalogo_analizado.json")

    cant_cand = len(candidatos) if isinstance(candidatos, list) else 0
    cant_prod = len(productos) if isinstance(productos, list) else 0
    cant_cat = len(catalogo) if isinstance(catalogo, list) else 0

    nombres_cat = []
    if isinstance(catalogo, list):
        for item in catalogo:
            if isinstance(item, dict) and item.get("nombre"):
                nombres_cat.append(f"- {item['nombre']} (${item.get('precio_venta_cop', 'N/A')})")

    branch_status = run_git(["status", "-sb"])
    last_commits = run_git(["log", "-n", "5", "--oneline"])

    contenido = (
        f"# CONTEXTO DEL PROYECTO: VISIÓN MISIÓN STORE\n\n"
        f"- **Fecha de generación:** {now}\n"
        f"- **Ruta local:** `{root}`\n"
        f"- **Propósito:** Tienda de dropshipping automatizada en Colombia enfocada en hogar y organización bajo modelo **contraentrega**, con filtrado de candidatos mediante `agente_dropi.py` (Ollama/Llama3), rotación automática del catálogo cada 3 días y cortina continua de **Best Sellers** en `index.html`.\n\n"
        f"## Estado de Git\n\n"
        f"- **Rama y sincronización:** `{branch_status}`\n"
        f"- **Últimos commits:**\n```text\n{last_commits}\n```\n\n"
        f"## Métricas del Pipeline de Productos\n\n"
        f"- **Candidatos en `candidatos_dropi.json`:** {cant_cand}\n"
        f"- **Productos aprobados en `productos_dropi.json`:** {cant_prod}\n"
        f"- **Productos listos en `catalogo_analizado.json`:** {cant_cat}\n\n"
        f"### Catálogo Analizado Actual\n"
        f"{chr(10).join(nombres_cat) if nombres_cat else '- Sin ítems en catalogo_analizado.json'}\n\n"
        f"## Archivos en la Carpeta del Proyecto\n\n"
        f"{chr(10).join(archivos) if archivos else '- Sin archivos'}\n\n"
        f"## Comandos Operativos Rápidos\n\n"
        f"- **Servidor local:** `py -m http.server 8000` -> `http://localhost:8000`\n"
        f"- **Importar y analizar candidatos:** `py agente_dropi.py --importar`\n"
        f"- **Actualizar este contexto:** `py generar_contexto.py`\n"
    )

    out_path = root / "CONTEXTO_PROYECTO.md"
    out_path.write_text(contenido, encoding="utf-8")
    print(f"Contexto generado en: {out_path}")


if __name__ == "__main__":
    main()
