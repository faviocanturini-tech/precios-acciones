#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
comparar_slots_rentabilidad.py - Compara rentabilidad de Slot 1 vs Slot 2

Simula operaciones de los últimos N meses para cada ticker usando los
parámetros de Slot 1 y Slot 2, y determina cuál genera mayor rentabilidad.

Uso:
    python comparar_slots_rentabilidad.py              # Últimos 2 meses (default)
    python comparar_slots_rentabilidad.py --meses 3    # Últimos 3 meses

Versión: 2.0.0
Fecha: 21/12/2026 (simula con el cierre real anterior)
"""

import argparse
import json
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path

# Simulación única de los Slots 3, 4 y 5: órdenes sobre el cierre real anterior
from calcular_slot_5 import simular_operaciones

# Rutas
PARAMETROS_JSON = Path("data/parametros_activos.json")
PRECIOS_CSV = Path("data/auto_update_log.csv")


def cargar_parametros():
    """Carga parámetros de Slot 1 y Slot 2"""
    with open(PARAMETROS_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)

    slots = {}
    for slot_num in ['1', '2']:
        slots[slot_num] = {}
        params_list = data['slots'].get(slot_num, {}).get('parametros_activos', [])
        for p in params_list:
            ticker = p.get('ticker_symbol')
            if ticker:
                slots[slot_num][ticker] = p

    return slots


def cargar_precios(meses=2):
    """Carga precios de los últimos N meses"""
    df = pd.read_csv(PRECIOS_CSV)
    df['Date'] = pd.to_datetime(df['Date'])

    # Filtrar últimos N meses
    fecha_fin = df['Date'].max()
    fecha_inicio = fecha_fin - timedelta(days=meses * 30)

    df = df[df['Date'] >= fecha_inicio].copy()
    df = df.dropna(subset=['Close'])
    df = df.sort_values(['Ticker', 'Date'])

    return df, fecha_inicio, fecha_fin


def comparar_slots(meses=2):
    """Compara rentabilidad de Slot 1 vs Slot 2 para todos los tickers"""

    print(f"\n{'='*70}")
    print(f"COMPARACIÓN DE RENTABILIDAD SLOT 1 vs SLOT 2")
    print(f"Período: Últimos {meses} meses")
    print(f"{'='*70}\n")

    # Cargar datos
    slots = cargar_parametros()
    df_precios, fecha_inicio, fecha_fin = cargar_precios(meses)

    print(f"Período analizado: {fecha_inicio.strftime('%d/%m/%Y')} - {fecha_fin.strftime('%d/%m/%Y')}")
    print()

    # Obtener todos los tickers de ambos slots
    tickers_slot1 = set(slots['1'].keys())
    tickers_slot2 = set(slots['2'].keys())
    tickers = sorted(tickers_slot1 | tickers_slot2)

    resultados = []

    for ticker in tickers:
        df_ticker = df_precios[df_precios['Ticker'] == ticker].copy()

        if df_ticker.empty:
            resultados.append({
                'Ticker': ticker,
                'Rent_S1': '-',
                'Rent_S2': '-',
                'Mejor': '-',
                'Diferencia': '-'
            })
            continue

        # Simular con Slot 1
        params_s1 = slots['1'].get(ticker)
        if params_s1:
            sim_s1 = simular_operaciones(df_ticker, params_s1)
            rent_s1 = sim_s1['rentabilidad']
        else:
            rent_s1 = None

        # Simular con Slot 2
        params_s2 = slots['2'].get(ticker)
        if params_s2:
            sim_s2 = simular_operaciones(df_ticker, params_s2)
            rent_s2 = sim_s2['rentabilidad']
        else:
            rent_s2 = None

        # Determinar mejor slot
        if rent_s1 is None and rent_s2 is None:
            mejor = '-'
            diferencia = 0
        elif rent_s1 is None:
            mejor = 'S2'
            diferencia = rent_s2
        elif rent_s2 is None:
            mejor = 'S1'
            diferencia = rent_s1
        elif rent_s1 >= rent_s2:
            mejor = 'S1'
            diferencia = rent_s1 - rent_s2
        else:
            mejor = 'S2'
            diferencia = rent_s2 - rent_s1

        resultados.append({
            'Ticker': ticker,
            'Rent_S1': f"{rent_s1:.2f}%" if rent_s1 is not None else '-',
            'Rent_S2': f"{rent_s2:.2f}%" if rent_s2 is not None else '-',
            'Mejor': mejor,
            'Diferencia': f"+{diferencia:.2f}%" if diferencia else '-'
        })

    # Mostrar tabla
    print(f"{'Ticker':<10} {'Rent S1':<12} {'Rent S2':<12} {'Mejor':<8} {'Diferencia':<12}")
    print("-" * 54)

    for r in resultados:
        print(f"{r['Ticker']:<10} {r['Rent_S1']:<12} {r['Rent_S2']:<12} {r['Mejor']:<8} {r['Diferencia']:<12}")

    # Resumen
    print()
    print("=" * 54)
    mejores_s1 = sum(1 for r in resultados if r['Mejor'] == 'S1')
    mejores_s2 = sum(1 for r in resultados if r['Mejor'] == 'S2')
    print(f"Slot 1 mejor en: {mejores_s1} tickers")
    print(f"Slot 2 mejor en: {mejores_s2} tickers")
    print("=" * 54)

    return resultados


def main():
    parser = argparse.ArgumentParser(description='Compara rentabilidad Slot 1 vs Slot 2')
    parser.add_argument('--meses', type=int, default=2, help='Cantidad de meses a simular (default: 2)')
    args = parser.parse_args()

    resultados = comparar_slots(args.meses)

    # Guardar resultados en JSON
    output = {
        'fecha_analisis': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'meses_analizados': args.meses,
        'resultados': resultados
    }

    with open('data/comparacion_slots.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nResultados guardados en: data/comparacion_slots.json")


if __name__ == "__main__":
    main()
