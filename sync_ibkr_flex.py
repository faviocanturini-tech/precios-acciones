#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
sync_ibkr_flex.py - Sincroniza posiciones IBKR (Real o Paper) via Flex Web Service
Sin necesidad de TWS. Se ejecuta automáticamente al cierre del mercado.

Uso:
    python sync_ibkr_flex.py              # Sync REAL (config_flex_ibkr.json)
    python sync_ibkr_flex.py --paper      # Sync PAPER (config_flex_ibkr_paper.json)
    python sync_ibkr_flex.py --dry-run    # Solo muestra, no guarda ni commitea
    python sync_ibkr_flex.py --no-push    # Guarda pero no hace git push

Versión: 1.11.0
Fecha: 18/12/2026

v1.11.0: registra resultado y causa de cada intento (estado_sync_ibkr.py), escribe el
         error en el log ANTES del diálogo, oculta el token y agrega --sin-dialogo.

v1.10.0: historial_lock + escritura atómica (incidente 05/10/2026: syncs Real y Paper
         escribieron el historial a la vez y lo corrompieron).
v1.9.1: FIX dedup timezone: comparar el tiempo por el timestamp del exec_id (UTC,
        consistente entre fuentes) en vez del campo 'hora' (sync_flex en ET vs
        sync_ibkr en UTC daban ~4h de diferencia y el dup cross-source se escapaba,
        bug META Paper 14-09 / MSFT 09-09).
v1.9.0: migrado git_commit_push a git_utils (lock compartido + reintento).
v1.8.1: FIX firma de dedup: incluir plataforma+modo. Sin esto, una compra de Real
        se deduplicaba por error contra la misma compra de Paper (GOOGL se opera en
        ambas cuentas) y se perdia -> falso descuadre "IBKR=1, Historial=0".
v1.8.0: dedup endurecido (filtrar_operaciones_nuevas) con 3er nivel por FIRMA de
        fill (ticker+tipo+cantidad+precio+dia + tolerancia de tiempo), para cazar
        el mismo fill capturado por dos fuentes (Flex vs TWS API) con exec_id/hora
        distintos. Preserva fills multiples legitimos (ambos con ib_exec_id distinto).
"""

import os
import sys
import json
import time
import argparse
import subprocess
import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:
    from backports.zoneinfo import ZoneInfo

# Lock + escritura atómica del historial (incidente 05/10/2026: los syncs Real y
# Paper escribieron historial_operaciones.json a la vez y lo corrompieron).
from git_utils import historial_lock, escribir_json_atomico
from estado_sync_ibkr import registrar_intento, ocultar_token

# Rutas
HISTORIAL_FILE  = Path("data/historial_operaciones.json")

# Config y destino segun MODO (Real por defecto; --paper lo cambia en main()).
# Real y Paper usan Flex queries DISTINTAS (cada cuenta tiene su token/query_id).
CONFIG_FILE_REAL   = Path("data/config_flex_ibkr.json")
CONFIG_FILE_PAPER  = Path("data/config_flex_ibkr_paper.json")
ALERTAS_FILE_REAL  = Path("data/alertas_discrepancias.json")
ALERTAS_FILE_PAPER = Path("data/alertas_discrepancias_paper.json")

MODO         = "Real"                 # "Real" o "Paper" (se fija en main segun --paper)
CONFIG_FILE  = CONFIG_FILE_REAL       # config Flex del modo activo
SYNC_CLAVE   = "ultimo_sync_real"     # bloque en config_plataformas.IBKR-UK
ALERTAS_FILE = ALERTAS_FILE_REAL      # archivo de alerta de discrepancias del modo

# Posiciones CORTAS (cantidad < 0) detectadas en OpenPosition. NO se guardan en
# 'posiciones' (los consumidores asumen cantidades >= 0), pero se usan para la
# alerta: un corto nunca es intencional en este sistema (bug 22/09/2026: el
# monitor intradia vendio AAPL/META sin acciones y IBKR abrio cortos).
POSICIONES_CORTAS = {}

# Guard anti-choque: dos tareas pueden disparar el sync con minutos de diferencia
# (la ONLOGON "Al Arrancar" al desbloquear + la programada de las 07:58). IBKR
# rechaza el segundo request con "Statement could not be generated at this time"
# y los fallos repetidos pueden escalar a "Too many failed attempts".
MINUTOS_MIN_ENTRE_SYNCS = 30
DIALOGO_PAYLOAD = Path("data/_sync_dialogo.json")  # payload temporal para el diálogo desacoplado

# URLs Flex Web Service IBKR
FLEX_URL_SEND = "https://gdcdyn.interactivebrokers.com/Universal/servlet/FlexStatementService.SendRequest"
FLEX_URL_GET  = "https://gdcdyn.interactivebrokers.com/Universal/servlet/FlexStatementService.GetStatement"

# Tickers UK conocidos: si IBKR devuelve el símbolo sin .L, lo agregamos
UK_SUFFIXES = {"IGLN", "PPLT", "NUGT", "SPYM"}  # ampliar si se agregan más tickers .L (SPCX es de EE.UU., no va aquí)

# Instante de arranque, para medir cuánto tarda cada paso del sync
_T0 = time.time()


def marca(msg):
    """Imprime msg con hora absoluta y segundos transcurridos desde el arranque.

    flush=True porque el .bat redirige stdout a un archivo: sin esto Python
    bufferea y el log entero se escribe recién al salir el proceso.
    """
    ahora = datetime.now().strftime('%H:%M:%S')
    print(f"[{ahora} +{time.time() - _T0:6.1f}s] {msg}", flush=True)


def cargar_config():
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(
            f"No se encontró {CONFIG_FILE}\n"
            f"Copiá config_flex_ibkr_template.json a {CONFIG_FILE} y completá token y query_id."
        )
    with open(CONFIG_FILE, encoding='utf-8') as f:
        cfg = json.load(f)
    token    = cfg.get('flex_token', '').strip()
    query_id = cfg.get('flex_query_id', '').strip()
    if not token or token == 'TU_TOKEN_AQUI':
        raise ValueError("Completá 'flex_token' en config_flex_ibkr.json")
    if not query_id or query_id == 'TU_QUERY_ID_AQUI':
        raise ValueError("Completá 'flex_query_id' en config_flex_ibkr.json")
    return token, query_id


def _get_con_reintentos(url, params, timeout=30, max_reintentos=4, espera_base=15):
    """requests.get con reintento y backoff ante errores de red/DNS TRANSITORIOS
    (ConnectionError/NameResolutionError/'getaddrinfo failed', o timeout). El DNS
    de IBKR a veces falla y resuelve segundos después; sin esto el sync cortaba al
    primer hipo (Errno 11002). NO reintenta errores HTTP (los maneja el caller)."""
    ultimo_error = None
    for intento in range(1, max_reintentos + 1):
        try:
            return requests.get(url, params=params, timeout=timeout)
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            ultimo_error = e
            if intento < max_reintentos:
                espera = espera_base * intento   # backoff: 15, 30, 45s
                marca(f"  [red] Fallo de conexion/DNS (intento {intento}/{max_reintentos}). "
                      f"Reintentando en {espera}s...")
                time.sleep(espera)
            else:
                marca(f"  [red] Fallo de conexion/DNS persistente tras {max_reintentos} intentos.")
    raise ultimo_error


def solicitar_reporte(token, query_id):
    """Paso 1: Solicita generación del reporte, retorna reference code."""
    resp = _get_con_reintentos(FLEX_URL_SEND, params={'t': token, 'q': query_id, 'v': '3'})
    resp.raise_for_status()
    root = ET.fromstring(resp.text)

    status = root.findtext('Status')
    if status == 'Success':
        ref = root.findtext('ReferenceCode')
        marca(f"  Reporte solicitado. Reference code: {ref}")
        return ref
    else:
        msg = root.findtext('ErrorMessage') or resp.text[:200]
        raise RuntimeError(f"IBKR rechazó el request: {msg}")


def descargar_reporte(token, ref_code, max_intentos=6, espera=10):
    """Paso 2: Descarga el reporte (IBKR puede tardar unos segundos en generarlo)."""
    params = {'q': ref_code, 't': token, 'v': '3'}
    for intento in range(1, max_intentos + 1):
        resp = _get_con_reintentos(FLEX_URL_GET, params=params)
        resp.raise_for_status()
        # Si el reporte no está listo, IBKR devuelve Status=Warn
        if '<Status>Warn</Status>' in resp.text or 'in progress' in resp.text.lower():
            marca(f"  Reporte en generación, esperando {espera}s... ({intento}/{max_intentos})")
            time.sleep(espera)
            continue
        marca(f"  Reporte descargado ({len(resp.text)} bytes)")
        return resp.text
    raise TimeoutError("El reporte no estuvo disponible después de varios intentos")


def parsear_xml(xml_text):
    """Extrae posiciones y cash del XML.
    Retorna (posiciones, cash, currency, cash_por_moneda, stocks_por_moneda, net_liq_base).
    - cash/currency: valor principal (GBP preferido) para el string de capital.
    - cash_por_moneda: dict {moneda: valor} con TODAS las monedas (GBP y USD).
    - stocks_por_moneda: dict {moneda: valor de mercado de posiciones} (positionValue,
      en la moneda de la posición). Vacío si el reporte Flex no trae positionValue.
    - net_liq_base: NAV total en moneda base (GBP) desde EquitySummaryInBase, o None.
    Con stocks_por_moneda + net_liq_base se arma el capital total estilo Paper."""
    root = ET.fromstring(xml_text)

    posiciones = {}
    stocks_por_moneda = {}

    # OpenPosition: una fila por posición abierta.
    # Descartar SOLO si es explicitamente NO-STK: algunos Flex query (p.ej. el de
    # Paper) no incluyen el campo assetCategory en Open Positions -> viene None y
    # hay que aceptarlas igual (antes se filtraban todas y salian 0 posiciones).
    for node in root.iter('OpenPosition'):
        ac = node.get('assetCategory')
        if ac is not None and ac != 'STK':
            continue
        symbol = node.get('symbol', '').strip()
        qty_str = node.get('position', '0')
        # IBKR puede omitir el .L en tickers londinenses; lo agregamos por símbolo conocido
        if symbol in UK_SUFFIXES:
            symbol = f"{symbol}.L"

        try:
            qty = int(float(qty_str))
            if qty > 0:
                posiciones[symbol] = qty
            elif qty < 0:
                POSICIONES_CORTAS[symbol] = qty
        except (ValueError, TypeError):
            print(f"  [WARN] cantidad inválida para {symbol}: {qty_str}")

        # Valor de mercado de la posición (en la moneda de la posición)
        pv = node.get('positionValue')
        cur_pos = node.get('currency', '')
        if pv and cur_pos:
            try:
                stocks_por_moneda[cur_pos] = round(
                    stocks_por_moneda.get(cur_pos, 0.0) + float(pv), 2)
            except (ValueError, TypeError):
                pass

    # Cash: buscar en CashReportCurrency (el nodo más detallado). Recolectar TODAS
    # las monedas relevantes (GBP y USD) y elegir una principal (GBP preferido).
    cash = None
    currency = None
    cash_por_moneda = {}
    for node in root.iter('CashReportCurrency'):
        cur = node.get('currency') or node.get('currencyPrimary', '')
        ending = node.get('endingCash') or node.get('endCash') or node.get('cashBalance')
        if ending and cur in ('GBP', 'USD'):
            try:
                val = round(float(ending), 2)
            except (ValueError, TypeError):
                continue
            cash_por_moneda[cur] = val
            if cash is None or cur == 'GBP':
                cash, currency = val, cur

    # Fallback: CashReport
    if not cash_por_moneda:
        for node in root.iter('CashReport'):
            cur = node.get('currency', '')
            ending = node.get('endingCash') or node.get('cashBalance')
            if ending and cur in ('GBP', 'USD'):
                try:
                    val = round(float(ending), 2)
                except (ValueError, TypeError):
                    continue
                cash_por_moneda[cur] = val
                if cash is None or cur == 'GBP':
                    cash, currency = val, cur

    # NAV total en moneda base (GBP). Puede haber una fila por fecha; tomar la más
    # reciente por reportDate. Da el total ya convertido a base por IBKR (FX).
    net_liq_base = None
    _mejor_fecha = ''
    for node in root.iter('EquitySummaryByReportDateInBase'):
        total = node.get('total')
        if not total:
            continue
        fecha_rep = node.get('reportDate', '')
        if fecha_rep >= _mejor_fecha:
            try:
                net_liq_base = round(float(total), 2)
                _mejor_fecha = fecha_rep
            except (ValueError, TypeError):
                pass

    return posiciones, cash, currency, cash_por_moneda, stocks_por_moneda, net_liq_base


def parsear_trades(xml_text):
    """Extrae operaciones ejecutadas del XML Flex (sección Trades > Execution)."""
    root = ET.fromstring(xml_text)
    operaciones = []
    ops_procesadas = set()   # exec_ids finales ya emitidos
    bases_vistas = set()     # exec_ids sinteticos vistos (para detectar colisiones)
    ids_reales = set()        # ibExecID/tradeID ya procesados (mismo fill re-listado)

    # El XML Flex devuelve dateTime en Eastern Time (EDT/EST).
    # sync_ibkr_automatico.py usa la hora de TWS que viene en UTC.
    # Convertimos a UTC para que los exec_ids sean idénticos y no se dupliquen.
    et_zone  = ZoneInfo('America/New_York')
    utc_zone = ZoneInfo('UTC')

    for node in root.iter('Trade'):
        if node.get('assetCategory', '') != 'STK':
            continue
        if node.get('levelOfDetail', '') != 'EXECUTION':
            continue

        symbol = node.get('symbol', '').strip()
        if symbol in UK_SUFFIXES:
            symbol = f"{symbol}.L"

        # Fecha/hora: dateTime viene como "20260630;134554" en Eastern Time
        dt_raw = node.get('dateTime', '') or node.get('tradeDate', '')
        dt_str = dt_raw.replace(';', '').replace(' ', '').replace('-', '').replace(':', '')
        try:
            if len(dt_str) >= 14:
                exec_time_et = datetime.strptime(dt_str[:14], '%Y%m%d%H%M%S')
            else:
                exec_time_et = datetime.strptime(dt_str[:8], '%Y%m%d')
            # Convertir Eastern → UTC para exec_id (igual que TWS API en sync_ibkr_automatico)
            exec_time_utc = exec_time_et.replace(tzinfo=et_zone).astimezone(utc_zone).replace(tzinfo=None)
        except (ValueError, TypeError):
            exec_time_et = datetime.now()
            exec_time_utc = exec_time_et

        # Dirección
        buy_sell = node.get('buySell', '').upper()
        if buy_sell in ('BUY', 'B'):
            side, tipo = 'BOT', 'compra'
        elif buy_sell in ('SELL', 'S'):
            side, tipo = 'SLD', 'venta'
        else:
            continue

        try:
            abs_qty = abs(int(float(node.get('quantity', '0'))))
        except (ValueError, TypeError):
            continue
        if abs_qty == 0:
            continue

        # ID real de ejecucion de IBKR (unico por fill). IBKR parte una orden en
        # varios fills que pueden caer en el MISMO segundo con la MISMA cantidad;
        # el exec_id sintetico solo (simbolo+hora+lado+cant) los colapsaba y perdia
        # fills (bug: dos compras TSLA @ 341 el 2026-07-23 -> quedaba una sola).
        real_id = (node.get('ibExecID') or node.get('tradeID') or '').strip()
        if real_id and real_id in ids_reales:
            continue  # ese fill ya se proceso (mismo ID real de IBKR, re-listado)

        # exec_id: usar símbolo sin .L (igual que sync_ibkr_automatico) y tiempo UTC
        symbol_id = symbol.removesuffix('.L')
        base_id = f"{symbol_id}_{exec_time_utc.strftime('%Y%m%d%H%M%S')}_{side}_{abs_qty}"
        # Sintetico para el primer fill (retrocompatible con lo historico); si
        # colisiona con otro fill del mismo segundo/cantidad, desambiguar con el ID real.
        exec_id = f"{base_id}#{real_id}" if (base_id in bases_vistas and real_id) else base_id
        if exec_id in ops_procesadas:
            continue
        ops_procesadas.add(exec_id)
        bases_vistas.add(base_id)
        if real_id:
            ids_reales.add(real_id)

        try:
            precio = round(float(node.get('tradePrice', '0')), 2)
        except (ValueError, TypeError):
            precio = 0.0
        try:
            comision = round(abs(float(node.get('ibCommission', '0'))), 2)
        except (ValueError, TypeError):
            comision = 0.0

        operaciones.append({
            'fecha':         exec_time_et.strftime('%Y-%m-%d'),
            'ticker_symbol': symbol,
            'tipo':          tipo,
            'precio':        precio,
            'cantidad':      abs_qty,
            'plataforma':    'IBKR-UK',
            'modo':          MODO,
            'fuente':        'sync_flex',
            'hora':          exec_time_et.strftime('%H:%M:%S'),
            'comision':      comision,
            'exec_id':       exec_id,
            # ID real de ejecucion de IBKR (unico por fill, independiente de la
            # zona horaria usada para construir exec_id). Se persiste para que un
            # re-sync bajo otro esquema de hora NO vuelva a duplicar el fill
            # (bug AVGO/PLTR jun-jul 2026: exec_id en Eastern vs UTC no coincidia).
            'ib_exec_id':    real_id or None,
        })

    return operaciones


def calcular_neto_real(historial):
    """Neto de acciones por ticker para IBKR-UK en el MODO activo (Real/Paper),
    calculado desde el historial de operaciones (compras - ventas)."""
    neto = {}
    for op in historial.get('operaciones', []):
        if op.get('plataforma') != 'IBKR-UK':
            continue
        if str(op.get('modo', MODO)).lower() != MODO.lower():
            continue
        tk = op.get('ticker_symbol') or op.get('symbol')
        if not tk:
            continue
        cant = op.get('cantidad', 0) or 0
        tipo = str(op.get('tipo', '')).lower()
        if tipo == 'compra':
            neto[tk] = neto.get(tk, 0) + cant
        elif tipo == 'venta':
            neto[tk] = neto.get(tk, 0) - cant
    return {k: v for k, v in neto.items() if v != 0}


def validar_discrepancias(posiciones_ibkr, historial):
    """Compara la cantidad reportada por IBKR (OpenPosition) contra el neto del
    historial de operaciones para IBKR-UK Real. Si NO coinciden, deja una alerta
    visible: mensaje en consola + archivo data/alertas_discrepancias.json (que la
    GUI y el diálogo del sync pueden mostrar).

    Devuelve la lista de discrepancias (vacía si todo cuadra)."""
    try:
        posiciones_ibkr = {**(posiciones_ibkr or {}), **POSICIONES_CORTAS}
        neto_hist = calcular_neto_real(historial)

        discrepancias = []
        for ticker in sorted(set(posiciones_ibkr) | set(neto_hist)):
            cant_ibkr = int(posiciones_ibkr.get(ticker, 0) or 0)
            cant_hist = int(neto_hist.get(ticker, 0) or 0)
            # Un corto se alerta SIEMPRE, aunque el historial coincida
            if cant_ibkr < 0 or cant_ibkr != cant_hist:
                diff = cant_ibkr - cant_hist
                if cant_ibkr < 0:
                    detalle = (f"POSICIÓN CORTA en IBKR: se vendió sin tener acciones; "
                               f"comprar {-cant_ibkr} para cerrar")
                elif cant_hist < 0:
                    detalle = "historial negativo: posible venta sin acciones"
                elif diff > 0:
                    detalle = f"faltan {diff} compra(s) en historial"
                else:
                    detalle = f"sobran {-diff} en historial"
                discrepancias.append({
                    'ticker':    ticker,
                    'ibkr':      cant_ibkr,
                    'historial': cant_hist,
                    'diff':      diff,
                    'detalle':   detalle,
                })

        # Persistir estado (siempre, para que la GUI pueda limpiar alertas viejas)
        fecha = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M NY')
        alerta = {
            'fecha':            fecha,
            'plataforma':       'IBKR-UK',
            'modo':             MODO,
            'hay_discrepancias': bool(discrepancias),
            'discrepancias':    discrepancias,
        }
        try:
            ALERTAS_FILE.write_text(json.dumps(alerta, indent=2, ensure_ascii=False),
                                    encoding='utf-8')
        except OSError as e:
            print(f"  [WARN] No se pudo escribir {ALERTAS_FILE}: {e}")

        if discrepancias:
            print()
            print("!" * 60)
            print(f"  [ALERTA] DISCREPANCIA IBKR vs HISTORIAL - IBKR-UK {MODO}")
            print("!" * 60)
            for d in discrepancias:
                print(f"  {d['ticker']}: IBKR={d['ibkr']}, Historial={d['historial']} "
                      f"({d['detalle']})")
            print("!" * 60)
            if any(d['ibkr'] < 0 for d in discrepancias):
                print("  Hay POSICIONES CORTAS: cerrarlas en TWS (NO editar el historial).")
            else:
                print("  Revisar Historial de Operaciones y corregir antes de operar.")
            print()
        else:
            print(f"  [OK] Cantidades IBKR y historial coinciden (IBKR-UK {MODO}).")

        return discrepancias
    except Exception as e:
        print(f"  [WARN] Error validando discrepancias: {e}")
        return []


def construir_capital_str(cash, currency, cash_por_moneda, stocks_por_moneda, net_liq_base):
    """Arma el string de capital estilo Paper:
       "£{NAV} = {acciones por moneda} + {cash por moneda}".
    Prioridad:
      1) Si hay NAV base (EquitySummaryInBase): total + desglose nativo (igual que Paper).
      2) Si hay desglose pero no NAV: muestra los componentes sin total combinado
         (no se puede sumar entre monedas sin FX).
      3) Fallback: "GBP {cash}" (comportamiento anterior)."""
    simbolos = {'USD': '$', 'GBP': '£', 'EUR': '€', 'JPY': '¥', 'CHF': 'Fr'}
    componentes = []
    for cur, val in (stocks_por_moneda or {}).items():
        if abs(val) > 0.01:
            componentes.append(f"{simbolos.get(cur, cur + ' ')}{val:,.2f}")
    for cur, val in (cash_por_moneda or {}).items():
        if abs(val) > 0.01:
            componentes.append(f"{simbolos.get(cur, cur + ' ')}{val:,.2f}")

    base_sym = simbolos.get('GBP', '£')
    if net_liq_base is not None and componentes:
        return f"{base_sym}{net_liq_base:,.2f} = {' + '.join(componentes)}"
    if net_liq_base is not None:
        return f"{base_sym}{net_liq_base:,.2f}"
    # Hay valor de acciones pero no NAV base: mostrar componentes (sin total combinado,
    # no se puede sumar entre monedas sin FX). Si solo hay cash, usar el simple GBP.
    if stocks_por_moneda:
        return " + ".join(componentes)
    return f"{currency or 'GBP'} {cash:.2f}" if cash is not None else "desconocido"


def filtrar_operaciones_nuevas(ops_existentes, operaciones, tol_seg=300):
    """Deduplica las operaciones entrantes contra las ya existentes. Devuelve
    (nuevas, omitidas_por_firma), con TRES niveles de deteccion:
      1) exec_id sintetico (retrocompatible con lo historico).
      2) ib_exec_id: ID real de IBKR, independiente de la zona horaria.
      3) FIRMA de fill (ticker, tipo, cantidad, precio, dia) + tolerancia de tiempo:
         caza el caso en que el MISMO fill lo capturan DOS fuentes (Flex vs TWS API)
         con exec_id/hora distintos y solo una trae ib_exec_id -> los checks 1 y 2 no
         lo ven (bug MSFT 09-08 y duplicados 31-ago). Es count-aware (cada op existente
         absorbe como maximo un entrante) y NO colapsa fills multiples legitimos: si
         AMBAS ops traen ib_exec_id y difieren, son fills distintos confirmados.
    """
    exec_ids = {op.get('exec_id') for op in ops_existentes if op.get('exec_id')}
    ib_ids   = {op.get('ib_exec_id') for op in ops_existentes if op.get('ib_exec_id')}

    def _firma(op):
        # IMPRESCINDIBLE incluir plataforma+modo: GOOGL (y otros) se opera en Paper
        # Y en Real; sin esto, una compra de Real se deduplicaba por error contra la
        # misma compra de Paper (mismo ticker/cantidad/precio/dia) y se perdia.
        return (op.get('plataforma'), str(op.get('modo', '')).lower(),
                op.get('ticker_symbol'), op.get('tipo'), op.get('cantidad'),
                round(float(op.get('precio') or 0), 4), str(op.get('fecha', ''))[:10])

    def _segundos(op):
        # Preferir el timestamp del exec_id (HHMMSS en UTC, CONSISTENTE entre fuentes).
        # El campo 'hora' difiere por zona horaria (sync_flex en ET vs sync_ibkr en UTC),
        # lo que hacia fallar el match de duplicados cross-source (bug META/MSFT: el
        # mismo fill quedaba a ~4h de diferencia en 'hora' pero a segundos en exec_id).
        ex = str(op.get('exec_id') or '')
        for parte in ex.split('_'):
            p = parte.split('#')[0]
            if len(p) == 14 and p.isdigit():
                return int(p[8:10]) * 3600 + int(p[10:12]) * 60 + int(p[12:14])
        h = op.get('hora')
        if not h:
            return None
        try:
            p = str(h).split(':')
            return int(p[0]) * 3600 + int(p[1]) * 60 + (int(p[2]) if len(p) > 2 else 0)
        except Exception:
            return None

    por_firma = {}
    for op in ops_existentes:
        por_firma.setdefault(_firma(op), []).append(op)
    consumidos = set()  # id() de existentes ya emparejadas (count-aware)

    def _mismo_fill(op):
        for ex in por_firma.get(_firma(op), []):
            if id(ex) in consumidos:
                continue
            # Dos fills distintos confirmados por ib_exec_id -> NO son duplicado.
            if op.get('ib_exec_id') and ex.get('ib_exec_id') and \
               op.get('ib_exec_id') != ex.get('ib_exec_id'):
                continue
            # Si ambas tienen hora y estan muy separadas, tratarlas como distintas.
            t1, t2 = _segundos(op), _segundos(ex)
            if t1 is not None and t2 is not None and abs(t1 - t2) > tol_seg:
                continue
            consumidos.add(id(ex))
            return True
        return False

    nuevas, omitidas = [], 0
    for op in operaciones:
        if op.get('exec_id') in exec_ids:
            continue
        if op.get('ib_exec_id') and op.get('ib_exec_id') in ib_ids:
            continue
        if _mismo_fill(op):
            omitidas += 1
            continue
        nuevas.append(op)
    return nuevas, omitidas


def guardar_estado(posiciones, cash, currency, operaciones=None, dry_run=False,
                   cash_por_moneda=None, stocks_por_moneda=None, net_liq_base=None):
    now_ny = datetime.now(ZoneInfo('America/New_York'))
    fecha_sync = now_ny.strftime('%Y-%m-%d %H:%M')

    cash_por_moneda = cash_por_moneda or {}
    stocks_por_moneda = stocks_por_moneda or {}
    capital_str = construir_capital_str(cash, currency, cash_por_moneda,
                                        stocks_por_moneda, net_liq_base)

    print(f"\n  Fecha sync : {fecha_sync}")
    print(f"  Capital    : {capital_str}")
    if cash_por_moneda:
        print(f"  Cash       : {' / '.join(f'{m}: {v:,.2f}' for m, v in cash_por_moneda.items())}")
    if not stocks_por_moneda:
        print("  [INFO] El reporte Flex no trae valor de posiciones (positionValue). "
              "El capital muestra solo el cash. Revisar campos del Flex query.")
    if net_liq_base is None and stocks_por_moneda:
        print("  [INFO] El reporte Flex no trae NAV base (EquitySummaryInBase); "
              "se muestran los componentes sin total combinado.")
    print(f"  Posiciones : {posiciones}")

    if dry_run:
        print("\n[DRY RUN] No se guardó nada.")
        return

    # Escribir en historial_operaciones.json (fuente única que lee Trading_Claude.py)
    if not HISTORIAL_FILE.exists():
        raise FileNotFoundError(f"No se encontró {HISTORIAL_FILE}")

    with open(HISTORIAL_FILE, encoding='utf-8') as f:
        historial = json.load(f)

    # Actualizar solo el bloque del MODO activo (ultimo_sync_real/paper), sin tocar el otro
    if 'config_plataformas' not in historial:
        historial['config_plataformas'] = {}
    if 'IBKR-UK' not in historial['config_plataformas']:
        historial['config_plataformas']['IBKR-UK'] = {}

    sync_bloque = {
        'fecha': fecha_sync,
        'capital': capital_str,
        'posiciones': posiciones,
        'notas': 'Sincronizado via Flex Web Service (automatico)'
    }
    # Cash por moneda (GBP + USD) para el desglose en la GUI.
    # La GUI lo lee de balances_por_moneda y muestra la linea "Cash: GBP.. / USD..".
    if cash_por_moneda:
        sync_bloque['balances_por_moneda'] = cash_por_moneda
    # Valor de posiciones por moneda (para el capital total estilo Paper).
    if stocks_por_moneda:
        sync_bloque['stocks_por_moneda'] = stocks_por_moneda
    historial['config_plataformas']['IBKR-UK'][SYNC_CLAVE] = sync_bloque

    # Agregar operaciones nuevas deduplicando por TRES niveles (ver
    # filtrar_operaciones_nuevas): exec_id, ib_exec_id y firma de fill
    # (caza el mismo fill capturado por dos fuentes con IDs/hora distintos).
    if operaciones:
        ops_existentes = historial.get('operaciones', [])
        nuevas, omitidas_firma = filtrar_operaciones_nuevas(ops_existentes, operaciones)
        if nuevas:
            historial.setdefault('operaciones', []).extend(nuevas)
            print(f"  {len(nuevas)} operaciones nuevas agregadas al historial")
        else:
            print("  Sin operaciones nuevas (ya estaban en historial)")
        if omitidas_firma:
            print(f"  {omitidas_firma} omitida(s): mismo fill ya registrado por otra fuente")

    escribir_json_atomico(HISTORIAL_FILE, historial)
    print(f"\n  Guardado en {HISTORIAL_FILE}")

    # Control: la cantidad de IBKR (OpenPosition) debe coincidir con el neto del
    # historial. Si no coincide, deja una alerta visible (consola + archivo + dialogo).
    return validar_discrepancias(posiciones, historial)


def git_commit_push():
    """Commit y push de historial_operaciones.json via git_utils (lock compartido +
    pull --rebase --autostash + REINTENTO de push). NO reporta OK si el push no entro."""
    try:
        from git_utils import commit_pull_push
    except Exception as e:
        print(f"  [WARN] No se pudo importar git_utils: {e}")
        return
    msg = f"Sync IBKR Flex {MODO} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ok, det = commit_pull_push(str(HISTORIAL_FILE), msg)
    if ok:
        marca(f"  Git: {det}")
    else:
        marca(f"  [WARN] Git NO completo el push (queda local): {det}")


def mostrar_dialogo(posiciones, cash, currency, fecha_sync, dry_run=False, discrepancias=None):
    """Muestra un cuadro de diálogo con las posiciones descargadas."""
    try:
        import tkinter as tk
        from tkinter import ttk

        discrepancias = discrepancias or []

        root = tk.Tk()
        root.title("IBKR Sync - Resultado")
        root.resizable(False, False)
        root.lift()
        root.attributes('-topmost', True)

        # Centrar en pantalla (más alto si hay que mostrar alerta de discrepancias)
        root.update_idletasks()
        w, h = 420, (360 + 30 * (len(discrepancias) + 2) if discrepancias else 360)
        x = (root.winfo_screenwidth() - w) // 2
        y = (root.winfo_screenheight() - h) // 2
        root.geometry(f"{w}x{h}+{x}+{y}")

        # Header
        modo_txt = " [DRY RUN - no guardado]" if dry_run else ""
        tk.Label(root, text=f"IBKR-UK {MODO} Sync{modo_txt}",
                 font=("Arial", 13, "bold"), fg="#1a6e1a").pack(pady=(14, 2))
        tk.Label(root, text=f"Fecha sync: {fecha_sync}",
                 font=("Arial", 10), fg="#555").pack()

        # Cash
        cash_txt = f"{currency} {cash:,.2f}" if cash is not None else "No disponible"
        tk.Label(root, text=f"Cash disponible: {cash_txt}",
                 font=("Arial", 11, "bold")).pack(pady=(10, 4))

        # Tabla de posiciones
        frame = tk.Frame(root, bd=1, relief="solid")
        frame.pack(padx=20, pady=4, fill="both", expand=True)

        cols = ("Ticker", "Acciones")
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=min(len(posiciones), 8))
        tree.heading("Ticker",   text="Ticker")
        tree.heading("Acciones", text="Acciones")
        tree.column("Ticker",   width=200, anchor="w")
        tree.column("Acciones", width=120, anchor="center")

        for ticker, qty in sorted(posiciones.items()):
            tree.insert("", "end", values=(ticker, qty))

        if not posiciones:
            tree.insert("", "end", values=("(sin posiciones)", ""))

        tree.pack(fill="both", expand=True)

        # Alerta de discrepancias IBKR vs historial (si las hay)
        if discrepancias:
            alerta_frame = tk.Frame(root, bg="#ffe6e6", bd=1, relief="solid")
            alerta_frame.pack(padx=20, pady=(8, 0), fill="x")
            tk.Label(alerta_frame, text="⚠ DISCREPANCIA IBKR vs Historial",
                     font=("Arial", 10, "bold"), fg="#b00000", bg="#ffe6e6").pack(pady=(6, 2))
            for d in discrepancias:
                tk.Label(alerta_frame,
                         text=f"{d['ticker']}: IBKR={d['ibkr']}  Historial={d['historial']}  ({d['detalle']})",
                         font=("Arial", 9), fg="#b00000", bg="#ffe6e6").pack()
            hay_corto = any(d.get('ibkr', 0) < 0 for d in discrepancias)
            tk.Label(alerta_frame,
                     text=("Cerrar el corto en TWS (NO editar el historial)." if hay_corto
                           else "Corregir en Historial de Operaciones antes de operar."),
                     font=("Arial", 8, "italic"), fg="#803030", bg="#ffe6e6").pack(pady=(2, 6))

        # Botón OK
        tk.Button(root, text="OK  (continúa el análisis Slot 6)",
                  command=root.destroy, font=("Arial", 10),
                  bg="#1a6e1a", fg="white", padx=12, pady=6).pack(pady=12)

        root.mainloop()

    except Exception as e:
        print(f"  [WARN] No se pudo mostrar diálogo: {e}")


def lanzar_dialogo_desacoplado(posiciones, cash, currency, fecha_sync, dry_run=False,
                               discrepancias=None):
    """Lanza el diálogo en un proceso independiente (pythonw) que sobrevive
    aunque se cierre la consola del sync.

    La tarea de arranque ejecuta este script con la salida redirigida a un log,
    por lo que la consola aparece vacía; si el usuario la cierra durante el logon,
    el proceso muere justo al llegar al diálogo (se veía un ^C en el log).
    Desacoplando el diálogo en su propio proceso, la ventana sobrevive al cierre
    de la consola y el sync termina de inmediato sin bloquear."""
    try:
        payload = {
            'posiciones': posiciones,
            'cash': cash,
            'currency': currency,
            'fecha_sync': fecha_sync,
            'dry_run': dry_run,
            'discrepancias': discrepancias or [],
        }
        DIALOGO_PAYLOAD.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')

        # pythonw.exe = intérprete sin consola (junto a python.exe); fallback a python.exe
        exe = Path(sys.executable)
        pyw = exe.with_name('pythonw.exe')
        interp = str(pyw if pyw.exists() else exe)
        script = str(Path(__file__).resolve())

        flags = 0
        if os.name == 'nt':
            DETACHED_PROCESS = 0x00000008
            CREATE_NEW_PROCESS_GROUP = 0x00000200
            flags = DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP

        cmd_dialogo = [interp, script, '--mostrar-dialogo']
        if MODO == 'Paper':
            cmd_dialogo.append('--paper')   # para que el diálogo muestre el modo correcto
        subprocess.Popen(
            cmd_dialogo,
            creationflags=flags,
            close_fds=True,
            cwd=str(Path(__file__).parent),
        )
        print("  Diálogo lanzado en proceso independiente (no bloquea el sync).")
    except Exception as e:
        print(f"  [WARN] No se pudo lanzar el diálogo independiente: {e}")


def minutos_desde_ultimo_sync():
    """Minutos transcurridos desde el ultimo sync exitoso registrado en
    historial_operaciones.json (campo ultimo_sync_real.fecha, en hora NY).
    Devuelve None si no hay registro o no se puede interpretar."""
    if not HISTORIAL_FILE.exists():
        return None
    try:
        with open(HISTORIAL_FILE, encoding='utf-8') as f:
            historial = json.load(f)
        fecha_str = (historial.get('config_plataformas', {})
                              .get('IBKR-UK', {})
                              .get(SYNC_CLAVE, {})
                              .get('fecha'))
        if not fecha_str:
            return None
        ny = ZoneInfo('America/New_York')
        ultimo = datetime.strptime(fecha_str, '%Y-%m-%d %H:%M').replace(tzinfo=ny)
        return (datetime.now(ny) - ultimo).total_seconds() / 60.0
    except (ValueError, OSError, json.JSONDecodeError, KeyError):
        return None


def main():
    parser = argparse.ArgumentParser(description='Sync IBKR (Real/Paper) via Flex Web Service')
    parser.add_argument('--dry-run',  action='store_true', help='Solo muestra, no guarda')
    parser.add_argument('--no-push',  action='store_true', help='Guarda pero no hace git push')
    parser.add_argument('--force',    action='store_true',
                        help=f'Fuerza el sync aunque haya uno de hace <{MINUTOS_MIN_ENTRE_SYNCS} min')
    parser.add_argument('--paper',    action='store_true',
                        help='Sincroniza la cuenta PAPER (usa config_flex_ibkr_paper.json). '
                             'Sin este flag sincroniza REAL.')
    parser.add_argument('--sin-dialogo', action='store_true',
                        help='No abre ventanas (lo usa el Slot 6 al reintentar el sync)')
    parser.add_argument('--mostrar-dialogo', action='store_true',
                        help='(interno) Muestra el diálogo desde el payload temporal y sale')
    args = parser.parse_args()

    # Fijar el MODO activo y sus rutas/destinos (Real por defecto; --paper = Paper).
    global MODO, CONFIG_FILE, SYNC_CLAVE, ALERTAS_FILE
    if args.paper:
        MODO, CONFIG_FILE = "Paper", CONFIG_FILE_PAPER
        SYNC_CLAVE, ALERTAS_FILE = "ultimo_sync_paper", ALERTAS_FILE_PAPER

    # Modo diálogo desacoplado: solo muestra la ventana (proceso independiente) y sale
    if args.mostrar_dialogo:
        try:
            data = json.loads(DIALOGO_PAYLOAD.read_text(encoding='utf-8'))
            mostrar_dialogo(
                data.get('posiciones', {}),
                data.get('cash'),
                data.get('currency'),
                data.get('fecha_sync', ''),
                dry_run=data.get('dry_run', False),
                discrepancias=data.get('discrepancias', []),
            )
        except Exception:
            pass
        finally:
            try:
                DIALOGO_PAYLOAD.unlink()
            except OSError:
                pass
        return

    # Guard anti-choque: si ya hubo un sync exitoso hace poco, no volver a pedir
    # el reporte (IBKR lo rechaza y los fallos repetidos pueden bloquear la query).
    if not args.force:
        mins = minutos_desde_ultimo_sync()
        if mins is not None and 0 <= mins < MINUTOS_MIN_ENTRE_SYNCS:
            print("=" * 55)
            print(f"  SYNC IBKR {MODO.upper()} - OMITIDO")
            print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("=" * 55)
            print(f"  Ya hubo un sync exitoso hace {mins:.0f} min "
                  f"(minimo {MINUTOS_MIN_ENTRE_SYNCS} min).")
            print("  Se omite para no chocar con IBKR. Use --force para forzarlo.")
            return

    print("=" * 55)
    print(f"  SYNC IBKR {MODO.upper()} via Flex Web Service")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 55)

    if not args.dry_run:
        registrar_intento(MODO, 'en_curso')   # si el proceso muere, queda constancia

    try:
        token, query_id = cargar_config()
        print(f"  Query ID: {query_id}\n")

        marca("[1/3] Solicitando reporte...")
        ref_code = solicitar_reporte(token, query_id)
        time.sleep(5)

        marca("[2/3] Descargando reporte...")
        xml_text = descargar_reporte(token, ref_code)

        marca("[3/3] Procesando datos...")
        (posiciones, cash, currency, cash_por_moneda,
         stocks_por_moneda, net_liq_base) = parsear_xml(xml_text)
        operaciones = parsear_trades(xml_text)
        marca(f"  Operaciones en XML: {len(operaciones)}")

        # Leer/escribir/commitear el historial bajo historial_lock: si el sync del
        # otro modo (Real/Paper) corre a la vez, espera en vez de pisar el archivo.
        with historial_lock():
            marca("  Lock del historial tomado")
            discrepancias = guardar_estado(posiciones, cash, currency,
                                           operaciones=operaciones, dry_run=args.dry_run,
                                           cash_por_moneda=cash_por_moneda,
                                           stocks_por_moneda=stocks_por_moneda,
                                           net_liq_base=net_liq_base) or []
            if not args.dry_run:
                registrar_intento(MODO, 'ok')

            if not args.dry_run and not args.no_push:
                marca("\n[4/4] Commiteando a GitHub...")
                git_commit_push()

        marca(f"\n[OK] Sync completado exitosamente (total {time.time() - _T0:.1f}s)")

        fecha_sync = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d %H:%M NY')
        if not args.sin_dialogo:
            marca("  Lanzando diálogo en proceso independiente...")
            lanzar_dialogo_desacoplado(posiciones, cash, currency, fecha_sync,
                                       dry_run=args.dry_run, discrepancias=discrepancias)

    except Exception as e:
        # Registrar ANTES del diálogo: es modal y, si nadie lo cierra, Windows mata la
        # tarea a los 10 min y la causa se perdía (18/12/2026).
        error = ocultar_token(f"{type(e).__name__}: {e}")
        print(f"\n[ERROR] {error}", flush=True)
        if not args.dry_run:
            registrar_intento(MODO, 'error', error)
        if args.sin_dialogo:
            sys.exit(1)
        # Mostrar error también en diálogo
        try:
            import tkinter.messagebox as mb
            import tkinter as tk
            root = tk.Tk(); root.withdraw()
            mb.showerror("IBKR Sync - Error", f"El sync {MODO} falló:\n\n{error}")
            root.destroy()
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
