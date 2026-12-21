"""
estado_sync_ibkr.py - Regla única: ¿está IBKR-UK sincronizado para operar hoy?

Version: 1.1.0 (21/12/2026) - motivo_sin_slot6 para el monitor intraday

Caso real: el token Flex venció el 17/12/2026 y el Slot 6 del 17 y 18/12 se generó
y aprobó para IBKR-UK Real con posiciones del 16/12, sin que nada lo frenara.

Regla (sync_vigente):
  - Sync por Flex: tiene que ser de HOY (Flex solo trae hasta el día hábil anterior).
  - Sync por TWS: de hoy, o posterior al cierre del día hábil anterior.

Lo usan: sync_ibkr_flex.py (registra resultado y causa), Trading_Claude.py,
ejecutar_slot6_todas_plataformas.py, run_slot6_cmd.py, verificar_slot6.py,
enviar_ordenes_ibkr.py, mcp_trading_server.py y monitor_precios_intraday.py.

Seguro de importar (sin efectos).
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
NY = ZoneInfo("America/New_York")
PLATAFORMA = "IBKR-UK"
CODIGO_SIN_SYNC = 9          # exit code "IBKR sin sincronizar" (Trading_Claude / ejecutar_slot6)
TIMEOUT_SYNC_SEG = 300


def _ahora_ny():
    return datetime.now(NY).replace(tzinfo=None)


def _archivo_estado(modo):
    # Un archivo por modo: los syncs Real y Paper pueden correr a la vez.
    return DATA_DIR / f"estado_sync_ibkr_{modo.lower()}.json"


def _leer_json(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return json.load(f)


def ocultar_token(texto):
    """Los errores de red de requests incluyen la URL completa, con el token Flex."""
    return re.sub(r"([?&]t=)[^&\s'\")]+", r"\1***", str(texto))


def _comando_sync(modo):
    return "python sync_ibkr_flex.py" + (" --paper" if modo.lower() == "paper" else "")


def explicar_error(texto, modo):
    """Traduce el error del sync a (causa, solucion) en lenguaje claro."""
    t = str(texto).lower()
    cfg = "config_flex_ibkr_paper.json" if modo.lower() == "paper" else "config_flex_ibkr.json"
    repetir = f"ejecutar: {_comando_sync(modo)}"
    if "token" in t and ("expired" in t or "invalid" in t):
        causa = ("el token Flex de IBKR está VENCIDO" if "expired" in t
                 else "IBKR rechaza el token Flex (no es válido)")
        return causa, (f"generar un token nuevo en la web de IBKR (Flex Queries > Flex Web "
                       f"Service), pegarlo en data/{cfg} y {repetir}")
    if any(s in t for s in ("getaddrinfo", "nameresolution", "connectionerror", "max retries",
                            "connection aborted", "timed out", "timeout")):
        return "no hubo conexión con IBKR (internet/DNS caído o IBKR no responde)", \
               f"revisar internet y {repetir}"
    if any(s in t for s in ("could not be generated", "try again", "too many", "no estuvo disponible")):
        return "IBKR no pudo generar el reporte en ese momento", f"esperar unos minutos y {repetir}"
    if "flex_token" in t or "flex_query_id" in t or cfg in t:
        return f"falta configurar data/{cfg}", f"completar token y query_id, y {repetir}"
    return f"error del sync: {ocultar_token(texto)[:200]}", f"revisar el error y {repetir}"


def registrar_intento(modo, estado, error=""):
    """Guarda el resultado del último intento de sync Flex.
    estado: 'en_curso' | 'ok' | 'error'. Si el proceso muere, queda 'en_curso'."""
    datos = {"modo": modo, "estado": estado,
             "fecha": _ahora_ny().strftime("%Y-%m-%d %H:%M"),
             "error": ocultar_token(error)}
    destino = _archivo_estado(modo)
    tmp = destino.with_name(destino.name + f".{os.getpid()}.tmp")
    try:
        tmp.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, destino)
    except OSError as e:
        print(f"  [WARN] No se pudo registrar el estado del sync: {e}")


def _dia_habil_anterior(dia):
    from ejecutar_slot6_todas_plataformas import FERIADOS_NYSE
    d = dia - timedelta(days=1)
    while d.weekday() >= 5 or d.strftime("%Y-%m-%d") in FERIADOS_NYSE:
        d -= timedelta(days=1)
    return d


def sync_vigente(bloque, ahora=None):
    """True si el bloque ultimo_sync_* refleja las posiciones con las que se abre hoy."""
    ahora = ahora or _ahora_ny()
    try:
        fecha = datetime.strptime(bloque["fecha"], "%Y-%m-%d %H:%M")
    except (KeyError, TypeError, ValueError):
        return False
    if not isinstance(bloque.get("posiciones"), dict) or fecha.date() > ahora.date():
        return False
    if fecha.date() == ahora.date():
        return True
    if "flex" in str(bloque.get("notas", "")).lower():
        return False
    cierre = datetime.combine(_dia_habil_anterior(ahora.date()), datetime.min.time()).replace(hour=16)
    return fecha >= cierre


def evaluar_sync(modo, ahora=None):
    """Estado del sync de IBKR-UK {modo}. Nunca lanza excepción.
    Devuelve {'ok', 'modo', 'ultimo_sync', 'causa', 'solucion'}."""
    modo = "Paper" if modo.lower() == "paper" else "Real"
    ahora = ahora or _ahora_ny()
    r = {"ok": False, "modo": modo, "ultimo_sync": None, "causa": "", "solucion": ""}
    try:
        historial = _leer_json(DATA_DIR / "historial_operaciones.json")
        bloque = historial["config_plataformas"][PLATAFORMA].get(f"ultimo_sync_{modo.lower()}") or {}
    except (OSError, ValueError, KeyError, AttributeError) as e:
        r["causa"] = f"no se pudo leer historial_operaciones.json ({type(e).__name__})"
        r["solucion"] = "reparar el archivo antes de operar"
        return r
    r["ultimo_sync"] = bloque.get("fecha")
    if sync_vigente(bloque, ahora):
        r["ok"] = True
        return r

    r["solucion"] = f"ejecutar: {_comando_sync(modo)}"
    try:
        intento = _leer_json(_archivo_estado(modo))
        hoy = str(intento.get("fecha", ""))[:10] == ahora.strftime("%Y-%m-%d")
    except (OSError, ValueError, AttributeError):
        intento, hoy = {}, False
    if intento.get("estado") == "error":
        r["causa"], r["solucion"] = explicar_error(intento.get("error", ""), modo)
        if not hoy:
            r["causa"] = f"hoy no se sincronizó; el último intento ({intento.get('fecha')}) falló: {r['causa']}"
    elif hoy and intento.get("estado") == "en_curso":
        r["causa"] = f"el sync iniciado a las {intento['fecha'][11:]} NY no terminó (colgado o interrumpido)"
    else:
        r["causa"] = "hoy no se ejecutó el sync de IBKR"
    return r


def asegurar_sync(modo):
    """Evalúa el sync; si no está vigente lo intenta UNA vez y vuelve a evaluar."""
    r = evaluar_sync(modo)
    if r["ok"]:
        return r
    print(f"\n[SYNC] {PLATAFORMA} {r['modo']} sin sincronizar: {r['causa']}")
    print("[SYNC] Intentando sincronizar ahora (un solo intento)...", flush=True)
    cmd = [sys.executable, str(BASE_DIR / "sync_ibkr_flex.py"), "--sin-dialogo", "--force"]
    if r["modo"] == "Paper":
        cmd.append("--paper")
    try:
        p = subprocess.run(cmd, cwd=BASE_DIR, timeout=TIMEOUT_SYNC_SEG, stdin=subprocess.DEVNULL,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        print(f"[SYNC] Sync terminado (código {p.returncode}).")
    except subprocess.TimeoutExpired:
        registrar_intento(r["modo"], "error", f"timeout: el sync superó {TIMEOUT_SYNC_SEG} segundos")
    except OSError as e:
        registrar_intento(r["modo"], "error", f"no se pudo lanzar el sync: {e}")
    return evaluar_sync(modo)


def texto_bloqueo(r):
    """Mensaje para el CMD."""
    linea = "#" * 70
    return "\n".join([
        linea,
        f"  ⛔ {PLATAFORMA} {r['modo'].upper()}: ANÁLISIS SLOT 6 NO GENERADO",
        "     IBKR no está sincronizado: no se analiza con posiciones viejas.",
        f"     Causa: {r['causa']}",
        f"     Último sync correcto: {r['ultimo_sync'] or 'ninguno'}",
        f"     Solución: {r['solucion']}",
        linea])


def _entrada_de_hoy(modo, hoy):
    """Última decisión de IBKR-UK {modo} para hoy, o None."""
    try:
        decisiones = _leer_json(DATA_DIR / "decisiones_claude.json").get("decisiones", [])
    except (OSError, ValueError, AttributeError):
        return None
    for e in reversed(decisiones):
        if isinstance(e, dict) and e.get("plataforma") == PLATAFORMA and e.get("modo") == modo \
                and str(e.get("fecha_trading") or e.get("fecha_analisis") or "")[:10] == hoy:
            return e
    return None


def problema_slot6(modo, ahora=None):
    """Motivo por el que NO se pueden enviar órdenes del Slot 6 en IBKR-UK {modo}, o None."""
    ahora = ahora or _ahora_ny()
    r = evaluar_sync(modo, ahora)
    if not r["ok"]:
        return (f"IBKR no está sincronizado.\nCausa: {r['causa']}\n"
                f"Último sync correcto: {r['ultimo_sync'] or 'ninguno'}\nSolución: {r['solucion']}")
    entrada = _entrada_de_hoy(r["modo"], ahora.strftime("%Y-%m-%d"))
    if entrada is None:
        return ("No hay análisis del Slot 6 de hoy.\n"
                "Solución: ejecutar el análisis del Slot 6 (antes de las 11:00 NY)")
    usado = entrada.get("sync_ibkr") or {}
    if usado.get("vigente") is not True:
        return ("El análisis del Slot 6 de hoy no se hizo con un sync vigente de IBKR.\n"
                f"Sync usado: {usado.get('fecha') or 'no registrado'}\n"
                "Solución: regenerar el análisis del Slot 6 (antes de las 11:00 NY)")
    return None


def motivo_sin_slot6(modo, ahora=None):
    """Motivo por el que NO hay un Slot 6 de hoy aprobado en IBKR-UK {modo}, o None.
    Lo usa el monitor intraday: sin análisis de hoy no debe iniciar."""
    ahora = ahora or _ahora_ny()
    r = evaluar_sync(modo, ahora)
    entrada = _entrada_de_hoy(r["modo"], ahora.strftime("%Y-%m-%d"))
    if entrada is None or not entrada.get("decisiones_tickers"):
        if not r["ok"]:
            return (f"No hay análisis del Slot 6 de hoy: IBKR no está sincronizado "
                    f"({r['causa']}). Solución: {r['solucion']}")
        return "No hay análisis del Slot 6 de hoy (no se ejecutó o falló)."
    if (entrada.get("revision_claude") or {}).get("aprobado") is not True:
        return "El Slot 6 de hoy todavía no tiene la aprobación de Claude."
    return None


def ibkr_bloqueados_hoy():
    """Modos de IBKR-UK configurados, sin análisis de hoy y con el sync no vigente."""
    try:
        modos = _leer_json(DATA_DIR / "tickers_descarga.json")["plataformas"][PLATAFORMA]["modos"]
    except (OSError, ValueError, KeyError):
        return []
    hoy = _ahora_ny().strftime("%Y-%m-%d")
    estados = [evaluar_sync(m) for m, c in modos.items()
               if c.get("tickers") and _entrada_de_hoy(m, hoy) is None]
    return [r for r in estados if not r["ok"]]


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for _m in ("Real", "Paper"):
        _r = evaluar_sync(_m)
        print(f"{PLATAFORMA} {_m}: {'OK' if _r['ok'] else 'SIN SINCRONIZAR'} (último: {_r['ultimo_sync']})")
        if not _r["ok"]:
            print(f"  Causa: {_r['causa']}\n  Solución: {_r['solucion']}")
        _p = problema_slot6(_m)
        print("  Envío Slot 6: " + ("permitido" if _p is None else "BLOQUEADO - " + _p.replace("\n", " | ")))
