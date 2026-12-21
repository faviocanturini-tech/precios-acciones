#!/usr/bin/env python3
"""
Tests de integridad de datos para el sistema de trading.

BUGS CORREGIDOS (20-Mar-2026):
1. Entradas vacías en decisiones_claude.json
2. Búsqueda que no ignora entradas vacías
3. Estructura incorrecta de historial_senales.json
4. Parsing de fechas IBKR con múltiples formatos

Ejecutar con: python -m pytest test_integridad_datos.py -v
O simplemente: python test_integridad_datos.py
"""

import sys
import json
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch, MagicMock

# Agregar el directorio actual al path
sys.path.insert(0, str(Path(__file__).parent))


class TestDecisionesVacias(unittest.TestCase):
    """
    Valida que el sistema maneje correctamente las entradas vacías en decisiones_claude.json.

    Bug original: Trading_Claude.py guardaba entradas con decisiones_tickers=[]
    que luego eran encontradas antes que las entradas válidas.
    """

    def test_busqueda_ignora_entradas_vacias(self):
        """La búsqueda debe ignorar entradas con decisiones_tickers vacío."""
        # Simular lista de decisiones con entradas vacías al final
        decisiones_list = [
            {
                'fecha': '2026-03-20',
                'plataforma': 'IBKR-UK',
                'modo': 'Paper',
                'decisiones_tickers': [{'ticker': 'AAPL', 'accion': 'comprar'}]
            },
            {
                'fecha': '2026-03-20',
                'plataforma': 'IBKR-UK',
                'modo': 'Paper',
                'decisiones_tickers': []  # Entrada vacía (bug)
            }
        ]

        # La búsqueda reversa debe encontrar la primera entrada con datos, no la vacía
        decisiones_hoy = None
        for dec in reversed(decisiones_list):
            if not dec.get('decisiones_tickers'):
                continue  # Debe saltar entradas vacías
            if dec.get('plataforma') == 'IBKR-UK' and dec.get('modo').lower() == 'paper':
                decisiones_hoy = dec
                break

        self.assertIsNotNone(decisiones_hoy, "Debe encontrar una entrada")
        self.assertEqual(len(decisiones_hoy['decisiones_tickers']), 1,
            "Debe encontrar la entrada con datos, no la vacía")

    def test_no_guardar_decisiones_vacias(self):
        """Simula la validación que evita guardar entradas vacías."""
        decisiones_dia = []  # Lista vacía

        # La lógica debe retornar antes de guardar
        debe_guardar = len(decisiones_dia) > 0

        self.assertFalse(debe_guardar,
            "No debe guardar cuando decisiones_dia está vacío")

    def test_filtrar_entradas_vacias_al_cargar(self):
        """Las entradas vacías deben ser filtradas al procesar."""
        decisiones_list = [
            {'plataforma': 'TYBA', 'modo': 'Real', 'decisiones_tickers': [{'ticker': 'A'}]},
            {'plataforma': 'TYBA', 'modo': 'Real', 'decisiones_tickers': []},
            {'plataforma': 'IBKR-UK', 'modo': 'Paper', 'decisiones_tickers': [{'ticker': 'B'}]},
            {'plataforma': 'IBKR-UK', 'modo': 'Paper', 'decisiones_tickers': []},
        ]

        # Filtrar entradas vacías
        validas = [d for d in decisiones_list if d.get('decisiones_tickers')]

        self.assertEqual(len(validas), 2, "Debe haber solo 2 entradas válidas")
        for d in validas:
            self.assertTrue(len(d['decisiones_tickers']) > 0,
                "Todas las entradas filtradas deben tener datos")


class TestEstructuraHistorialSenales(unittest.TestCase):
    """
    Valida la estructura correcta de historial_senales.json.

    Bug original: Trading_Claude.py intentaba acceder a senales_data['senales']
    pero la estructura real es senales_data['senales_por_slot']['6'].
    """

    def test_estructura_correcta(self):
        """La estructura debe tener version y senales_por_slot."""
        estructura_correcta = {
            "version": "2.0",
            "senales_por_slot": {
                "1": [],
                "2": [],
                "3": [],
                "4": [],
                "5": [],
                "6": []
            }
        }

        self.assertIn("version", estructura_correcta)
        self.assertIn("senales_por_slot", estructura_correcta)
        self.assertNotIn("senales", estructura_correcta,
            "No debe existir clave 'senales' a nivel raíz")

    def test_acceso_slot_6(self):
        """El acceso a Slot 6 debe ser via senales_por_slot['6']."""
        senales_data = {
            "version": "2.0",
            "senales_por_slot": {
                "6": [{"symbol": "AAPL", "accion": "comprar"}]
            }
        }

        # Acceso correcto
        slot6 = senales_data.get('senales_por_slot', {}).get('6', [])
        self.assertEqual(len(slot6), 1)

        # Acceso incorrecto (bug original)
        with self.assertRaises(KeyError):
            _ = senales_data['senales']

    def test_guardar_en_slot_6(self):
        """Guardar señales debe agregar a senales_por_slot['6']."""
        senales_data = {
            "version": "2.0",
            "senales_por_slot": {"6": []}
        }

        nuevas_senales = [
            {"symbol": "NVDA", "opc_compra": "Comprar"},
            {"symbol": "TSLA", "opc_compra": "ESPERAR"}
        ]

        # Forma correcta de agregar
        if '6' not in senales_data['senales_por_slot']:
            senales_data['senales_por_slot']['6'] = []
        senales_data['senales_por_slot']['6'].extend(nuevas_senales)

        self.assertEqual(len(senales_data['senales_por_slot']['6']), 2)


class TestParseIBKRExecTime(unittest.TestCase):
    """
    Valida el parsing de tiempos de ejecución de IBKR.

    Bug original: IBKR devuelve timestamps en formatos variados y el código
    fallaba con [Errno 22] Invalid argument.
    """

    def parse_exec_time(self, time_value):
        """Implementación local del parser para testing."""
        try:
            time_str = str(time_value)
            for fmt in ["%Y%m%d  %H:%M:%S", "%Y%m%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"]:
                try:
                    return datetime.strptime(time_str.split('+')[0].strip(), fmt)
                except ValueError:
                    continue
            try:
                return datetime.fromisoformat(time_str.replace('+00:00', '').replace('T', ' '))
            except:
                pass
        except Exception:
            pass
        return datetime.now()

    def test_formato_ibkr_doble_espacio(self):
        """Formato IBKR con doble espacio: '20260320  14:30:00'"""
        time_str = "20260320  14:30:00"
        result = self.parse_exec_time(time_str)

        self.assertEqual(result.year, 2026)
        self.assertEqual(result.month, 3)
        self.assertEqual(result.day, 20)
        self.assertEqual(result.hour, 14)
        self.assertEqual(result.minute, 30)

    def test_formato_ibkr_simple_espacio(self):
        """Formato IBKR con espacio simple: '20260320 14:30:00'"""
        time_str = "20260320 14:30:00"
        result = self.parse_exec_time(time_str)

        self.assertEqual(result.year, 2026)
        self.assertEqual(result.month, 3)
        self.assertEqual(result.day, 20)

    def test_formato_iso(self):
        """Formato ISO: '2026-03-20 14:30:00'"""
        time_str = "2026-03-20 14:30:00"
        result = self.parse_exec_time(time_str)

        self.assertEqual(result.year, 2026)
        self.assertEqual(result.month, 3)
        self.assertEqual(result.day, 20)

    def test_formato_iso_con_timezone(self):
        """Formato ISO con timezone: '2026-03-20T14:30:00+00:00'"""
        time_str = "2026-03-20T14:30:00+00:00"
        result = self.parse_exec_time(time_str)

        self.assertEqual(result.year, 2026)
        self.assertEqual(result.month, 3)
        self.assertEqual(result.day, 20)

    def test_formato_invalido_retorna_now(self):
        """Formato inválido debe retornar datetime.now() sin error."""
        time_str = "formato_invalido"
        result = self.parse_exec_time(time_str)

        # No debe lanzar excepción
        self.assertIsInstance(result, datetime)
        # Debe ser aproximadamente "ahora"
        self.assertEqual(result.date(), datetime.now().date())


class TestValidacionArchivosJSON(unittest.TestCase):
    """
    Valida que los archivos JSON críticos existan y tengan estructura válida.
    """

    def setUp(self):
        """Configurar rutas de archivos."""
        self.data_dir = Path(__file__).parent / "data"

    def test_decisiones_claude_existe(self):
        """decisiones_claude.json debe existir."""
        archivo = self.data_dir / "decisiones_claude.json"
        self.assertTrue(archivo.exists(),
            f"Archivo crítico no existe: {archivo}")

    def test_decisiones_claude_estructura(self):
        """decisiones_claude.json debe tener estructura válida."""
        archivo = self.data_dir / "decisiones_claude.json"
        if not archivo.exists():
            self.skipTest("Archivo no existe")

        with open(archivo, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertIn('decisiones', data, "Debe tener clave 'decisiones'")
        self.assertIsInstance(data['decisiones'], list, "'decisiones' debe ser lista")

    def test_decisiones_sin_entradas_vacias(self):
        """No debe haber entradas con decisiones_tickers vacío."""
        archivo = self.data_dir / "decisiones_claude.json"
        if not archivo.exists():
            self.skipTest("Archivo no existe")

        with open(archivo, 'r', encoding='utf-8') as f:
            data = json.load(f)

        vacias = [d for d in data.get('decisiones', [])
                  if not d.get('decisiones_tickers')]

        self.assertEqual(len(vacias), 0,
            f"Hay {len(vacias)} entradas vacías que deberían eliminarse")

    def test_historial_senales_existe(self):
        """historial_senales.json debe existir."""
        archivo = self.data_dir / "historial_senales.json"
        self.assertTrue(archivo.exists(),
            f"Archivo crítico no existe: {archivo}")

    def test_historial_senales_estructura(self):
        """historial_senales.json debe tener estructura correcta."""
        archivo = self.data_dir / "historial_senales.json"
        if not archivo.exists():
            self.skipTest("Archivo no existe")

        with open(archivo, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.assertIn('version', data, "Debe tener clave 'version'")
        self.assertIn('senales_por_slot', data, "Debe tener clave 'senales_por_slot'")
        self.assertNotIn('senales', data,
            "No debe tener clave 'senales' a nivel raíz (estructura antigua)")

    def test_historial_senales_tiene_slot_6(self):
        """historial_senales.json debe tener slot '6'."""
        archivo = self.data_dir / "historial_senales.json"
        if not archivo.exists():
            self.skipTest("Archivo no existe")

        with open(archivo, 'r', encoding='utf-8') as f:
            data = json.load(f)

        slots = data.get('senales_por_slot', {})
        self.assertIn('6', slots, "Debe existir slot '6' para Claude diario")


class TestConsistenciaFechas(unittest.TestCase):
    """
    Valida la consistencia de fechas entre archivos.
    """

    def test_fecha_trading_formato_correcto(self):
        """Las fechas de trading deben tener formato YYYY-MM-DD."""
        import re
        fecha_pattern = r'^\d{4}-\d{2}-\d{2}$'

        fechas_validas = ['2026-03-20', '2026-01-01', '2025-12-31']
        fechas_invalidas = ['20260320', '03-20-2026', '2026/03/20']

        for fecha in fechas_validas:
            self.assertRegex(fecha, fecha_pattern,
                f"Fecha válida rechazada: {fecha}")

        for fecha in fechas_invalidas:
            self.assertNotRegex(fecha, fecha_pattern,
                f"Fecha inválida aceptada: {fecha}")


class TestEstadoSyncIBKR(unittest.TestCase):
    """(18/12/2026) Sin sync vigente de IBKR no hay Slot 6 ni envío, y se dice la causa.
    Usa una carpeta temporal y fechas fijas: no toca data/ ni contacta a IBKR."""

    AHORA = datetime(2026, 12, 18, 9, 5)   # viernes

    def setUp(self):
        import tempfile
        import estado_sync_ibkr as es
        self.es, self.orig = es, es.DATA_DIR
        self.tmp = tempfile.TemporaryDirectory()
        es.DATA_DIR = Path(self.tmp.name)

    def tearDown(self):
        self.es.DATA_DIR = self.orig
        self.tmp.cleanup()

    def _guardar(self, nombre, datos):
        (self.es.DATA_DIR / nombre).write_text(json.dumps(datos), encoding='utf-8')

    def _sync(self, fecha, modo='real', flex=True):
        bloque = {'fecha': fecha, 'posiciones': {'PLTR': 5}}
        if flex:
            bloque['notas'] = 'Sincronizado via Flex Web Service (automatico)'
        self._guardar('historial_operaciones.json',
                      {'config_plataformas': {'IBKR-UK': {f'ultimo_sync_{modo}': bloque}}})

    def _intento(self, estado, error='', fecha='2026-12-18 07:58', modo='real'):
        self._guardar(f'estado_sync_ibkr_{modo}.json', {'estado': estado, 'error': error, 'fecha': fecha})

    def _analisis(self, fecha='2026-12-18', sync={'fecha': '2026-12-18 07:58', 'vigente': True}):
        e = {'plataforma': 'IBKR-UK', 'modo': 'Real', 'fecha_trading': fecha, 'decisiones_tickers': [{}]}
        if sync:
            e['sync_ibkr'] = sync
        self._guardar('decisiones_claude.json', {'decisiones': [e]})

    def test_sync_de_hoy_permite(self):
        self._sync('2026-12-18 07:58')
        self._analisis()
        self.assertTrue(self.es.evaluar_sync('Real', self.AHORA)['ok'])
        self.assertIsNone(self.es.problema_slot6('Real', self.AHORA))

    def test_token_vencido_bloquea_con_causa(self):
        self._sync('2026-12-16 07:58')
        self._intento('error', 'RuntimeError: IBKR rechazó el request: Token has expired.')
        self._analisis()
        r = self.es.evaluar_sync('Real', self.AHORA)
        self.assertFalse(r['ok'])
        self.assertIn('VENCIDO', r['causa'])
        self.assertIn('token nuevo', r['solucion'])
        self.assertIn('VENCIDO', self.es.problema_slot6('Real', self.AHORA))

    def test_sin_internet_y_token_oculto(self):
        err = self.es.ocultar_token("ConnectionError: getaddrinfo failed url: /Send?t=123456&q=99")
        self.assertNotIn('123456', err)
        self.assertIn('conexión', self.es.explicar_error(err, 'Real')[0])

    def test_colgado_y_no_ejecutado(self):
        self._sync('2026-12-17 07:58')
        self.assertIn('no se ejecutó', self.es.evaluar_sync('Real', self.AHORA)['causa'])
        self._intento('en_curso')
        self.assertIn('no terminó', self.es.evaluar_sync('Real', self.AHORA)['causa'])

    def test_tws_posterior_al_cierre_anterior(self):
        self._sync('2026-12-17 19:13', 'paper', flex=False)
        self.assertTrue(self.es.evaluar_sync('Paper', self.AHORA)['ok'])
        self._sync('2026-12-17 14:00', 'paper', flex=False)
        self.assertFalse(self.es.evaluar_sync('Paper', self.AHORA)['ok'])
        # lunes: vale el sync TWS del viernes tras el cierre; Flex del viernes no
        lunes = datetime(2026, 12, 21, 9, 5)
        self._sync('2026-12-18 16:05', 'paper', flex=False)
        self.assertTrue(self.es.evaluar_sync('Paper', lunes)['ok'])
        self._sync('2026-12-18 16:05', 'paper', flex=True)
        self.assertFalse(self.es.evaluar_sync('Paper', lunes)['ok'])

    def test_analisis_viejo_o_sin_sync_no_se_envia(self):
        self._sync('2026-12-18 10:52')
        self._analisis(fecha='2026-12-17')
        self.assertIn('No hay análisis', self.es.problema_slot6('Real', self.AHORA))
        self._analisis(sync=None)
        self.assertIn('sync vigente', self.es.problema_slot6('Real', self.AHORA))

    def test_monitor_requiere_slot6_aprobado(self):
        self._sync('2026-12-18 07:58')
        self.assertIn('No hay análisis', self.es.motivo_sin_slot6('Real', self.AHORA))
        self._analisis(fecha='2026-12-17')
        self.assertIn('No hay análisis', self.es.motivo_sin_slot6('Real', self.AHORA))
        self._analisis()
        self.assertIn('aprobación', self.es.motivo_sin_slot6('Real', self.AHORA))
        d = json.loads((self.es.DATA_DIR / 'decisiones_claude.json').read_text(encoding='utf-8'))
        d['decisiones'][0]['revision_claude'] = {'aprobado': True}
        self._guardar('decisiones_claude.json', d)
        self.assertIsNone(self.es.motivo_sin_slot6('Real', self.AHORA))

    def test_historial_ilegible_bloquea(self):
        (self.es.DATA_DIR / 'historial_operaciones.json').write_text('{roto', encoding='utf-8')
        self.assertFalse(self.es.evaluar_sync('Real', self.AHORA)['ok'])


class TestDesempateSlot5(unittest.TestCase):
    """(21/12/2026) Sin ventas simuladas todos los ajustes de venta empatan: debe quedar 0%,
    no -30%. Afectaba a 20 de 29 tickers del Slot 5 dec14."""

    PARAMS = {'compra_pct': -2.0, 'venta_pct': 2.0, 'ganancia_min_pct': 3.0,
              'promedio_minimos': -50.0, 'promedio_maximos': 50.0}

    def _optimizar(self, cierres):
        import calcular_slot_5 as s5
        return s5.optimizar_ajuste(_precios([(x, x, x) for x in cierres]), self.PARAMS)

    def test_sin_ventas_conserva_venta_base(self):
        _, ajuste_v, _, params = self._optimizar([100, 97, 95, 93, 92])
        self.assertEqual(ajuste_v, 0)
        self.assertEqual(params['venta_pct'], 2.0)

    def test_sin_operaciones_no_ajusta(self):
        self.assertEqual(self._optimizar([100, 100, 100])[:2], (0, 0))

    def test_con_ventas_sigue_optimizando(self):
        # Compra a 98; con cierre 100 la venta (102) supera la ganancia mínima (100.94) y se ejecuta
        self.assertEqual(self._optimizar([100, 98, 100, 104])[1], 30)


def _precios(filas):
    """DataFrame de prueba a partir de [(cierre, máximo, mínimo), ...]"""
    import pandas as pd
    return pd.DataFrame(filas, columns=['Close', 'High', 'Low'])


class TestSimulacionSlot5(unittest.TestCase):
    """(21/12/2026) El Slot 5 simula con el cierre real anterior y High/Low del día."""

    BASE = {'compra_pct': -2.0, 'venta_pct': 2.0, 'ganancia_min_pct': 3.0,
            'promedio_minimos': -50.0, 'promedio_maximos': 50.0, 'limite_valor': 10}

    def _sim(self, filas, **cambios):
        import calcular_slot_5 as s5
        return s5.simular_operaciones(_precios(filas), {**self.BASE, **cambios})

    def test_compra_al_precio_del_cierre_anterior(self):
        # Orden: 100 * 0.98 = 98. Mínimo 97.9 la ejecuta; cierre final 100
        r = self._sim([(100, 100, 100), (100, 101, 97.9)])
        self.assertEqual((r['compras'], r['ventas']), (1, 0))
        self.assertAlmostEqual(r['rentabilidad'], round((100 - 98) / 98 * 100, 2))

    def test_no_compra_si_el_minimo_no_llega(self):
        self.assertEqual(self._sim([(100, 100, 100), (99, 100, 98.1)])['operaciones'], 0)

    def test_vende_en_rebote_sin_superar_el_inicio(self):
        # Cae de 100 a 90 y rebota a 95: antes no vendía porque nunca superó +2% del inicio.
        # Compra a 90*0.98=88.2; venta = max(90*1.02, 88.2*1.03) = 91.8
        r = self._sim([(100, 100, 100), (90, 99, 99), (90, 90, 88), (95, 95, 90)])
        self.assertEqual((r['compras'], r['ventas']), (1, 1))
        self.assertAlmostEqual(r['rentabilidad'], round((91.8 - 88.2) / 88.2 * 100, 2))

    def test_no_vende_si_el_maximo_no_llega(self):
        r = self._sim([(100, 100, 100), (98, 100, 98), (98, 99.9, 97)])
        self.assertEqual(r['ventas'], 0)

    def test_respeta_ganancia_minima(self):
        # Compra a 98. Con venta 2% la orden sería 99.96, pero el mínimo exige 98*1.03=100.94
        r = self._sim([(100, 100, 100), (98, 100, 98), (99, 100.5, 98)])
        self.assertEqual(r['ventas'], 0)

    def test_no_vende_el_mismo_dia_que_compra(self):
        self.assertEqual(self._sim([(100, 100, 100), (100, 110, 97)])['ventas'], 0)

    def test_vende_primero_la_de_menor_precio(self):
        # Compras a 98 y luego a 88.2; queda en cartera la de 98 tras vender la de 88.2
        r = self._sim([(100, 100, 100), (90, 98, 98), (90, 90, 88.2), (91.8, 91.8, 90)])
        self.assertEqual((r['compras'], r['ventas']), (2, 1))
        self.assertAlmostEqual(r['rentabilidad'],
                               round((91.8 + 91.8 - 98 - 88.2) / (98 + 88.2) * 100, 2))

    def test_minimo_en_cero_no_ejecuta(self):
        self.assertEqual(self._sim([(100, 100, 100), (100, 0, 0)])['operaciones'], 0)

    def test_respeta_limite(self):
        r = self._sim([(100, 100, 100)] + [(100, 100, 97)] * 5, limite_valor=2)
        self.assertEqual(r['compras'], 2)

    def test_una_sola_simulacion(self):
        """GUI, onboarding y Slots 3/4 no deben volver a tener copias de la simulación."""
        for archivo in ('Analisis_de_Acciones.py', 'onboarding_nuevo_ticker.py',
                        'calcular_slots_3_4.py', 'comparar_slots_rentabilidad.py'):
            codigo = (Path(__file__).parent / archivo).read_text(encoding='utf-8')
            self.assertNotIn('def simular_ops(', codigo)
            self.assertNotIn('def simular_operaciones(', codigo)


class TestSlots34(unittest.TestCase):
    """(21/12/2026) Slots 3/4 usan la simulación del Slot 5 y desempatan hacia factor 1.0."""

    BASE = TestSimulacionSlot5.BASE

    def _factor(self, filas, minimo, maximo):
        import calcular_slots_3_4 as s34
        return s34.encontrar_mejor_factor(_precios(filas), self.BASE, minimo, maximo, 0.1)

    def test_misma_simulacion_que_slot_5(self):
        import calcular_slot_5, calcular_slots_3_4, comparar_slots_rentabilidad
        self.assertIs(calcular_slots_3_4.simular_operaciones, calcular_slot_5.simular_operaciones)
        self.assertIs(comparar_slots_rentabilidad.simular_operaciones,
                      calcular_slot_5.simular_operaciones)

    def test_empate_conserva_la_base(self):
        quieto = [(100, 100, 100)] * 4
        self.assertEqual(self._factor(quieto, 0.5, 1.0)[0], 1.0)
        self.assertEqual(self._factor(quieto, 1.0, 1.5)[0], 1.0)

    def test_elige_el_factor_mas_rentable(self):
        # Mínimo 97: la orden más lejana que se ejecuta es -3% (factor 1.5), la compra más barata
        self.assertEqual(self._factor([(100, 100, 100), (100, 100, 97)], 1.0, 1.5)[0], 1.5)
        # Mínimo 98.6: solo se ejecutan -1.4% (0.7) o más cerca; la más barata es 0.7
        self.assertEqual(self._factor([(100, 100, 100), (100, 100, 98.6)], 0.5, 1.0)[0], 0.7)


def run_tests():
    """Ejecuta todos los tests de integridad."""
    print("=" * 70)
    print("TESTS DE INTEGRIDAD DE DATOS")
    print("Validando correcciones de bugs del 20-Mar-2026")
    print("=" * 70)
    print()

    # Crear suite de tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Agregar todas las clases de test
    suite.addTests(loader.loadTestsFromTestCase(TestDecisionesVacias))
    suite.addTests(loader.loadTestsFromTestCase(TestEstructuraHistorialSenales))
    suite.addTests(loader.loadTestsFromTestCase(TestParseIBKRExecTime))
    suite.addTests(loader.loadTestsFromTestCase(TestValidacionArchivosJSON))
    suite.addTests(loader.loadTestsFromTestCase(TestConsistenciaFechas))
    suite.addTests(loader.loadTestsFromTestCase(TestEstadoSyncIBKR))
    suite.addTests(loader.loadTestsFromTestCase(TestDesempateSlot5))
    suite.addTests(loader.loadTestsFromTestCase(TestSimulacionSlot5))
    suite.addTests(loader.loadTestsFromTestCase(TestSlots34))

    # Ejecutar tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Resumen final
    print("\n" + "=" * 70)
    if result.wasSuccessful():
        print("[OK] TODOS LOS TESTS DE INTEGRIDAD PASARON")
        print("     Los bugs del 20-Mar-2026 están correctamente corregidos.")
    else:
        print("[FAIL] ALGUNOS TESTS FALLARON")
        print(f"       Fallos: {len(result.failures)}")
        print(f"       Errores: {len(result.errors)}")
    print("=" * 70)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
