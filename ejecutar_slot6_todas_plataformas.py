#!/usr/bin/env python3
"""
Ejecuta el análisis Slot 6 (Trading_Claude.py) para todas las plataformas
y modos configurados en tickers_descarga.json que tengan tickers activos.

Versión: 1.6.0 (18/12/2026) - IBKR sin sincronizar: no se genera esa cuenta (código 9)

Uso:
    python ejecutar_slot6_todas_plataformas.py [--force]

Opciones:
    --force    Forzar regeneración aunque ya exista análisis del día
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Forzar UTF-8 en stdout/stderr para que los emojis no fallen en cmd.exe (cp1252)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Feriados NYSE 2025-2027 (sincronizado con Trading_Claude.py)
FERIADOS_NYSE = {
    "2025-01-01", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26",
    "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25",
    "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
    "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}

# (02/12/2026) Ningún análisis del Slot 6 puede EMPEZAR a partir de esta hora NY.
# Caso real: el 01/12 el PC se suspendió durante el trigger de las 9:03 y el
# análisis terminó corriendo a las 18:48, con el mercado ya cerrado.
HORA_LIMITE_NY = 11  # 11:00 AM hora de Nueva York


def fuera_de_horario_slot6():
    """Devuelve (fuera, hora_ny 'HH:MM'). fuera=True si en NY ya son las 11:00 o más.
    Lo usan este script y run_slot6_cmd.py (fuente única de la regla)."""
    from zoneinfo import ZoneInfo
    ahora_ny = datetime.now(ZoneInfo("America/New_York"))
    return ahora_ny.hour >= HORA_LIMITE_NY, ahora_ny.strftime("%H:%M")


def imprimir_fuera_de_horario(hora_ny):
    print(f"\n⛔ FUERA DE HORARIO: son las {hora_ny} en Nueva York.")
    print(f"   El análisis del Slot 6 solo puede ejecutarse antes de las {HORA_LIMITE_NY}:00 AM NY.")
    print("   No se ejecuta el análisis.")


def _git(args, timeout=20):
    """Ejecuta un comando git en el repo del proyecto."""
    return subprocess.run(["git"] + args, cwd=Path(__file__).parent,
                          capture_output=True, text=True, timeout=timeout)


def hay_merge_atascado():
    """True si el repo quedó a mitad de un merge sin concluir (MERGE_HEAD o conflictos)."""
    if (Path(__file__).parent / ".git" / "MERGE_HEAD").exists():
        return True
    try:
        r = _git(["diff", "--name-only", "--diff-filter=U"], timeout=10)
        return bool(r.stdout.strip())
    except Exception:
        return False


def limpiar_merge_atascado():
    """Detecta y aborta un merge git atascado ANTES del análisis Slot 6.

    Un merge sin concluir (conflicto no resuelto) bloquea git pull/sync y deja
    el CSV de precios desactualizado, lo que invalida el análisis. Esto lo limpia
    automáticamente. Antes de abortar hace un backup de los datos locales por
    seguridad (el abort restaura el árbol al estado previo al merge).

    Devuelve True si limpió un merge atascado, False si no había nada que limpiar.
    """
    try:
        if not hay_merge_atascado():
            return False
        # Conflicto sin MERGE_HEAD = autostash fallido: merge --abort no lo limpia
        # (incidente 26/10/2026, CSV con marcadores <<<<<<< desde el 23/10).
        if not (Path(__file__).parent / ".git" / "MERGE_HEAD").exists():
            from git_utils import resolver_conflictos_autostash
            resolver_conflictos_autostash(Path(__file__).parent)
            if not hay_merge_atascado():
                return True
        print("[MERGE] Detectado merge git atascado — limpiando antes del análisis...")
        # Backup de seguridad de los datos locales antes de abortar
        try:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            data_dir = Path(__file__).parent / "data"
            bkdir = data_dir / "backups" / f"pre_merge_abort_{ts}"
            bkdir.mkdir(parents=True, exist_ok=True)
            for patt in ("*.json", "*.csv"):
                for f in data_dir.glob(patt):
                    shutil.copy2(f, bkdir / f.name)
            print(f"[MERGE] Backup de datos en {bkdir}")
        except Exception as e:
            print(f"[MERGE] (aviso) no se pudo respaldar antes de abortar: {e}")
        # Abortar el merge en curso
        _git(["merge", "--abort"], timeout=20)
        if hay_merge_atascado():
            _git(["reset", "--merge"], timeout=20)
        if hay_merge_atascado():
            print("[MERGE] ADVERTENCIA: no se pudo limpiar el merge automáticamente. "
                  "Resolvé el conflicto manualmente antes de continuar.")
            return False
        print("[MERGE] Merge atascado eliminado. Repo limpio para continuar.")
        return True
    except Exception as e:
        print(f"[MERGE] (aviso) error limpiando merge atascado: {e}")
        return False


def cargar_plataformas():
    """Lee plataformas y modos con tickers activos desde tickers_descarga.json"""
    config_file = Path("data/tickers_descarga.json")
    if not config_file.exists():
        print("[ERROR] No existe data/tickers_descarga.json")
        sys.exit(1)

    with open(config_file, encoding="utf-8") as f:
        config = json.load(f)

    combinaciones = []
    for plat_nombre, plat_config in config.get("plataformas", {}).items():
        for modo_nombre, modo_config in plat_config.get("modos", {}).items():
            tickers = modo_config.get("tickers", [])
            if tickers:  # Solo incluir si tiene tickers configurados
                combinaciones.append((plat_nombre, modo_nombre))

    return combinaciones


def obtener_python_exe():
    """Resuelve el ejecutable Python de forma robusta en todos los shells de Windows.

    sys.executable puede llegar con comillas o paths MSYS cuando Claude Code
    corre desde Git Bash. shutil.which("python") siempre devuelve el binario
    activo en el entorno actual sin ambigüedad de path.
    """
    # Opción 1: python del entorno activo (venv activado o sistema)
    py = shutil.which("python")
    if py:
        return str(Path(py).resolve())
    # Opción 2: python3 (Linux/macOS)
    py = shutil.which("python3")
    if py:
        return str(Path(py).resolve())
    # Opción 3: fallback a sys.executable, limpiando comillas si las tuviera
    exe = sys.executable.strip('"').strip("'")
    return str(Path(exe).resolve())


def generar_mensaje_claude_ai():
    """Lee decisiones IBKR-UK Real del día y genera mensaje para pegar en claude.ai"""
    decisiones_file = Path("data/decisiones_claude.json")
    if not decisiones_file.exists():
        return

    with open(decisiones_file, encoding="utf-8") as f:
        data = json.load(f)

    hoy = datetime.now().strftime("%Y-%m-%d")
    ordenes = []

    for entrada in data.get("decisiones", []):
        if not isinstance(entrada, dict):
            continue
        fecha = entrada.get("fecha_analisis", entrada.get("fecha", ""))
        if not fecha.startswith(hoy):
            continue
        if entrada.get("plataforma") != "IBKR-UK" or entrada.get("modo") != "Real":
            continue

        for t in entrada.get("decisiones_tickers", []):
            ticker   = t.get("ticker", "")
            accion   = t.get("accion", "esperar")
            cant_c   = t.get("cantidad_compra", 0) or 0
            cant_v   = t.get("cantidad_venta", 0) or 0
            precio_c = t.get("precio_compra_sugerido")
            precio_v = t.get("precio_venta_sugerido")

            if accion in ("comprar", "comprar y vender") and cant_c > 0 and precio_c:
                ordenes.append(f"  - Buy {cant_c} {ticker} at ${precio_c:.2f} (limit order)")
            if accion in ("vender", "comprar y vender") and cant_v > 0 and precio_v:
                ordenes.append(f"  - Sell {cant_v} {ticker} at ${precio_v:.2f} (limit order)")

    if not ordenes:
        print("\n[INFO] No hay ordenes de compra/venta para IBKR-UK Real hoy.")
        return

    linea = "=" * 60
    print(f"\n{linea}")
    print("  MENSAJE PARA CLAUDE.AI  (copiar y pegar en claude.ai)")
    print(linea)
    print()
    print("Please place the following limit orders in my IBKR-UK Real")
    print("account and show me a summary before submitting:")
    print()
    for o in ordenes:
        print(o)
    print()
    print(linea)
    print("  Abre claude.ai, pega el mensaje de arriba y aprueba cada orden")
    print(linea)


def resultado_guardado(plat, modo, hoy_str):
    """Verifica que Trading_Claude.py realmente guardó resultados en decisiones_claude.json."""
    decisiones_file = Path("data/decisiones_claude.json")
    if not decisiones_file.exists():
        return False
    try:
        with open(decisiones_file, encoding="utf-8") as f:
            data = json.load(f)
        for entrada in data.get("decisiones", []):
            if not isinstance(entrada, dict):
                continue
            fecha = entrada.get("fecha_analisis", entrada.get("fecha_trading", ""))
            if not str(fecha).startswith(hoy_str):
                continue
            if entrada.get("plataforma") != plat or entrada.get("modo") != modo:
                continue
            if entrada.get("decisiones_tickers"):
                return True
    except Exception:
        pass
    return False


def alertar_plataformas_faltantes(faltantes, hoy_str):
    """Alerta visual en consola Y escribe alerta_slot6.json para que el hook avise a Claude."""
    linea = "!" * 70
    print(f"\n{linea}")
    print("!!  ALERTA CRITICA: PLATAFORMAS SIN RESULTADO EN SLOT 6  !!")
    print(linea)
    for plat_modo in faltantes:
        print(f"!!  FALLO -> {plat_modo}")
    print(linea)
    print("!!  SE NOTIFICARA A CLAUDE AUTOMATICAMENTE AL PROXIMO MENSAJE  !!")
    print(f"{linea}\n")

    # Escribir archivo de alerta para que el hook lo detecte y avise a Claude
    alerta = {
        "fecha": hoy_str,
        "hora": datetime.now().strftime("%H:%M:%S"),
        "plataformas_faltantes": faltantes,
        "estado": "pendiente",
    }
    alerta_file = Path("data/alerta_slot6.json")
    try:
        with open(alerta_file, "w", encoding="utf-8") as f:
            json.dump(alerta, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[WARN] No se pudo escribir alerta_slot6.json: {e}")


def main():
    force = "--force" in sys.argv

    print("=" * 60)
    print("SLOT 6 - ANÁLISIS TODAS LAS PLATAFORMAS")
    print(f"Fecha/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Limpiar cualquier merge git atascado que bloquearía el pull/sync de precios
    # y dejaría el análisis corriendo sobre datos desactualizados.
    limpiar_merge_atascado()

    # Un CSV con marcadores de conflicto hace fallar TODAS las plataformas con un
    # error poco claro: cortar acá con la causa real.
    with open(Path(__file__).parent / "data" / "auto_update_log.csv", encoding="utf-8") as f:
        if any(l.startswith(("<<<<<<<", ">>>>>>>")) for l in f):
            print("\n⛔ data/auto_update_log.csv tiene marcadores de conflicto git (<<<<<<<).")
            print("   Resolver el conflicto (git_utils.resolver_conflictos_autostash) antes del análisis.")
            sys.exit(5)  # 3 = precios desactualizados, 4 = historial ilegible

    # Verificar si hoy es feriado NYSE
    hoy_str = datetime.now().strftime("%Y-%m-%d")
    if hoy_str in FERIADOS_NYSE:
        print(f"\n⚠️  HOY ES FERIADO NYSE ({hoy_str}). El mercado está cerrado.")
        print("    No se ejecuta el análisis Slot 6.")
        sys.exit(6)  # 6 = feriado NYSE (run_slot6_cmd lo trata como "omitido", no como OK)

    fuera, hora_ny = fuera_de_horario_slot6()
    if fuera:
        imprimir_fuera_de_horario(hora_ny)
        sys.exit(8)  # 8 = fuera de horario (>= 11:00 NY)

    combinaciones = cargar_plataformas()
    print(f"\nPlataformas a analizar ({len(combinaciones)}):")
    for plat, modo in combinaciones:
        print(f"  - {plat} / {modo}")
    print()

    from estado_sync_ibkr import CODIGO_SIN_SYNC, evaluar_sync, texto_bloqueo
    MAX_REINTENTOS = 3
    errores = []
    sin_sync = []   # modos de IBKR-UK bloqueados por falta de sync
    for plat, modo in combinaciones:
        print(f"\n{'='*60}")
        print(f"Analizando: {plat} / {modo}")
        print("=" * 60)

        cmd_base = [
            obtener_python_exe(), "Trading_Claude.py",
            "--analisis-diario",
            "--plataforma", plat,
            "--modo", modo,
        ]

        ok = False
        bloqueada = False
        for intento in range(1, MAX_REINTENTOS + 1):
            # Primer intento: respetar flag --force del usuario
            # Reintentos: siempre con --force para forzar regeneración
            cmd = cmd_base + (["--force"] if (force or intento > 1) else [])
            if intento > 1:
                print(f"[REINTENTO {intento}/{MAX_REINTENTOS}] {plat} / {modo}")
            result = subprocess.run(cmd, cwd=Path(__file__).parent)

            # Exit code 3 = DATA DE PRECIOS DESACTUALIZADA (Trading_Claude abortó).
            # Todas las plataformas fallarían igual: cortar YA, sin reintentar ni
            # seguir con las demás, para no correr nada sobre datos viejos.
            if result.returncode == 3:
                print()
                print("#" * 64)
                print("  ANALISIS SLOT 6 CANCELADO: DATA DE PRECIOS DESACTUALIZADA")
                print("  (ver el detalle y la causa arriba). No se corrio ninguna")
                print("  plataforma sobre datos viejos. Reintenta con data fresca.")
                print("#" * 64)
                sys.exit(3)

            # Exit code 4 = historial_operaciones.json ILEGIBLE (Trading_Claude abortó).
            # Igual que el 3: todas las plataformas fallarían, cortar sin reintentar.
            if result.returncode == 4:
                print()
                print("#" * 64)
                print("  ANALISIS SLOT 6 CANCELADO: historial_operaciones.json ILEGIBLE")
                print("  (ver el detalle arriba). Sin cartera/capital no se genera")
                print("  ninguna plataforma. Reparar el archivo y volver a ejecutar.")
                print("#" * 64)
                sys.exit(4)

            # Exit code 9 = IBKR sin sincronizar (Trading_Claude ya reintentó el sync).
            # Solo se bloquea esta cuenta; las demás plataformas continúan.
            if result.returncode == CODIGO_SIN_SYNC:
                bloqueada = True
                sin_sync.append(modo)
                break

            # Verificar exit code Y que el resultado se haya guardado realmente
            if result.returncode == 0 and resultado_guardado(plat, modo, hoy_str):
                ok = True
                print(f"[OK] Resultado verificado en decisiones_claude.json para {plat} / {modo}")
                break

            if result.returncode != 0:
                print(f"[ERROR] Intento {intento} falló (exit code {result.returncode})")
            else:
                print(f"[WARN] Exit code 0 pero sin resultado en decisiones_claude.json — reintentando")

        if not ok and not bloqueada:
            errores.append(f"{plat}/{modo}")
            print(f"[ERROR] {plat}/{modo} no generó resultado después de {MAX_REINTENTOS} intentos")

    print("\n" + "=" * 60)
    if errores or sin_sync:
        if errores:
            print(f"COMPLETADO CON ERRORES: {', '.join(errores)}")
        estados = [evaluar_sync(m) for m in sin_sync]
        for r in estados:
            print(texto_bloqueo(r))
        alertar_plataformas_faltantes(
            errores + [f"IBKR-UK/{r['modo']} (sin sincronizar: {r['causa']})" for r in estados], hoy_str)
        if "Real" not in sin_sync:
            generar_mensaje_claude_ai()
        sys.exit(1 if errores else CODIGO_SIN_SYNC)
    else:
        print(f"ANALISIS COMPLETADO PARA {len(combinaciones)} PLATAFORMAS")
    print("=" * 60)

    generar_mensaje_claude_ai()


if __name__ == "__main__":
    main()
