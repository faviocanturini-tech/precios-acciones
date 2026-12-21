#!/usr/bin/env python3
"""
Monitor de precios intraday para compras/ventas escalonadas.

Este script monitorea precios cada minuto durante el horario de mercado
y ejecuta compras/ventas escalonadas cuando se alcanzan niveles predefinidos.

Lógica:
- Compras escalonadas: -3%, -4%, -5%, -6% del cierre anterior
- Ventas escalonadas: +3%, +4%, +5%, +6% del cierre anterior
- Límite de operaciones según tendencia larga del ticker
- Tickers monitoreados: dinámicos desde tickers_descarga.json,
  filtrados a los que tienen señales activas O posiciones en cartera

Uso:
    python monitor_precios_intraday.py              # Modo normal
    python monitor_precios_intraday.py --test       # Modo test (sin enviar órdenes)
    python monitor_precios_intraday.py --once       # Ejecutar una vez y salir
    python monitor_precios_intraday.py --verificar-slot6   # Solo dice si puede iniciar (0=sí, 10=no)

No inicia sin el análisis del Slot 6 de HOY aprobado (salvo --test, que no envía órdenes).

Autor: Sistema de Trading
Versión: 1.5.0
Fecha: 21/12/2026
"""

import json
import time
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Intentar importar dependencias
try:
    import pandas as pd
    import yfinance as yf
    from ib_insync import IB, Stock, MarketOrder
except ImportError as e:
    print(f"[ERROR] Dependencia faltante: {e}")
    print("Instalar con: pip install pandas yfinance ib_insync")
    sys.exit(1)

# Intentar importar zoneinfo para timezone
try:
    from zoneinfo import ZoneInfo
except ImportError:
    ZoneInfo = None

from estado_sync_ibkr import motivo_sin_slot6

# =============================================================================
# CONFIGURACIÓN
# =============================================================================

# Ruta base
REPO_PATH = Path(__file__).parent
DATA_DIR = REPO_PATH / "data"

# Archivos
AUTO_UPDATE_LOG = DATA_DIR / "auto_update_log.csv"
PARAMETROS_FILE = DATA_DIR / "parametros_activos.json"
HISTORIAL_SENALES_FILE = DATA_DIR / "historial_senales.json"
HISTORIAL_OPS_FILE = DATA_DIR / "historial_operaciones.json"
TICKERS_DESCARGA_FILE = DATA_DIR / "tickers_descarga.json"
ESTADO_MONITOREO_FILE = DATA_DIR / "monitoreo_intraday.json"
LOG_FILE = DATA_DIR / "monitoreo_intraday_log.json"
PID_FILE = DATA_DIR / "monitor_intraday.pid"
ALERTA_SIN_TWS_FILE = DATA_DIR / "alerta_monitor_sin_tws.json"  # alerta persistente para la GUI
ALERTA_SIN_TWS_REPETIR_MIN = 60  # repetir el popup como máximo cada N minutos mientras siga sin TWS
ALERTA_SIN_TWS_MIN_CORTE_MIN = 2  # avisar solo si el corte dura al menos N minutos (ignora cortes breves)
DECISIONES_FILE = DATA_DIR / "decisiones_claude.json"

# Tickers de fallback (si no se pueden determinar dinámicamente)
TICKERS_MONITOREO = ["PLTR", "AVGO", "TSLA", "NVDA"]
# Refrescar lista de tickers cada N minutos durante el monitoreo
REFRESH_TICKERS_MINUTOS = 30
NIVELES_COMPRA = [-0.03, -0.04, -0.05, -0.06]  # -3%, -4%, -5%, -6%
NIVELES_VENTA = [+0.03, +0.04, +0.05, +0.06]   # +3%, +4%, +5%, +6%

# Conexión IBKR
PUERTO_PAPER = 7497
PUERTO_LIVE = 7496
CLIENT_ID = 15  # ID diferente al de otros scripts
# Poner en False si la cuenta Paper no tiene suscripción NASDAQ (evita Error 10089)
IBKR_PRECIOS_HABILITADO = False

# Timing
INTERVALO_SEGUNDOS = 15
HORA_INICIO = (9, 30)   # 9:30 AM NY
HORA_FIN = (16, 0)      # 4:00 PM NY

# Feriados NYSE 2025-2027 (sincronizado con ejecutar_slot6_todas_plataformas.py)
FERIADOS_NYSE = {
    "2025-01-01", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26",
    "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25",
    "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
    "2027-06-18", "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24",
}

# Plataforma y modo para pruebas
PLATAFORMA = "IBKR-UK"
MODO = "Paper"  # Cambiar a "Real" cuando esté listo

# =============================================================================
# FUNCIONES AUXILIARES
# =============================================================================

def log(mensaje, nivel="INFO"):
    """Imprime mensaje con timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] [{nivel}] {mensaje}", flush=True)


def obtener_hora_ny():
    """Obtiene la hora actual en New York"""
    if ZoneInfo:
        return datetime.now(ZoneInfo("America/New_York"))
    else:
        # Aproximación: UTC-5 (sin DST)
        return datetime.utcnow() - timedelta(hours=5)


def es_horario_mercado():
    """Verifica si estamos en horario de mercado (9:30-16:00 NY, días hábiles)."""
    ahora_ny = obtener_hora_ny()

    # Verificar día de semana (0=Lunes, 6=Domingo)
    if ahora_ny.weekday() >= 5:
        return False

    # Verificar feriado NYSE
    if ahora_ny.strftime("%Y-%m-%d") in FERIADOS_NYSE:
        return False

    hora_inicio = ahora_ny.replace(hour=HORA_INICIO[0], minute=HORA_INICIO[1], second=0)
    hora_fin = ahora_ny.replace(hour=HORA_FIN[0], minute=HORA_FIN[1], second=0)

    return hora_inicio <= ahora_ny <= hora_fin


def cargar_estado_monitoreo():
    """Carga el estado del monitoreo del día"""
    if ESTADO_MONITOREO_FILE.exists():
        try:
            with open(ESTADO_MONITOREO_FILE, 'r', encoding='utf-8') as f:
                estado = json.load(f)

            # Verificar si es del día actual
            fecha_estado = estado.get("fecha")
            fecha_hoy = datetime.now().strftime("%Y-%m-%d")

            if fecha_estado == fecha_hoy:
                return estado
        except Exception as e:
            log(f"Error cargando estado: {e}", "WARN")

    # Estado nuevo para hoy
    return {
        "fecha": datetime.now().strftime("%Y-%m-%d"),
        "tickers": {}
    }


def guardar_estado_monitoreo(estado):
    """Guarda el estado del monitoreo"""
    try:
        with open(ESTADO_MONITOREO_FILE, 'w', encoding='utf-8') as f:
            json.dump(estado, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Error guardando estado: {e}", "ERROR")


def registrar_operacion_log(ticker, tipo, nivel, precio, cantidad, ejecutado=True):
    """Registra una operación en el log"""
    try:
        log_data = []
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                log_data = json.load(f)

        log_data.append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "ticker": ticker,
            "tipo": tipo,
            "nivel": nivel,
            "precio": precio,
            "cantidad": cantidad,
            "ejecutado": ejecutado,
            "plataforma": PLATAFORMA,
            "modo": MODO
        })

        with open(LOG_FILE, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Error registrando en log: {e}", "WARN")


def _mostrar_popup(titulo, mensaje):
    """Popup de Windows (advertencia, siempre encima) sin bloquear el loop del monitor."""
    try:
        import ctypes
        import threading
        threading.Thread(target=ctypes.windll.user32.MessageBoxW,
                         args=(0, mensaje, titulo, 0x30 | 0x40000), daemon=True).start()
    except Exception as e:
        log(f"No se pudo mostrar popup: {e}", "WARN")


def _leer_alerta_sin_tws():
    try:
        if ALERTA_SIN_TWS_FILE.exists():
            with open(ALERTA_SIN_TWS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _guardar_alerta_sin_tws(alerta):
    try:
        with open(ALERTA_SIN_TWS_FILE, 'w', encoding='utf-8') as f:
            json.dump(alerta, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log(f"Error guardando alerta sin TWS: {e}", "WARN")


def avisar_sin_tws(puerto):
    """En horario de mercado sin TWS el monitor solo registra señales (no envía órdenes).
    Registra desde cuándo dura el corte; recién si supera ALERTA_SIN_TWS_MIN_CORTE_MIN activa la
    alerta persistente para la GUI y muestra popup (máx. cada ALERTA_SIN_TWS_REPETIR_MIN).
    Los cortes breves (TWS ocupado unos segundos) solo quedan en el log (16/10/2026: corte de 26 s
    generó un popup innecesario).
    Motivo de la alerta: mar-jun 2026 el monitor corrió sin TWS y se perdieron 58 señales."""
    ahora = datetime.now()
    hoy = ahora.strftime("%Y-%m-%d")
    alerta = _leer_alerta_sin_tws()

    en_corte_hoy = alerta.get("en_corte") and alerta.get("fecha") == hoy
    inicio = (datetime.strptime(alerta["inicio_corte"], "%Y-%m-%d %H:%M:%S")
              if en_corte_hoy and alerta.get("inicio_corte") else ahora)
    duracion = ahora - inicio
    confirmado = duracion >= timedelta(minutes=ALERTA_SIN_TWS_MIN_CORTE_MIN)

    ultimo_aviso = alerta.get("ultimo_aviso") if (en_corte_hoy and alerta.get("hay_alerta")) else None
    repetir = confirmado and (ultimo_aviso is None or
                              ahora - datetime.strptime(ultimo_aviso, "%Y-%m-%d %H:%M:%S")
                              >= timedelta(minutes=ALERTA_SIN_TWS_REPETIR_MIN))

    desde = inicio.strftime("%H:%M")
    mensaje = (f"El monitor intraday ({PLATAFORMA} {MODO}) está corriendo SIN conexión a TWS "
               f"(puerto {puerto}) desde las {desde}. Solo registra señales: NO envía órdenes.")
    _guardar_alerta_sin_tws({
        "en_corte": True,
        "inicio_corte": inicio.strftime("%Y-%m-%d %H:%M:%S"),
        "hay_alerta": confirmado,                  # la GUI solo avisa si el corte ya es largo
        "fecha": hoy,
        "desde": desde,
        "ultimo_aviso": ahora.strftime("%Y-%m-%d %H:%M:%S") if repetir else ultimo_aviso,
        "mensaje": mensaje,
    })
    if not confirmado:
        log(f"Sin TWS desde las {desde} ({int(duracion.total_seconds())} s). "
            f"Se avisará si supera {ALERTA_SIN_TWS_MIN_CORTE_MIN} min.", "WARN")
    if repetir:
        _mostrar_popup("Monitor intraday SIN TWS",
                       mensaje + f"\n\nAbrí TWS (puerto {puerto}); el monitor se reconecta solo en el próximo ciclo.")


def limpiar_alerta_sin_tws():
    """Al reconectar con TWS, cierra el corte y desactiva la alerta (se conserva el archivo como historial)."""
    try:
        alerta = _leer_alerta_sin_tws()
        if alerta.get("en_corte") or alerta.get("hay_alerta"):
            avisada = alerta.get("hay_alerta")
            alerta["en_corte"] = False
            alerta["hay_alerta"] = False
            alerta["resuelta"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            _guardar_alerta_sin_tws(alerta)
            log("Conexión a TWS restablecida." + (" Alerta sin TWS desactivada." if avisada else
                                                  " (corte breve, sin aviso)"))
    except Exception as e:
        log(f"Error limpiando alerta sin TWS: {e}", "WARN")


def obtener_cierre_anterior(ticker):
    """Obtiene el precio de cierre del día anterior desde el CSV"""
    try:
        df = pd.read_csv(AUTO_UPDATE_LOG)
        df_ticker = df[df['Ticker'] == ticker].sort_values('Date')

        if not df_ticker.empty:
            return df_ticker.iloc[-1]['Close']
    except Exception as e:
        log(f"Error obteniendo cierre de {ticker}: {e}", "ERROR")

    return None


def obtener_tendencia_larga(ticker):
    """
    Obtiene la tendencia larga del ticker desde historial_senales.json.

    Busca la señal más reciente del ticker en cualquier slot y extrae
    el campo tendencia_larga (formato "+80", "-20", etc.).
    """
    try:
        # Primero buscar en historial_senales.json (fuente de verdad)
        with open(HISTORIAL_SENALES_FILE, 'r', encoding='utf-8') as f:
            senales = json.load(f)

        # Buscar la señal más reciente del ticker en cualquier slot
        mejor_fecha = None
        tendencia_valor = None

        for slot_id in ["1", "2", "3", "4", "5"]:
            if slot_id in senales.get("senales_por_slot", {}):
                # Recorrer desde el final (más reciente)
                for senal in reversed(senales["senales_por_slot"][slot_id]):
                    if senal.get("symbol") == ticker:
                        fecha = senal.get("fecha_generacion", "")
                        tend_str = senal.get("tendencia_larga", "")

                        if tend_str is not None and tend_str not in ["N/A", ""]:
                            if mejor_fecha is None or fecha > mejor_fecha:
                                mejor_fecha = fecha
                                # Convertir "+80" (str) o 80 (int/float) a 80.0
                                try:
                                    if isinstance(tend_str, str):
                                        tendencia_valor = float(tend_str.replace("+", ""))
                                    else:
                                        tendencia_valor = float(tend_str)
                                except (ValueError, TypeError):
                                    tendencia_valor = 0
                        break  # Solo la más reciente de este slot

        if tendencia_valor is not None:
            return tendencia_valor

    except Exception as e:
        log(f"Error obteniendo tendencia de {ticker} desde historial_senales: {e}", "WARN")

    # Fallback: calcular desde el CSV si no se encontró en historial_senales
    try:
        df = pd.read_csv(AUTO_UPDATE_LOG)
        df_ticker = df[df['Ticker'] == ticker].sort_values('Date')

        if len(df_ticker) >= 30:
            precio_30d = df_ticker.iloc[-30]['Close']
            precio_actual = df_ticker.iloc[-1]['Close']
            tendencia = ((precio_actual - precio_30d) / precio_30d) * 100
            log(f"{ticker}: Tendencia calculada desde CSV: {tendencia:.1f}", "WARN")
            return round(tendencia, 1)
    except Exception as e:
        log(f"Error calculando tendencia desde CSV: {e}", "WARN")

    return 0


def obtener_max_12_meses(ticker):
    """Obtiene el precio máximo de los últimos 12 meses"""
    try:
        df = pd.read_csv(AUTO_UPDATE_LOG)
        df['Date'] = pd.to_datetime(df['Date'])

        # Filtrar últimos 12 meses
        fecha_limite = datetime.now() - timedelta(days=365)
        df_ticker = df[(df['Ticker'] == ticker) & (df['Date'] >= fecha_limite)]

        if not df_ticker.empty:
            return df_ticker['High'].max()
    except Exception as e:
        log(f"Error obteniendo máx 12m de {ticker}: {e}", "WARN")

    return None


def obtener_max_compras_permitidas(tendencia_larga, precio_actual, max_12m):
    """
    Determina el máximo de compras permitidas según tendencia larga.

    Reglas:
    - Tendencia +40 a +100 (y <-10% del máx 12m): 5 compras
    - Tendencia +10 a +39: 3 compras
    - Tendencia 0 a -30: 2 compras
    - Tendencia -40 a -100: 1 compra
    """
    # Verificar si está <-10% del máximo
    distancia_max = 0
    if max_12m and max_12m > 0:
        distancia_max = ((precio_actual - max_12m) / max_12m) * 100

    if tendencia_larga >= 40 and tendencia_larga <= 100:
        if distancia_max <= -10:  # Está más de 10% abajo del máximo
            return 5
        else:
            return 3  # Si no cumple la condición, reducir a 3
    elif tendencia_larga >= 10 and tendencia_larga < 40:
        return 3
    elif tendencia_larga >= -30 and tendencia_larga < 10:
        return 2
    else:  # tendencia < -30
        return 1


def obtener_max_ventas_permitidas(tendencia_larga):
    """
    Determina el máximo de ventas permitidas según tendencia larga.
    Lógica inversa a compras.
    """
    if tendencia_larga <= -40:
        return 5
    elif tendencia_larga <= -10 and tendencia_larga > -40:
        return 3
    elif tendencia_larga <= 30 and tendencia_larga > -10:
        return 2
    else:  # tendencia > 30
        return 1


def _obtener_cartera_desde_sync(ticker):
    """
    Lee la cantidad de acciones del sync IBKR solo si fue realizado HOY.
    Si el sync es de un día anterior, retorna None para usar el historial.
    """
    try:
        with open(HISTORIAL_OPS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        sync_key = "ultimo_sync_paper" if MODO == "Paper" else "ultimo_sync_real"
        plat_config = data.get("config_plataformas", {}).get(PLATAFORMA, {})
        sync_data = plat_config.get(sync_key, {})
        fecha_sync = sync_data.get("fecha", "")
        hoy = datetime.now().strftime("%Y-%m-%d")
        if not fecha_sync.startswith(hoy):
            return None
        # Sync de HOY: un ticker ausente significa 0 acciones (el sync solo guarda
        # cantidades > 0). NO caer al fallback: suma historial + log del monitor y
        # cuenta dos veces las compras del monitor ya importadas por el sync
        # (bug 22/09/2026: AAPL cartera=0 se calculo como 2 y se vendio en corto).
        posiciones = sync_data.get("posiciones", {})
        return int(posiciones.get(ticker, 0))
    except Exception as e:
        log(f"Error leyendo sync IBKR para {ticker}: {e}", "WARN")
    return None


def _leer_precios_compra(ticker):
    """
    Lee todos los precios de compra registrados para el ticker desde:
    - historial_operaciones.json: trades sincronizados desde IBKR o manuales
    - monitoreo_intraday_log.json: trades generados por el monitor intraday

    Retorna lista de precios (un precio por acción, expandido por cantidad),
    ordenada de menor a mayor.
    """
    todas_compras = []

    try:
        with open(HISTORIAL_OPS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for op in data.get("operaciones", []):
            if (op.get("ticker_symbol") == ticker and
                op.get("plataforma") == PLATAFORMA and
                op.get("modo", "").lower() == MODO.lower() and
                op.get("tipo") == "compra"):
                precio = op.get("precio", 0)
                cantidad = op.get("cantidad", 1)
                if precio > 0:
                    todas_compras.extend([precio] * cantidad)
    except Exception as e:
        log(f"Error leyendo historial_operaciones para {ticker}: {e}", "WARN")

    try:
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            for entry in log_data:
                if (entry.get("ticker") == ticker and
                    entry.get("plataforma") == PLATAFORMA and
                    entry.get("modo", "").lower() == MODO.lower() and
                    entry.get("ejecutado") is True and
                    entry.get("tipo") == "compra"):
                    precio = entry.get("precio", 0)
                    cantidad = entry.get("cantidad", 1)
                    if precio > 0:
                        todas_compras.extend([precio] * cantidad)
    except Exception as e:
        log(f"Error leyendo monitor log para {ticker}: {e}", "WARN")

    todas_compras.sort()
    return todas_compras


def obtener_cartera_actual(ticker):
    """
    Obtiene la cantidad de acciones en cartera para el ticker.
    Usa el sync IBKR si fue realizado HOY (posiciones reales confirmadas).
    Si no hay sync de hoy, calcula compras - ventas desde el historial completo
    (historial_operaciones.json + monitoreo_intraday_log.json).
    """
    cartera_sync = _obtener_cartera_desde_sync(ticker)
    if cartera_sync is not None:
        return cartera_sync

    # Fallback: calcular desde historial completo de operaciones
    total_compras = 0
    total_ventas = 0

    try:
        with open(HISTORIAL_OPS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for op in data.get("operaciones", []):
            if (op.get("ticker_symbol") == ticker and
                op.get("plataforma") == PLATAFORMA and
                op.get("modo", "").lower() == MODO.lower()):
                if op.get("tipo") == "compra":
                    total_compras += op.get("cantidad", 0)
                elif op.get("tipo") == "venta":
                    total_ventas += op.get("cantidad", 0)
    except Exception as e:
        log(f"Error leyendo historial_operaciones para cartera de {ticker}: {e}", "WARN")

    try:
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                log_data = json.load(f)
            for entry in log_data:
                if (entry.get("ticker") == ticker and
                    entry.get("plataforma") == PLATAFORMA and
                    entry.get("modo", "").lower() == MODO.lower() and
                    entry.get("ejecutado") is True):
                    if entry.get("tipo") == "compra":
                        total_compras += entry.get("cantidad", 0)
                    elif entry.get("tipo") == "venta":
                        total_ventas += entry.get("cantidad", 0)
    except Exception as e:
        log(f"Error leyendo monitor log para cartera de {ticker}: {e}", "WARN")

    return max(0, total_compras - total_ventas)


def obtener_limite_acciones(ticker):
    """
    Obtiene el límite máximo de acciones desde parametros_activos.json.
    Busca en todos los slots y retorna el límite (default 10).
    """
    try:
        with open(PARAMETROS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Buscar en cualquier slot (todos deberían tener el mismo límite)
        for slot_id in ["1", "2", "3", "4", "5"]:
            slot = data.get("slots", {}).get(slot_id, {})
            for param in slot.get("parametros_activos", []):
                if param.get("ticker_symbol") == ticker:
                    limite = param.get("limite_valor", 10)
                    return int(limite)
    except Exception as e:
        log(f"Error obteniendo límite de {ticker}: {e}", "WARN")

    return 10  # Default


def obtener_precio_compra_minimo(ticker):
    """
    Obtiene el precio de compra más bajo de las acciones actualmente en cartera.
    Usa la cartera real (sync IBKR o fallback operaciones) para saber cuántas
    acciones quedan, y aplica Menor Valor Primero sobre el historial de compras
    para determinar cuáles siguen en cartera (las más caras).

    Returns:
        float: Precio mínimo de compra en cartera actual, o None si cartera vacía
    """
    try:
        cartera = obtener_cartera_actual(ticker)
        if cartera == 0:
            return None

        precios_compra = _leer_precios_compra(ticker)
        if not precios_compra:
            return None

        # Menor Valor Primero: las más baratas se vendieron antes.
        # Las que quedan en cartera son las N más caras (últimas en la lista ordenada).
        en_cartera = precios_compra[-cartera:]
        return min(en_cartera)

    except Exception as e:
        log(f"Error obteniendo precio compra mínimo de {ticker}: {e}", "WARN")

    return None


# Constante para ganancia mínima (fallback cuando no hay dato dinámico del Slot 6)
GANANCIA_MINIMA_PCT = 3.0  # 3%

# --- TOMA DE GANANCIA (take-profit) ---
# Si el precio pega un pico grande, tomar ganancia AUNQUE la tendencia alcista
# limite las ventas escalonadas (obtener_max_ventas_permitidas devuelve 1 con
# tendencia > 30). Sin esto, un salto intradiario fuerte se pierde: el mismo
# salto vuelve la tendencia alcista y el sistema se auto-limita a no vender.
# La ganancia se mide sobre el costo REAL en cartera (Menor Valor Primero).
# Desde v1.3.0 exige ADEMÁS un pico extraordinario del día (>= ganancia_min +
# TAKE_PROFIT_PICO_EXTRA_PCT sobre el cierre anterior): antes se disparaba en la
# apertura con el día plano y liquidaba la posición a diario en tendencia alcista.
# Las subidas normales (+3%...) las cubren las ventas escalonadas.
TAKE_PROFIT_PCT = 8.0          # % de ganancia sobre costo en cartera que fuerza la venta
TAKE_PROFIT_MAX_VENTAS = 2     # máximo de ventas de toma-de-ganancia por día y ticker
TAKE_PROFIT_PICO_EXTRA_PCT = 3.0  # pico del día exigido = ganancia_min + este valor (3% → +6%)


def _buscar_entrada_slot6_hoy():
    """
    Busca la entrada del Slot 6 de hoy para PLATAFORMA/MODO en decisiones_claude.json.
    Retorna el dict de la entrada o None. Acepta fecha_analisis, fecha_trading o fecha.
    """
    try:
        with open(DECISIONES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        for e in reversed(data.get('decisiones', [])):
            if (e.get('plataforma') == PLATAFORMA and
                    e.get('modo', '').lower() == MODO.lower()):
                if (e.get('fecha_analisis', '').startswith(fecha_hoy) or
                        e.get('fecha_trading', '') == fecha_hoy or
                        e.get('fecha', '') == fecha_hoy):
                    return e
    except Exception as e:
        log(f"Error leyendo decisiones_claude.json: {e}", "WARN")
    return None


def obtener_ganancia_min_dinamica(ticker):
    """
    Lee la ganancia mínima dinámica del Slot 6 de hoy para este ticker.
    Retorna GANANCIA_MINIMA_PCT si no hay datos disponibles.
    """
    try:
        entrada = _buscar_entrada_slot6_hoy()
        if entrada:
            for t in entrada.get('decisiones_tickers', []):
                if t.get('ticker') == ticker:
                    val = t.get('ganancia_minima_dinamica')
                    if val is not None:
                        return float(val)
    except Exception as e:
        log(f"Error leyendo ganancia_min_dinamica de {ticker}: {e}", "WARN")

    return GANANCIA_MINIMA_PCT


def obtener_limite_dinamico_slot6(ticker):
    """
    Lee el límite dinámico de acciones del Slot 6 de hoy para este ticker.
    Retorna el valor si existe, o None si no hay análisis de hoy.
    Cuando es menor que el límite base, indica que el precio está en zona alta
    históricamente y el monitor debe usar niveles de compra conservadores (-5%, -6%).
    """
    try:
        entrada = _buscar_entrada_slot6_hoy()
        if entrada:
            for t in entrada.get('decisiones_tickers', []):
                if t.get('ticker') == ticker:
                    val = t.get('limite_acciones')
                    if val is not None:
                        return int(val)
    except Exception as e:
        log(f"Error leyendo límite dinámico Slot 6 de {ticker}: {e}", "WARN")

    return None


def calcular_niveles_dinamicos(ganancia_min):
    """
    Calcula los niveles de compra y venta escalonada basados en la ganancia mínima dinámica.

    El primer nivel (base) arranca en la ganancia_min. Los siguientes niveles
    añaden +2%, +3%, +4%, +5% al base, dando 5 niveles en total.
    (El salto inicial base->2do nivel es de 2 puntos; luego de a 1 punto.)

    Ejemplo con ganancia_min=6%:
      Compras desde cierre: -6%, -8%, -9%, -10%, -11%
      Ventas desde cierre:  +6%, +8%, +9%, +10%, +11%

    Ejemplo con ganancia_min=3% (fallback):
      Compras: -3%, -5%, -6%, -7%, -8%
      Ventas:  +3%, +5%, +6%, +7%, +8%
    """
    g = ganancia_min
    niveles_compra = [
        -g / 100,
        -(g + 2) / 100,
        -(g + 3) / 100,
        -(g + 4) / 100,
        -(g + 5) / 100,
    ]
    niveles_venta = [
        +g / 100,
        +(g + 2) / 100,
        +(g + 3) / 100,
        +(g + 4) / 100,
        +(g + 5) / 100,
    ]
    return niveles_compra, niveles_venta


def verificar_tendencia_mercado():
    """
    Verifica si el mercado está en tendencia alcista fuerte.
    Criterio: SPY cierre > media móvil 50 días.
    Returns True si alcista, False si neutral/bajista.
    """
    try:
        df = pd.read_csv(AUTO_UPDATE_LOG)
        df_spy = df[df['Ticker'] == 'SPY'].copy()
        df_spy['Date'] = pd.to_datetime(df_spy['Date'])
        df_spy = df_spy.sort_values('Date')

        if len(df_spy) < 50:
            return False

        cierre_actual = float(df_spy['Close'].iloc[-1])
        media_50d = float(df_spy['Close'].iloc[-50:].mean())
        alcista = cierre_actual > media_50d
        log(f"Tendencia mercado: SPY={cierre_actual:.2f} vs MA50={media_50d:.2f} -> {'ALCISTA' if alcista else 'NEUTRAL/BAJISTA'}")
        return alcista
    except Exception as e:
        log(f"Error verificando tendencia mercado: {e}", "WARN")
        return False


def obtener_precio_actual_yfinance(ticker):
    """Obtiene el precio actual usando yfinance"""
    try:
        tk = yf.Ticker(ticker)
        # Intentar datos intraday primero
        data = tk.history(period="1d", interval="1m")
        if data is not None and not data.empty:
            return float(data['Close'].iloc[-1])

        # Fallback a datos diarios
        data = tk.history(period="5d")
        if data is not None and not data.empty:
            return float(data['Close'].iloc[-1])
    except Exception as e:
        log(f"Error yfinance {ticker}: {e}", "WARN")
    return None


def conectar_ibkr(puerto=PUERTO_PAPER):
    """Intenta conectar a TWS/IB Gateway"""
    ib = IB()
    try:
        ib.connect('127.0.0.1', puerto, clientId=CLIENT_ID, timeout=5)
        return ib
    except Exception as e:
        log(f"No se pudo conectar a TWS (puerto {puerto}): {e}", "WARN")
        return None


def obtener_precio_actual_ibkr(ib, ticker):
    """Obtiene el precio actual desde IBKR"""
    import math

    try:
        contract = Stock(ticker, 'SMART', 'USD')
        ib.qualifyContracts(contract)

        # snapshot=True: petición única, se auto-cancela al recibir datos
        ticker_data = ib.reqMktData(contract, '', True, False)
        ib.sleep(2)

        precio = ticker_data.last
        if precio and not math.isnan(precio) and precio > 0:
            return precio

        bid = ticker_data.bid
        ask = ticker_data.ask
        if (bid and ask and not math.isnan(bid) and not math.isnan(ask)
                and bid > 0 and ask > 0):
            return (bid + ask) / 2

    except Exception as e:
        log(f"Error IBKR precio {ticker}: {e}", "WARN")

    return None


def obtener_capital_disponible(ib):
    """Obtiene el capital disponible en la cuenta (BuyingPower o NetLiquidation)"""
    try:
        account_values = ib.accountValues()

        # Prioridad: BuyingPower > AvailableFunds > NetLiquidation
        buying_power = None
        available_funds = None
        net_liquidation = None

        for av in account_values:
            # BuyingPower es el mejor indicador de lo que puedes comprar
            if av.tag == "BuyingPower":
                try:
                    bp = float(av.value)
                    if bp > 0 and (buying_power is None or bp > buying_power):
                        buying_power = bp
                except:
                    pass
            # AvailableFunds también funciona
            elif av.tag == "AvailableFunds":
                try:
                    af = float(av.value)
                    if af > 0 and (available_funds is None or af > available_funds):
                        available_funds = af
                except:
                    pass
            # NetLiquidation como fallback (valor total de la cuenta)
            elif av.tag == "NetLiquidation":
                try:
                    nl = float(av.value)
                    if nl > 0 and (net_liquidation is None or nl > net_liquidation):
                        net_liquidation = nl
                except:
                    pass

        # Retornar el primero disponible
        if buying_power and buying_power > 0:
            return buying_power
        if available_funds and available_funds > 0:
            return available_funds
        if net_liquidation and net_liquidation > 0:
            return net_liquidation

        # Para cuentas Paper, asumir capital suficiente si no se pudo obtener
        if MODO == "Paper":
            log("Usando capital default para Paper (no se pudo obtener de TWS)", "WARN")
            return 100000  # Capital default para Paper

    except Exception as e:
        log(f"Error obteniendo capital: {e}", "WARN")
        if MODO == "Paper":
            return 100000  # Capital default para Paper
    return 0


def enviar_orden_compra(ib, ticker, cantidad, precio_limite=None):
    """Envía una orden de compra a IBKR"""
    try:
        contract = Stock(ticker, 'SMART', 'USD')
        ib.qualifyContracts(contract)

        # Usar orden de mercado para ejecución inmediata
        order = MarketOrder('BUY', cantidad)

        trade = ib.placeOrder(contract, order)
        ib.sleep(2)

        log(f"Orden de COMPRA enviada: {ticker} x{cantidad}", "INFO")
        return True
    except Exception as e:
        log(f"Error enviando orden compra {ticker}: {e}", "ERROR")
        return False


def obtener_cantidad_vendible_ibkr(ib, ticker):
    """Acciones que se pueden vender YA según IBKR: posición real menos las
    órdenes SELL abiertas de cualquier cliente (p.ej. las órdenes Slot 6 que
    envía enviar_ordenes_ibkr). Evita vender en corto y que el monitor y el
    Slot 6 vendan las mismas acciones (bug 22/09/2026 META: 2 en cartera, 3 ventas)."""
    posicion = sum(p.position for p in ib.positions()
                   if p.contract.symbol == ticker and p.contract.secType == 'STK')
    pendientes = 0
    for t in ib.reqAllOpenOrders():
        if t.contract.symbol == ticker and t.order.action == 'SELL':
            pendientes += t.order.totalQuantity - (t.orderStatus.filled or 0)
    return int(posicion - pendientes)


def obtener_cartera_ibkr(ib, ticker):
    """Cartera en tiempo real según IBKR. Retorna (posicion, posicion_para_limite):
    posicion_para_limite suma las órdenes BUY abiertas de cualquier cliente (p.ej. la
    orden Slot 6 del día). El sync matinal no ve las compras ejecutadas después
    (bug 12/10/2026 COHR: Slot 6 compró 1 y el monitor 5 más con límite 5 -> 6/5)."""
    posicion = sum(p.position for p in ib.positions()
                   if p.contract.symbol == ticker and p.contract.secType == 'STK')
    pendientes = 0
    for t in ib.reqAllOpenOrders():
        if t.contract.symbol == ticker and t.order.action == 'BUY':
            pendientes += t.order.totalQuantity - (t.orderStatus.filled or 0)
    return int(posicion), int(posicion + pendientes)


def enviar_orden_venta(ib, ticker, cantidad, precio_limite=None):
    """Envía una orden de venta a IBKR (solo si hay acciones vendibles reales)"""
    try:
        vendible = obtener_cantidad_vendible_ibkr(ib, ticker)
        if vendible < cantidad:
            log(f"{ticker}: VENTA BLOQUEADA - IBKR vendible={vendible} "
                f"(posición menos órdenes SELL abiertas) < {cantidad}. Se evita venta en corto.",
                "WARN")
            return False

        contract = Stock(ticker, 'SMART', 'USD')
        ib.qualifyContracts(contract)

        order = MarketOrder('SELL', cantidad)

        trade = ib.placeOrder(contract, order)
        ib.sleep(2)

        log(f"Orden de VENTA enviada: {ticker} x{cantidad}", "INFO")
        return True
    except Exception as e:
        log(f"Error enviando orden venta {ticker}: {e}", "ERROR")
        return False


# =============================================================================
# SELECCIÓN DINÁMICA DE TICKERS
# =============================================================================

def obtener_tickers_a_monitorear():
    """
    Determina dinámicamente qué tickers monitorear para PLATAFORMA/MODO.

    Incluye tickers que cumplan AL MENOS UNA condición:
    1. Tienen señales activas (COMPRAR o VENDER) en la fecha más reciente del historial
    2. Tienen posiciones activas (acciones > 0) en la cartera

    Solo se consideran tickers registrados en tickers_descarga.json para
    la PLATAFORMA/MODO configurados. Si no se encuentra ninguno, retorna
    la lista fija TICKERS_MONITOREO como fallback.
    """
    # --- Paso 1: Tickers registrados para esta plataforma/modo ---
    tickers_plataforma = set()
    try:
        with open(TICKERS_DESCARGA_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
        modos = config.get("plataformas", {}).get(PLATAFORMA, {}).get("modos", {})
        tickers_plataforma = set(modos.get(MODO, {}).get("tickers", []))
    except Exception as e:
        log(f"Error leyendo tickers_descarga.json: {e}", "WARN")

    if not tickers_plataforma:
        log(f"Sin tickers configurados para {PLATAFORMA}/{MODO}. Usando fallback.", "WARN")
        return list(TICKERS_MONITOREO)

    tickers_resultado = set()

    # --- Paso 2: Tickers con señales activas (COMPRAR o VENDER) ---
    try:
        with open(HISTORIAL_SENALES_FILE, 'r', encoding='utf-8') as f:
            historial = json.load(f)

        # Determinar la fecha más reciente para esta plataforma/modo
        fecha_reciente = None
        for slot_id in ["1", "2", "3", "4", "5", "6"]:
            for s in historial.get("senales_por_slot", {}).get(slot_id, []):
                if (s.get("plataforma") == PLATAFORMA and
                        s.get("modo", "").lower() == MODO.lower()):
                    f_str = s.get("fecha_generacion", "")[:10]
                    if f_str and (fecha_reciente is None or f_str > fecha_reciente):
                        fecha_reciente = f_str

        if fecha_reciente:
            for slot_id in ["1", "2", "3", "4", "5", "6"]:
                for s in historial.get("senales_por_slot", {}).get(slot_id, []):
                    if (s.get("plataforma") != PLATAFORMA or
                            s.get("modo", "").lower() != MODO.lower() or
                            s.get("fecha_generacion", "")[:10] != fecha_reciente):
                        continue
                    ticker = s.get("symbol", "")
                    if ticker not in tickers_plataforma:
                        continue
                    opc_c = str(s.get("opc_compra", "") or "").upper()
                    opc_v = str(s.get("opc_venta", "") or "").upper()
                    cant_c = s.get("cant_compra", 0) or 0
                    cant_v = s.get("cant_venta", 0) or 0
                    if "COMPRAR" in opc_c or "VENDER" in opc_v or cant_c > 0 or cant_v > 0:
                        tickers_resultado.add(ticker)
    except Exception as e:
        log(f"Error leyendo historial_senales.json: {e}", "WARN")

    # --- Paso 3: Tickers con posiciones activas (acciones en cartera) ---
    try:
        with open(HISTORIAL_OPS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Intentar desde sync (más preciso)
        sync_key = "ultimo_sync_paper" if MODO.lower() == "paper" else "ultimo_sync_real"
        plat_data = data.get("config_plataformas", {}).get(PLATAFORMA, {})
        if sync_key in plat_data:
            for ticker, qty in plat_data[sync_key].get("posiciones", {}).items():
                if qty > 0 and ticker in tickers_plataforma:
                    tickers_resultado.add(ticker)
        else:
            # Calcular desde historial de operaciones
            cartera = {}
            for op in data.get("operaciones", []):
                if (op.get("plataforma") == PLATAFORMA and
                        op.get("modo", "").lower() == MODO.lower()):
                    ticker = op.get("ticker_symbol", "")
                    if ticker not in tickers_plataforma:
                        continue
                    qty = op.get("cantidad", 0)
                    if op.get("tipo") == "compra":
                        cartera[ticker] = cartera.get(ticker, 0) + qty
                    else:
                        cartera[ticker] = cartera.get(ticker, 0) - qty
            for ticker, qty in cartera.items():
                if qty > 0:
                    tickers_resultado.add(ticker)
    except Exception as e:
        log(f"Error leyendo historial_operaciones.json: {e}", "WARN")

    if tickers_resultado:
        resultado = sorted(tickers_resultado)
        log(f"Tickers a monitorear ({PLATAFORMA}/{MODO}): {resultado}")
        return resultado

    # Fallback si no se encontró nada
    log(f"Sin tickers activos encontrados. Usando fallback: {TICKERS_MONITOREO}", "WARN")
    return list(TICKERS_MONITOREO)


# =============================================================================
# LÓGICA PRINCIPAL DE MONITOREO
# =============================================================================

def procesar_ticker(ib, ticker, estado, modo_test=False, mercado_alcista=False):
    """
    Procesa un ticker: verifica niveles y ejecuta órdenes si corresponde.

    Returns:
        bool: True si se ejecutó alguna operación
    """
    # Inicializar estado del ticker si no existe
    if ticker not in estado["tickers"]:
        estado["tickers"][ticker] = {
            "compras_escalonadas": 0,
            "ventas_escalonadas": 0,
            "take_profit_ventas": 0,
            "niveles_compra_alcanzados": [],
            "niveles_venta_alcanzados": [],
            "ultima_actualizacion": None
        }

    estado_ticker = estado["tickers"][ticker]

    # Obtener datos necesarios
    cierre = obtener_cierre_anterior(ticker)
    if not cierre:
        log(f"{ticker}: No se pudo obtener cierre anterior", "WARN")
        return False

    # Obtener precio actual (primero IBKR, si no yfinance)
    precio_actual = None
    if ib and IBKR_PRECIOS_HABILITADO:
        precio_actual = obtener_precio_actual_ibkr(ib, ticker)

    if not precio_actual:
        precio_actual = obtener_precio_actual_yfinance(ticker)

    if not precio_actual:
        log(f"{ticker}: No se pudo obtener precio actual", "WARN")
        return False

    # Obtener tendencia y máximo
    tendencia_larga = obtener_tendencia_larga(ticker)
    max_12m = obtener_max_12_meses(ticker)
    cartera = obtener_cartera_actual(ticker)
    limite_acciones = obtener_limite_acciones(ticker)

    # Con TWS conectado, la cartera sale de IBKR en tiempo real (incluye lo comprado
    # hoy después del sync). Para el límite se suman además las compras pendientes.
    cartera_limite = cartera
    if ib:
        try:
            cartera, cartera_limite = obtener_cartera_ibkr(ib, ticker)
        except Exception as e:
            log(f"{ticker}: No se pudo leer la cartera de IBKR, uso historial: {e}", "WARN")

    # Calcular límites
    max_compras = obtener_max_compras_permitidas(tendencia_larga, precio_actual, max_12m)
    max_ventas = obtener_max_ventas_permitidas(tendencia_larga)

    # Niveles dinámicos según ganancia mínima del Slot 6
    ganancia_min = obtener_ganancia_min_dinamica(ticker)
    niveles_compra, niveles_venta = calcular_niveles_dinamicos(ganancia_min)
    if ganancia_min != GANANCIA_MINIMA_PCT:
        log(f"{ticker}: ganancia_min dinámica={ganancia_min:.1f}% (Slot 6) -> "
            f"compras {[f'{n*100:.0f}%' for n in niveles_compra]}")

    # Si el Slot 6 activó un límite dinámico reducido (precio en zona alta),
    # usar niveles de compra más conservadores: solo -5% y -6%
    limite_slot6 = obtener_limite_dinamico_slot6(ticker)
    if limite_slot6 is not None and limite_slot6 < limite_acciones:
        niveles_compra = [-0.05, -0.06]
        log(f"{ticker}: Límite dinámico Slot 6 activo ({limite_slot6} < base {limite_acciones}). "
            f"Compras conservadoras: -5%, -6%")

    # Verificar si ya alcanzó el límite de acciones
    if cartera_limite >= limite_acciones:
        log(f"{ticker}: LÍMITE DE ACCIONES ALCANZADO ({cartera_limite}/{limite_acciones}). No se permiten más compras.")
        # Marcar todos los niveles de compra como alcanzados para evitar intentos
        estado_ticker["niveles_compra_alcanzados"] = list(range(2, len(niveles_compra) + 2))

    # Calcular variación actual
    variacion_pct = ((precio_actual - cierre) / cierre) * 100

    log(f"{ticker}: Cierre=${cierre:.2f}, Actual=${precio_actual:.2f} ({variacion_pct:+.2f}%), "
        f"Tend.L={tendencia_larga:+.1f}, Cartera={cartera}/{limite_acciones}, MaxCompras={max_compras}")

    operacion_realizada = False

    # --- VERIFICAR COMPRAS ESCALONADAS ---
    compras_hechas = estado_ticker["compras_escalonadas"]
    cartera_actual = cartera_limite  # contador en tiempo real: se incrementa con cada compra exitosa

    for i, nivel in enumerate(niveles_compra):
        nivel_num = i + 2  # Nivel 2, 3, 4, 5
        nivel_pct = nivel * 100
        precio_nivel = cierre * (1 + nivel)

        # Verificar si ya se alcanzó este nivel hoy
        if nivel_num in estado_ticker["niveles_compra_alcanzados"]:
            continue

        # Verificar si el precio actual está en o debajo del nivel
        if precio_actual <= precio_nivel:
            log(f"{ticker}: Nivel de compra {nivel_num} alcanzado (${precio_nivel:.2f}, {nivel_pct:.0f}%)")

            # Verificar límite con cartera actualizada en tiempo real
            if cartera_actual >= limite_acciones:
                log(f"{ticker}: No se puede comprar - limite de acciones ({cartera_actual}/{limite_acciones})", "WARN")
                estado_ticker["niveles_compra_alcanzados"].append(nivel_num)
                continue

            # Verificar si podemos comprar más
            total_compras = compras_hechas  # escalonadas del monitor hoy (tope independiente del Slot 6)

            if total_compras < max_compras:
                # Verificar capital
                capital = obtener_capital_disponible(ib) if ib else 0
                costo_estimado = precio_actual * 1.01  # +1% margen

                if capital >= costo_estimado or modo_test:
                    log(f"{ticker}: COMPRA ESCALONADA nivel {nivel_num} @ ${precio_actual:.2f}")

                    if not modo_test:
                        exito = enviar_orden_compra(ib, ticker, 1)
                    else:
                        exito = True
                        if ib:
                            log(f"[TEST] Simularía compra de {ticker} x1 @ ${precio_actual:.2f}")
                        else:
                            log(f"[SEÑAL] COMPRA detectada: {ticker} x1 @ ${precio_actual:.2f} (TWS no disponible)", "WARN")

                    if exito:
                        estado_ticker["compras_escalonadas"] += 1
                        compras_hechas += 1
                        cartera_actual += 1  # actualizar contador en tiempo real
                        estado_ticker["niveles_compra_alcanzados"].append(nivel_num)
                        registrar_operacion_log(ticker, "compra", nivel_num, precio_actual, 1, not modo_test)
                        operacion_realizada = True
                else:
                    log(f"{ticker}: Capital insuficiente (${capital:.2f} < ${costo_estimado:.2f})", "WARN")
                    estado_ticker["niveles_compra_alcanzados"].append(nivel_num)  # Marcar como alcanzado
            else:
                log(f"{ticker}: Maximo de compras alcanzado ({total_compras}/{max_compras})")
                estado_ticker["niveles_compra_alcanzados"].append(nivel_num)

    # --- TOMA DE GANANCIA (take-profit) ---
    # Independiente del tope por tendencia: ante un pico grande, vende para tomar
    # ganancia aunque max_ventas la haya limitado. Respeta cartera, costo real y
    # límite. Se ejecuta 1 acción por ciclo hasta TAKE_PROFIT_MAX_VENTAS por día.
    tp_ventas = estado_ticker.get("take_profit_ventas", 0)
    pico_tp = ganancia_min + TAKE_PROFIT_PICO_EXTRA_PCT
    if cartera > 0 and tp_ventas < TAKE_PROFIT_MAX_VENTAS and variacion_pct >= pico_tp:
        precio_compra_min_tp = obtener_precio_compra_minimo(ticker)
        if precio_compra_min_tp:
            ganancia_tp = ((precio_actual - precio_compra_min_tp) / precio_compra_min_tp) * 100
            if ganancia_tp >= TAKE_PROFIT_PCT:
                log(f"{ticker}: TOMA DE GANANCIA {ganancia_tp:.1f}% >= {TAKE_PROFIT_PCT:.0f}% "
                    f"con pico del día {variacion_pct:+.1f}% >= +{pico_tp:.0f}% "
                    f"(costo ${precio_compra_min_tp:.2f}, precio ${precio_actual:.2f}) - "
                    f"vende 1 pese al tope por tendencia")

                if not modo_test:
                    exito_tp = enviar_orden_venta(ib, ticker, 1)
                else:
                    exito_tp = True
                    if ib:
                        log(f"[TEST] Simularía toma de ganancia {ticker} x1 @ ${precio_actual:.2f}")
                    else:
                        log(f"[SEÑAL] TOMA DE GANANCIA detectada: {ticker} x1 @ "
                            f"${precio_actual:.2f} (TWS no disponible)", "WARN")

                if exito_tp:
                    estado_ticker["take_profit_ventas"] = tp_ventas + 1
                    registrar_operacion_log(ticker, "venta", "TP", precio_actual, 1, not modo_test)
                    operacion_realizada = True
                    cartera -= 1  # Actualizar cartera local

    # --- VERIFICAR VENTAS ESCALONADAS ---
    ventas_hechas = estado_ticker["ventas_escalonadas"]

    for i, nivel in enumerate(niveles_venta):
        nivel_num = i + 2  # Nivel 2, 3, 4, 5
        nivel_pct = nivel * 100
        precio_nivel = cierre * (1 + nivel)

        # Verificar si ya se alcanzó este nivel hoy
        if nivel_num in estado_ticker["niveles_venta_alcanzados"]:
            continue

        # Filtro de tendencia: mercado alcista -> primera venta empieza en +4% (saltar nivel +3%)
        if mercado_alcista and nivel_num == 2:
            continue

        # Verificar si el precio actual está en o arriba del nivel
        if precio_actual >= precio_nivel:
            log(f"{ticker}: Nivel de venta {nivel_num} alcanzado (${precio_nivel:.2f}, +{nivel_pct:.0f}%)")

            # Verificar si podemos vender más
            total_ventas = ventas_hechas  # escalonadas del monitor hoy (tope independiente del Slot 6)

            if total_ventas < max_ventas and cartera > 0:
                # Verificar ganancia mínima del 3%
                precio_compra_min = obtener_precio_compra_minimo(ticker)
                if precio_compra_min:
                    ganancia_pct = ((precio_actual - precio_compra_min) / precio_compra_min) * 100
                    if ganancia_pct < ganancia_min:
                        log(f"{ticker}: Ganancia {ganancia_pct:.1f}% < {ganancia_min:.1f}% mínimo. "
                            f"Compra mín: ${precio_compra_min:.2f}, Venta: ${precio_actual:.2f}", "WARN")
                        estado_ticker["niveles_venta_alcanzados"].append(nivel_num)
                        continue

                log(f"{ticker}: VENTA ESCALONADA nivel {nivel_num} @ ${precio_actual:.2f}")

                if not modo_test:
                    exito = enviar_orden_venta(ib, ticker, 1)
                else:
                    exito = True
                    if ib:
                        log(f"[TEST] Simularía venta de {ticker} x1 @ ${precio_actual:.2f}")
                    else:
                        log(f"[SEÑAL] VENTA detectada: {ticker} x1 @ ${precio_actual:.2f} (TWS no disponible)", "WARN")

                if exito:
                    estado_ticker["ventas_escalonadas"] += 1
                    ventas_hechas += 1  # respetar el tope dentro del mismo ciclo (igual que compras)
                    estado_ticker["niveles_venta_alcanzados"].append(nivel_num)
                    registrar_operacion_log(ticker, "venta", nivel_num, precio_actual, 1, not modo_test)
                    operacion_realizada = True
                    cartera -= 1  # Actualizar cartera local
            else:
                if cartera <= 0:
                    log(f"{ticker}: No hay acciones para vender")
                else:
                    log(f"{ticker}: Máximo de ventas alcanzado ({total_ventas}/{max_ventas})")
                estado_ticker["niveles_venta_alcanzados"].append(nivel_num)

    estado_ticker["ultima_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return operacion_realizada


def bloqueado_sin_slot6():
    """(21/12/2026) Los niveles de compra/venta dependen del Slot 6 de hoy (ganancia mínima
    y límite dinámico). Sin él, el monitor usaba 3% fijo: ahora no opera. Devuelve True
    y muestra la causa si no hay análisis de hoy aprobado."""
    motivo = motivo_sin_slot6(MODO)
    if not motivo:
        return False
    log("=" * 60, "ERROR")
    log(f"MONITOR INTRADAY NO INICIADO ({PLATAFORMA} {MODO})", "ERROR")
    log(f"Causa: {motivo}", "ERROR")
    log("Cuando haya análisis aprobado, el watchdog lo inicia solo (revisa cada 10 min).", "ERROR")
    log("=" * 60, "ERROR")
    return True


def ejecutar_monitoreo(modo_test=False, una_vez=False):
    """
    Loop principal de monitoreo.

    Args:
        modo_test: Si True, no envía órdenes reales
        una_vez: Si True, ejecuta una vez y sale
    """
    log("=" * 60)
    log("INICIANDO MONITOR DE PRECIOS INTRADAY")
    log(f"Plataforma: {PLATAFORMA} / Modo: {'TEST' if modo_test else MODO}")
    log(f"Puerto TWS: {PUERTO_PAPER if MODO == 'Paper' else PUERTO_LIVE}")
    log("=" * 60)

    # Verificar feriado NYSE antes de iniciar
    hoy_str = datetime.now().strftime("%Y-%m-%d")
    if hoy_str in FERIADOS_NYSE:
        log("=" * 60)
        log(f"FERIADO NYSE — Mercado cerrado hoy ({hoy_str})")
        log("El monitor intraday NO se ejecuta en días feriados.")
        log("=" * 60)
        return

    if not modo_test and bloqueado_sin_slot6():
        return
    fecha_slot6 = hoy_str

    # Obtener tickers dinámicamente al inicio
    tickers_monitoreo = obtener_tickers_a_monitorear()
    ultimo_refresh_tickers = datetime.now()

    while True:
        try:
            # Refrescar lista de tickers cada REFRESH_TICKERS_MINUTOS minutos
            minutos_transcurridos = (datetime.now() - ultimo_refresh_tickers).total_seconds() / 60
            if minutos_transcurridos >= REFRESH_TICKERS_MINUTOS:
                nuevos = obtener_tickers_a_monitorear()
                if set(nuevos) != set(tickers_monitoreo):
                    log(f"Lista de tickers actualizada: {tickers_monitoreo} -> {nuevos}")
                    tickers_monitoreo = nuevos
                ultimo_refresh_tickers = datetime.now()

            # Verificar horario de mercado
            if not es_horario_mercado():
                ahora_ny = obtener_hora_ny()
                log(f"Fuera de horario de mercado ({ahora_ny.strftime('%H:%M')} NY). Esperando...")

                if una_vez:
                    log("Modo --once: Saliendo (fuera de horario)")
                    break

                time.sleep(INTERVALO_SEGUNDOS)
                continue

            # Si quedó abierto de un día para otro, exigir el Slot 6 del día nuevo
            hoy_ciclo = datetime.now().strftime("%Y-%m-%d")
            if hoy_ciclo != fecha_slot6:
                if not modo_test and bloqueado_sin_slot6():
                    break
                fecha_slot6 = hoy_ciclo

            # Cargar estado
            estado = cargar_estado_monitoreo()

            # Conectar a IBKR
            puerto = PUERTO_PAPER if MODO == "Paper" else PUERTO_LIVE
            ib = conectar_ibkr(puerto)

            # Fallback: si no hay TWS, usar yfinance para monitorear (sin enviar órdenes)
            modo_solo_monitoreo = False
            if not ib and not modo_test:
                log("Sin conexión a TWS. Usando yfinance para monitoreo (sin órdenes).", "WARN")
                modo_solo_monitoreo = True
                avisar_sin_tws(puerto)
            elif ib:
                limpiar_alerta_sin_tws()

            try:
                # Verificar tendencia de mercado una vez por ciclo
                mercado_alcista = verificar_tendencia_mercado()

                # Procesar cada ticker de la lista dinámica
                if not tickers_monitoreo:
                    log("Sin tickers activos para monitorear en este ciclo.", "WARN")
                for ticker in tickers_monitoreo:
                    procesar_ticker(ib, ticker, estado, modo_test or modo_solo_monitoreo, mercado_alcista)

                # Guardar estado
                guardar_estado_monitoreo(estado)

            finally:
                if ib:
                    ib.disconnect()

            if una_vez:
                log("Modo --once: Ciclo completado, saliendo")
                break

            # Esperar siguiente ciclo
            log(f"Ciclo completado. Esperando {INTERVALO_SEGUNDOS}s...")
            time.sleep(INTERVALO_SEGUNDOS)

        except KeyboardInterrupt:
            log("Interrupción de usuario. Saliendo...")
            break
        except Exception as e:
            log(f"Error en ciclo de monitoreo: {e}", "ERROR")
            if una_vez:
                break
            time.sleep(INTERVALO_SEGUNDOS)


# =============================================================================
# PUNTO DE ENTRADA
# =============================================================================

if __name__ == "__main__":
    if "--verificar-slot6" in sys.argv:   # lo usa watchdog_monitor.ps1 antes de abrir la ventana
        sys.exit(10 if bloqueado_sin_slot6() else 0)

    modo_test = "--test" in sys.argv
    una_vez = "--once" in sys.argv

    # Verificar instancia única via Windows Named Mutex (más confiable que PID/WMIC)
    # El mutex se libera automáticamente cuando el proceso muere, incluso con taskkill /F
    import ctypes
    _MUTEX_NAME = "Global\\TradingMonitorIntraday"
    _mutex_handle = None
    try:
        _mutex_handle = ctypes.windll.kernel32.CreateMutexW(None, True, _MUTEX_NAME)
        if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
            log("Ya existe una instancia corriendo. Cerrando esta instancia.", "WARN")
            ctypes.windll.kernel32.CloseHandle(_mutex_handle)
            sys.exit(0)
    except Exception:
        pass  # Si falla ctypes, continuar

    # Registrar PID propio
    PID_FILE.write_text(str(os.getpid()))

    if modo_test:
        log("MODO TEST ACTIVADO - No se enviarán órdenes reales")

    try:
        ejecutar_monitoreo(modo_test=modo_test, una_vez=una_vez)
    finally:
        try:
            PID_FILE.unlink(missing_ok=True)
        except Exception:
            pass
