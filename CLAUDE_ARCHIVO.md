# Archivo Historial - Sistema de Trading

> **Este archivo contiene el historial completo de tareas y análisis anteriores.**
> Para información actual, ver `CLAUDE.md`

---

## Tareas Completadas - Diciembre 2025

- [x] Lectura y documentación de ambos scripts
- [x] Creación de bitácora inicial
- [x] Mover bitácora a carpeta permanente del proyecto
- [x] **17/12/2025**: Sistema de comparación señales vs operaciones
- [x] **17/12/2025**: Precios y gráficos en ventana de comparación
- [x] **17/12/2025**: Campos de límite entre scripts corregidos
- [x] **17/12/2025**: Mejoras en ventana "Parámetros Activos"
- [x] **17/12/2025**: Columnas corregidas en ventana "Señales de Trading"
- [x] **17/12/2025**: Implementación de compra/venta múltiple condicional
- [x] **18/12/2025**: Checkboxes para objetivos de optimización
- [x] **18/12/2025**: Corrección nombres de período en historial
- [x] **18/12/2025**: Ventana "Administrar JSON" ampliada (31 columnas)
- [x] **18/12/2025**: Barra de progreso inteligente híbrida
- [x] **18/12/2025**: Mejoras en ventana "Administrar JSON"
- [x] **18/12/2025**: Columnas Prom.Min% y Prom.Max% en "Parámetros Activos"
- [x] **18/12/2025**: Corrección cálculo % acumulado
- [x] **18/12/2025**: Mejoras en ventana "Comparar Señales"
- [x] **18/12/2025**: Ruta CSV guardada automáticamente
- [x] **18/12/2025**: Ordenamiento alfabético de tickers
- [x] **18/12/2025**: Función "Regenerar Históricas"
- [x] **18/12/2025**: Script para descarga automática en la nube
- [x] **19/12/2025**: Botón "Sync GitHub" en interfaz principal
- [x] **31/12/2025**: Persistencia de tickers con sincronización a GitHub
- [x] **31/12/2025**: Advertencia de mercado abierto
- [x] **31/12/2025**: Sincronización GitHub mejorada
- [x] **31/12/2025**: Sistema de backup automático para protección de datos
- [x] **31/12/2025**: Corrección en "Regenerar Históricas"
- [x] **31/12/2025**: Configuración portable en DESCARGAR_DATA_AUTOMATICO.py

---

## Tareas Completadas - Enero 2026

- [x] **02/01/2026**: Mejoras en Sync GitHub
- [x] **02/01/2026**: Renombrado de columnas para mayor claridad
- [x] **02/01/2026**: Ejecutables reconstruidos
- [x] **09/01/2026**: Sistema de vigencia de parámetros (fecha_inicio, fecha_fin)
- [x] **09/01/2026**: Corrección de líneas verticales en gráfico
- [x] **09/01/2026**: Mejoras en ventana "Graficar Precios y Señales"
- [x] **09/01/2026**: Regeneración de señales históricas
- [x] **09/01/2026**: Configuración de fechas de vigencia en parámetros
- [x] **13/01/2026**: Eliminada pestaña "Operaciones" redundante
- [x] **13/01/2026**: Corrección de rutas en generar_senales()
- [x] **13/01/2026**: Control de guardado según horario de mercado
- [x] **13/01/2026**: Filtro para señales sin precio de cierre
- [x] **13/01/2026**: Indicador de tendencia automático
- [x] **14/01/2026**: Corrección import numpy
- [x] **14/01/2026**: Eliminado botón "Actualizar" redundante
- [x] **14/01/2026**: Botón "Graficar" en Historial de Operaciones
- [x] **14/01/2026**: Corrección cálculo precio de venta sugerido
- [x] **15/01/2026**: Resumen de Operaciones en ventana Historial
- [x] **15/01/2026**: Límite de ganancia mínima en optimización (máx 3%)
- [x] **16/01/2026**: Señales para siguiente día de trading
- [x] **17/01/2026**: Visualización de señales en fin de semana
- [x] **17/01/2026**: Función `calcular_cartera_historica(fecha_limite)`
- [x] **17/01/2026**: Regeneración completa de 918 señales históricas
- [x] **17/01/2026**: Corrección regeneración señales históricas
- [x] **18/01/2026**: Ventana de tendencia reducida a 10 días
- [x] **18/01/2026**: Nueva columna de tendencia larga (30 días)
- [x] **18/01/2026**: Líneas de tendencia en gráfico
- [x] **18/01/2026**: Corrección persistencia de gráfico
- [x] **18/01/2026**: Tickers faltantes agregados a slots 3 y 4
- [x] **19/01/2026**: Checkboxes en ventana "Graficar Precios y Señales"
- [x] **19/01/2026**: Análisis de señales enero 2026 (02-01 a 16-01)
- [x] **19/01/2026**: Simulación de ganancia por slot y ticker
- [x] **19/01/2026**: Análisis extendido Slots 1 y 2 (01-Dic-2025 a 16-Ene-2026)
- [x] **19/01/2026**: Creación Slot 5 (Optimizado-febrero) basado en Slot 3
- [x] **21/01/2026**: Mejoras en ventana gráfico de Historial
- [x] **21/01/2026**: Botón "Editar" en Historial de Operaciones
- [x] **22/01/2026**: Filtros en ventana "Comparar Señales"
- [x] **22/01/2026**: Checkbox "Ver guardadas" en ventana de Señales
- [x] **24/01/2026**: Botón "Exportar Excel" en Historial
- [x] **24/01/2026**: Filtros por Ticker y Fecha en Historial
- [x] **24/01/2026**: Colores por tipo de operación
- [x] **24/01/2026**: Apertura rápida de Analisis_de_Acciones.py (lazy imports)
- [x] **30/01/2026**: Nuevos parámetros para febrero - Slots 3, 4 y 5

---

## Análisis Históricos

### Simulación Enero 2026 (02-01 a 16-01)

**Resultado por slot** (mercado bajista):
- Slot 3 (CLAUDE-largo-enero): -0.70% (mejor)
- Slot 4 (CLAUDE-Corto-enero): -1.58%
- Slot 1 (Original): -1.60%
- Slot 2 (Original-b): -2.18%

**Tickers rentables**: AVGO (+3.0%), GLD (+2.3%), AMZN (+1.2%)
**Tickers con pérdida**: META (-2.7%), MSFT (-2.2%), PLTR (-0.1%)

### Análisis Extendido (01-Dic-2025 a 16-Ene-2026)

- Slot 2 mejor que Slot 1: -1.85% vs -2.00%
- Mejor ticker: GLD (+7.4%)
- Peor ticker: PLTR (-6.3%)

### Resumen Mercado Enero 2026

- **Alcistas**: GLD (+11.9%), META (+10.2%), AMZN (+5.7%)
- **Neutrales**: QQQ (+1.4%), SPYM (+1.3%), NVDA (+1.2%)
- **Bajistas**: TSLA (-1.7%), AAPL (-4.3%), AVGO (-4.7%), MSFT (-9.0%), PLTR (-12.7%)

---

## Tareas Completadas - Febrero 2026

- [x] **02/02/2026**: Simplificación de permisos Claude Code
- [x] **02/02/2026**: Diagnóstico y relanzamiento de GitHub Actions
- [x] **02/02/2026**: Campo "Límite plataforma" en ventana Señales
- [x] **05/02/2026**: Mejoras campo "Límite plataforma" (ESPERAR si no cumple ganancia mínima)
- [x] **05/02/2026**: Cuenta IBKR UK creada (Cash, £1000)
- [x] **07/02/2026**: Script de integración IBKR completado
- [x] **07/02/2026**: Sistema multi-plataforma para historial
- [x] **08/02/2026**: Script `automatizar_trading.py` (CLI headless)
- [x] **10/02/2026**: Opciones Paper/Real en ventana Señales
- [x] **15/02/2026**: Recálculo Slot 5 (Optimizado-feb16)
- [x] **15/02/2026**: Corrección de hooks de Claude Code
- [x] **16/02/2026**: Sistema multi-plataforma/modo para señales
- [x] **16/02/2026**: Script `simular_rendimiento_slots.py`
- [x] **16/02/2026**: Nuevo Slot 5 basado en Slot 3 (ganador real)
- [x] **16/02/2026**: Combobox vigencia y validación traslape en parámetros
- [x] **16/02/2026**: Fix filtro "Comparar Señales" para IBKR-UK
- [x] **17/02/2026**: Slot 6 "Claude diario" - Análisis autónomo (Trading_Claude.py)
- [x] **17/02/2026**: Mejoras Slot 6 - Precios de slots 1-5
- [x] **22/02/2026**: Fix Slot 6 cantidades (mostrar cantidad cuando hay precio)
- [x] **22/02/2026**: Validación fecha análisis Slot 6 (no mostrar datos desactualizados)
- [x] **22/02/2026**: Fix radio buttons Modo en Registrar/Editar Operación
- [x] **22/02/2026**: Sync automático de precios en Trading_Claude.py
- [x] **22/02/2026**: Validación IBKR-UK en Slot 6 (capital, posiciones, límites)
- [x] **22/02/2026**: GitHub Actions para análisis Slot 6 automático (9:00 AM NY)
- [x] **22/02/2026**: Archivo estado_ibkr_sync.json para sincronización cloud
- [x] **22/02/2026**: Fix Slot 6 GUI - usar señales recién generadas en vez de historial
- [x] **22/02/2026**: Fix Slot 6 - Cartera real de plataforma seleccionada
- [x] **22/02/2026**: Fix Slot 6 - Cantidades: cant_compra=1, cant_venta=1 si hay acciones
- [x] **22/02/2026**: Fix Slot 6 - Regenerar al cambiar plataforma en dropdown
- [x] **22/02/2026**: Guardar señales en fin de semana (son para el lunes)
- [x] **23/02/2026**: Tabla de análisis consolidada para Claude (Trading_Claude.py v1.5.0)
- [x] **24/02/2026**: Fix yfinance MultiIndex en descargar_precios_cloud.py y GUI
- [x] **24/02/2026**: Validación de formato yfinance con avisos claros (detecta cambios futuros)
- [x] **24/02/2026**: Script `sync_ibkr_automatico.py` para sincronizar IBKR Paper/Live
- [x] **24/02/2026**: Tarea programada Windows para sync automático 16:30 (Lun-Vie)
- [x] **24/02/2026**: Validación hora NY antes de sincronizar (aviso si mercado abierto)
- [x] **24/02/2026**: Hook `check_slot6_trigger.py` para detectar trigger Slot 6 al abrir Claude Code
- [x] **25/02/2026**: Fix Trading_Claude.py - Regenerar señales slots 1-5 con precios actuales (v1.6.0)
- [x] **25/02/2026**: Slot 6 debe elegir precios de S1-S5 (no inventar), mostrar slot origen
- [x] **25/02/2026**: Slot 6 solo incluye tickers con parámetros en S1/S2 (excluir BRK-B, SPY, XLK)
- [x] **25/02/2026**: Validación hora NY en descarga: si <16:30 usar cierre día anterior
- [x] **25/02/2026**: Checklist ampliado con verificación de consistencia GUI vs datos
- [x] **25/02/2026**: Añadir 3 fechas de referencia al análisis Slot 6 (fecha_cierre_usado, fecha_analisis, fecha_trading)
- [x] **25/02/2026**: Añadir 3 fechas de referencia a Slots 1-5 en historial_senales.json (v3.5.0)
- [x] **25/02/2026**: Validación fecha_trading en Slot 6 - solo mostrar si coincide con fecha calculada (v3.6.0)
- [x] **25/02/2026**: Mensaje de aviso en GUI cuando Slot 6 no tiene análisis actualizado (v3.8.0)

---

## Tareas Completadas - Marzo 2026

- [x] **01/03/2026**: Generación de CSVs 12 meses (FEB25_FEB26) para 15 tickers
- [x] **01/03/2026**: Análisis headless de 15 tickers con `analizar_ticker_headless.py`
- [x] **01/03/2026**: Fix escala promedio_maximos/minimos ×100 en `analizar_ticker_headless.py`
- [x] **01/03/2026**: Botón "Calcular Slots 1/2" en ventana Parámetros Activos (parámetros ponderados)
- [x] **01/03/2026**: Fórmula correcta Compra N y Venta N: (Rentab + Margen) / 2 por período
- [x] **01/03/2026**: Factores diferenciados: Slot 1 (0.5, 0.3, 0.2), Slot 2 (0.4, 0.3, 0.3)
- [x] **01/03/2026**: Cálculo Slot 1 y Slot 2 con parámetros ponderados 12 meses
- [x] **01/03/2026**: Script `comparar_slots_rentabilidad.py` - Compara rentabilidad S1 vs S2
- [x] **01/03/2026**: Script `calcular_slots_3_4.py` - Optimiza factor individual por ticker
- [x] **01/03/2026**: Botón "Calcular Slot 3/4" en ventana Parámetros Activos (Analisis_de_Acciones.py)
- [x] **01/03/2026**: Cálculo Slot 3 y Slot 4 con factores optimizados por ticker
- [x] **01/03/2026**: Script `calcular_slot_5.py` - Optimiza Slot 5 (mejor de 1-4 con ±30%)
- [x] **01/03/2026**: Botón "Calcular Slot 5" en ventana Parámetros Activos
- [x] **02/03/2026**: Script `onboarding_nuevo_ticker.py` - Proceso completo de onboarding (7 pasos)
- [x] **02/03/2026**: Integración onboarding en "Agregar Ticker" con diálogo de confirmación
- [x] **02/03/2026**: Threading para onboarding (no congela interfaz, ~9 min por ticker)
- [x] **02/03/2026**: Fix: ticker solo se agrega a lista si onboarding tiene éxito
- [x] **02/03/2026**: Fix: usar `extraer_ticker_csv.py` existente (columnas con tildes)
- [x] **02/03/2026**: Fix: convertir fechas a string para JSON serializable
- [x] **02/03/2026**: Reparación JSON corrupto `Resultado_de_Analisis.json`
- [x] **02/03/2026**: Prueba exitosa onboarding KMI (todos los slots calculados)
- [x] **02/03/2026**: Trading_Claude.py v1.7.0 - Guía obligatoria y log de sustentos (analisis_slot6_log.json)
- [x] **02/03/2026**: Fix GUI Slot 6: mostrar ESPERAR cuando esa es la recomendación (no vender/comprar en minúsculas)
- [x] **02/03/2026**: Regla de selección de precios Slot 6: VOLÁTIL (extremos) vs NO VOLÁTIL (según indicadores)
- [x] **02/03/2026**: Decálogo de Eficiencia documentado en CLAUDE.md
- [x] **02/03/2026**: Sync IBKR: fuente única `historial_operaciones.json` (eliminar `estado_ibkr_sync.json`)
- [x] **02/03/2026**: Sync IBKR automático: descarga operaciones del día (no solo capital/posiciones)
- [x] **02/03/2026**: Fix sync IBKR: usar `exec_id` único en lugar de `orden_id=0` (evita duplicados)
- [x] **02/03/2026**: Fix sync IBKR: ignorar conversiones de moneda (GBP, USD, EUR)
- [x] **02/03/2026**: Fix sync IBKR: posiciones como dict con detalle {ticker: cantidad}
- [x] **02/03/2026**: Mismas correcciones aplicadas a botón "Sync IBKR" de GUI
- [x] **03/03/2026**: Fix `descargar_precios_cloud.py`: usar `period="5d"` cuando mercado no ha cerrado (v1.3.0)
- [x] **08/03/2026**: Fix botones "Comparar Señales": movidos a línea de filtros (arriba) para evitar problemas con notebook expand
- [x] **08/03/2026**: Eliminado botón "Limpiar Todo" (destructivo, eliminaba todo el historial)
- [x] **08/03/2026**: Fix error NoneType format: precios None ahora se manejan correctamente con `or 0`
- [x] **08/03/2026**: Fix gráfico duplicados: eliminar múltiples valores por fecha (señales de diferentes plataformas/modos)
- [x] **08/03/2026**: Agregado try/except en poblar_arboles() para capturar errores sin bloquear botones
- [x] **08/03/2026**: Opción "Rango" en gráfico de señales: Completo o 30 días (eje X se ajusta al rango)
- [x] **08/03/2026**: Opción "Rango" en gráfico de Historial de Operaciones
- [x] **09/03/2026**: Fix métricas Realizada/Global no se recalculaban al cambiar Modo (faltaba actualizar_labels_ticker)
- [x] **09/03/2026**: Fix variables duplicadas lbl_realizada/lbl_global (renombradas a lbl_realizada_filtro/lbl_global_filtro)
- [x] **09/03/2026**: Botón "Total Real" en Historial de Operaciones (suma todas las plataformas en modo Real)
- [x] **12/03/2026**: Fusión de decálogos y reorganización de CLAUDE.md
- [x] **15/03/2026**: GUI "Actualizar precios": layout dos columnas (plataforma + lista general)
- [x] **15/03/2026**: Nueva sección `tickers_globales` en `tickers_descarga.json`
- [x] **15/03/2026**: Funciones: `obtener_tickers_globales()`, `agregar_ticker_global()`, `quitar_ticker_global()`
- [x] **15/03/2026**: Panel "Lista General de Tickers": onboarding solo aquí, plataformas solo asignan
- [x] **15/03/2026**: Fix `quitar_ticker_global`: solo permite quitar si no está en ninguna plataforma, conserva parámetros
- [x] **15/03/2026**: Formateo capital con comas de miles en Editar Manual (ej: $10,000.00)
- [x] **15/03/2026**: Comandos rápidos en CLAUDE.md: "cerrar sesión", "commit", "actualizar bitácora"
- [x] **15/03/2026**: Fix `descargar_precios_cloud.py`: prioriza `tickers_globales` para GitHub Actions
- [x] **15/03/2026**: Contador "Ops: N" en Historial de Operaciones (se actualiza según filtros)
- [x] **15/03/2026**: ComboBox de tickers en Registrar Operación (según plataforma/modo seleccionado)
- [x] **15/03/2026**: Análisis rango intradía vs cierre anterior: `data/rango_intradiario.json` (18 tickers, 4 períodos)
- [x] **15/03/2026**: Columnas Min1m y Max1m en Señales de Trading (rango promedio último mes)
- [x] **15/03/2026**: Slot 5 recalculado con rango unificado (2026-03-15 a 2026-03-29)
- [x] **15/03/2026**: Fix OXY/QQQM: promedio_minimos/maximos estaban ×100 (corregidos en todos los slots)
- [x] **15/03/2026**: Fix `onboarding_nuevo_ticker.py`: eliminar ×100 duplicado en promedio_minimos/maximos
- [x] **16/03/2026**: Configuración Engram (memoria persistente IA): MCP server, hooks SessionStart/Stop, proyecto TRADING

---

## Tareas Completadas - Abril 2026

- [x] **11/04/2026**: Botón "📈 Rentabilidad" en Historial de Operaciones: fix error `HISTORIAL_FILE is not defined` → reemplazado por `cargar_historial_operaciones_completo()` (v3.10.5)
- [x] **11/04/2026**: Tabla detalle por ticker: mismas columnas que Resumen (Comprado, Vendido, Cartera, Ganancia, Rent%, Máx%, Mín%) con colores verde/rojo
- [x] **11/04/2026**: Gráfico interactivo: al seleccionar un ticker en el detalle, el gráfico muestra su rentabilidad diaria en las 3 plataformas; al hacer clic en el resumen vuelve a la vista global

---

## Tareas Completadas - Julio 2026

- [x] **20/07/2026**: Sync IBKR Real — diagnóstico "no apareció la ventana": la tarea de arranque ejecutaba `python ... >> log` y al cerrarse la consola durante el logon el diálogo moría con `^C`. Fix en `sync_ibkr_flex.py` (v1.1.0): el diálogo se lanza en proceso independiente (`pythonw` detached) que sobrevive al cierre de la consola.
- [x] **20/07/2026**: Eliminado `data/estado_ibkr_sync.json` (obsoleto). La fuente única de estado IBKR Real es `historial_operaciones.json → config_plataformas.IBKR-UK.ultimo_sync_real`. Verificado que ningún consumidor activo lo leía (MCP `_get_portfolio` y GUI `subir_estado_ibkr_a_github` eran código muerto). CLAUDE.md corregido (3 referencias).
- [x] **20/07/2026**: Explicado por qué el sync corre ~8:07 y no al login: la tarea semanal "Sync IBKR Flex" está a las 07:58 con `StartWhenAvailable=True`; al perderse el inicio (PC no disponible a las 07:58), Windows la ejecuta con retraso de hasta ~10 min. Habilitado `WakeToRun` en la tarea + "Permitir temporizadores de reactivación" (AC) para que despierte a las 07:58 (laptop; solo desde Suspensión).
- [x] **20/07/2026**: **Paso B — Revisión y aprobación de Claude del Slot 6.** `Trading_Claude.py` genera decisiones MECÁNICAS (no llama a ningún LLM); se detectó que "comprar" en máximos no se vetaba. Nuevo `revisar_y_aprobar_slot6.py` (v1.0.0): `--revisar` (hoja que marca compras en máximos/RSI>70/P90+), `--aprobar` (aplica ajustes y estampa `revision_claude` auditable + confirmación), `--estado`. CLAUDE.md: pasos 6-7 del trigger ahora obligan revisión + aprobación (no hay Slot 6 válido sin `revision_claude.aprobado=true`).
- [x] **20/07/2026**: Aplicado Paso B al análisis del día: vetadas compras en máximos AAPL (TYBA Real, IBKR-UK Paper) y OXY (IBKR-UK Real) → esperar; aprobado por claude-opus-4-8.
- [x] **20/07/2026**: Candado de aprobación en `enviar_ordenes_ibkr.py` (v1.2.0): antes de enviar órdenes del Slot 6, si falta el sello `revision_claude.aprobado`, muestra una ventana de advertencia con opción Aprobar (override manual registrado) o Rechazar (cancela el envío).
- [x] **20/07/2026**: Regla "compra en máximos históricos" en `Trading_Claude.py` (v2.8.0): **solo IBKR-UK Paper**, si el precio está en percentil P90+ el % de caída exigido para comprar se **triplica** (ej. AAPL −0.5%→−1.5%, 332.07→328.73). No veta ni pone compra en cero; mantiene el tope dinámico. Constante `FACTOR_DESCUENTO_MAXIMOS=3`, función `aplicar_descuento_maximos_historicos`, +6 tests (`TestDescuentoMaximosHistoricos`, 30 en total).
- [x] **21/07/2026**: CMD del Slot 6 garantiza revisión + sello (A+B). `run_slot6_cmd.py`: prompt explícito que exige el Paso B completo (no termina sin `revision_claude.aprobado=true`); ventana queda abierta sin bloquear (se quitó `input()`). `verificar_slot6.py`: muestra el sello por plataforma y un bloque final **APROBADO POR CLAUDE** o **ATENCION: SIN APROBACION**. Flag `--solo-revision` para evitar doble corrida mecánica desde el botón de Trading FCP.
- [x] **21/07/2026**: Fix bug de fecha en `ejecutar_slot6_diario.bat` (parseo locale español `mar 21/07/2026` → ahora `Get-Date` de PowerShell). Diagnóstico del error `4320` de las tareas Slot 6 (rechazo por instancias solapadas: `Trigger_Slot6_NY` con 2 triggers + `IgnoreNew` + scripts que esperaban input).
- [x] **21/07/2026**: **Limpieza tarea `Slot6_Analisis_Diario`**. Contexto/historia (no estaba documentada): la creó favio a mano en Task Scheduler el **07/03/2026 02:51** (desc. "Para que Claude analise y proponga precios"), corría diario 8:00 AM y ejecutaba `ejecutar_slot6_diario.bat` (solo prep + trigger, NO el análisis). Corrió del 07 al 11/03, luego fue **superseded por `Trigger_Slot6_NY`** (el `.ps1` que abre el CMD con `run_slot6_cmd.py`) y quedó **deshabilitada pero no eliminada**. Todo su prep es redundante con GitHub Actions (`actualizar_precios.yml` + `analisis_diario_slot6.yml`). **Acción de hoy**: eliminada la tarea (con export de respaldo) y **retirado `ejecutar_slot6_diario.bat`** (nombre engañoso; su corrida manual generaba un trigger duplicado malformado). **Nuevo lanzador claro**: `Analisis_Slot6_Manual.bat` → abre CMD y corre `run_slot6_cmd.py` (análisis completo + sello, ventana queda abierta).

- [x] **22/07/2026**: `sync_ibkr_flex.py` v1.2.0 — **guard anti-choque**. La tarea ONLOGON corrió 07:53 (al desbloquear) y la programada 07:58; IBKR rechazó la segunda ("Statement could not be generated at this time"). Ese error ya sumaba 4 apariciones en el log y el 26-jun escaló a "Too many failed attempts" (bloquea la query Flex). Ahora, si el último sync exitoso fue hace <30 min (`MINUTOS_MIN_ENTRE_SYNCS`), se omite antes de llamar a IBKR (salida limpia, sin diálogo); flag `--force` para saltearlo. El guard vive en el script, así protege dispare la tarea que dispare.
- [x] **22/07/2026**: **BUG CRÍTICO corregido** en `revisar_y_aprobar_slot6.py` (v1.1.0). El análisis del 22-jul se cortó tras 2 plataformas y se relanzó, dejando **entradas duplicadas** de TYBA Real e IBKR-UK Real. `--aprobar` usaba `next()` (primera coincidencia) y aplicó los vetos a las entradas **viejas**, mientras la GUI y `enviar_ordenes_ibkr.py` leen la **más reciente** → AAPL (TYBA Real) y OXY (IBKR-UK Real) quedaron como `comprar` pese a estar vetados por sobrecompra en máximos. **Fix**: `entradas_de_fecha()` ahora deduplica por (plataforma, modo) conservando la más reciente y avisa si detecta duplicados. **Datos del día corregidos**: eliminados los 2 duplicados y re-aplicados los vetos a las entradas vigentes (verificado: 4 plataformas, AAPL/OXY en `esperar`, sello en todas).
- [x] **22/07/2026**: `revisar_y_aprobar_slot6.py` v1.2.0 — **purga de duplicados obsoletos** al aprobar. Ignorarlos no alcanzaba: quedaban en el archivo y contaminaban a otros consumidores. Se auditaron los 5 lectores de `decisiones_claude.json`: `enviar_ordenes_ibkr.py`, la GUI (ruta de órdenes) y `verificar_slot6.py` son seguros (usan la más reciente), pero **`mcp_trading_server.py` itera TODAS las entradas y acumula órdenes** → con duplicados mostraba cada orden **dos veces** en Claude Desktop (riesgo de enviar el doble); el banner de estado de la GUI también las listaba repetidas. Ahora `--aprobar` deja **una entrada por (plataforma, modo)** y reporta las purgadas. **Condición de seguridad**: una entrada vieja solo se elimina si la más reciente es **al menos igual de completa** (≥ nº de tickers); si el relanzamiento quedó más corto (análisis parcial), se **conservan ambas** y se avisa, para no perder el análisis más completo. Probado en ambos casos (purga con 18≥18; conserva con 5<18).
- [x] **23/07/2026**: Diagnóstico de fallo del análisis matutino. `run_slot6_cmd.py` mostraba *"Analisis completado"* pero luego *"No se encontró análisis"*: el `claude -p` falló con *"OAuth session expired"* y, como el script mecánico estaba acoplado **dentro** del `claude -p`, no llegó a correr nada. El usuario reautenticó con `claude auth login` (`claude auth status` → `loggedIn: true`).
- [x] **24/07/2026**: **`run_slot6_cmd.py` — separa mecánico (script) de revisión (Claude) + mensajes honestos.** Ahora corre en 2 pasos: **[1/2]** `ejecutar_slot6_todas_plataformas.py --force` (Python puro, SIN Claude → siempre genera el borrador aunque Claude no esté disponible); **[2/2]** `claude -p --solo-revision` (revisión + sello, necesita OAuth). Estado final HONESTO: `ERROR MECÁNICO` / `BORRADOR SIN REVISIÓN` / `OK con sello`. **Aviso de reautenticación con instrucciones** en el mismo CMD (pre-chequeo `claude auth status`; si no hay sesión, no intenta y muestra los pasos: `claude auth login` → `claude auth status` → `run_slot6_cmd.py --solo-revision`). `verificar_slot6.py`: header neutro *"RESULTADO DEL ANALISIS SLOT 6"*.
- [x] **24/07/2026**: Resuelto fallo de `git push` durante el análisis (*non-fast-forward* + merge a medias con conflicto en `trigger_analisis_claude.json`, local atrás del remoto por precios de GitHub Actions). Resuelto el conflicto (trigger del 24), concluido el merge y pusheado. Causa de fondo pendiente: el script de análisis hace commit+push sin reconciliar bien con el remoto (mismo patrón ya arreglado en `sync_ibkr_flex.py`). Análisis del 24 verificado: 4 plataformas, aprobado, 5 decisiones marcadas correctamente mantenidas como `comprar` (todas RSI 44-63, ninguna sobrecomprada; SPYM incluso oversold). Trigger marcado `confirmado`.

- [x] **24/07/2026**: **BUG de trades perdidos en el sync IBKR** (`sync_ibkr_flex.py` v1.3.0 y `sync_ibkr_automatico.py` v1.3.0). El `exec_id` se armaba con `símbolo+hora(al segundo)+lado+cantidad`, sin el precio ni el ID real de IBKR. IBKR parte una orden en varios *fills*; dos fills de la misma cantidad en el mismo segundo generaban el **mismo exec_id** y el segundo se descartaba (caso real: 2 compras TSLA @ $341 el 23/07 → quedó una sola; el usuario agregó la faltante a mano). **Fix retrocompatible**: se usa el ID real de IBKR (`ibExecID`/`tradeID` en Flex, `execId` en TWS) para desambiguar **solo** cuando hay colisión — el primer fill conserva el exec_id sintético (no duplica trades históricos al re-sincronizar); los fills adicionales del mismo segundo reciben sufijo `#<idReal>`. Además deduplica el doble loop (fills+executions) de TWS por `execId`. Probado con XML de 2 fills @ $341 mismo segundo (conserva ambos) + re-listado (lo ignora).
- [x] **30/07/2026**: **Duplicados en el historial IBKR-UK Real por el cambio de esquema del `exec_id`** (Eastern→UTC) en `sync_ibkr_flex.py`. Un mismo fill re-sincronizado bajo los dos esquemas quedaba con `exec_id` distinto (offset exacto de 4 h) y burlaba el dedup: 2 compras AVGO (26/06 @368/@364) y 2 ventas PLTR (01/07) duplicadas, + 1 entrada manual TSLA (23/07 @341) solapada con el sync. **Eliminados 5 registros** → AVGO 5→3, PLTR 11→15, TSLA 5→4, todos cuadran con TWS. **Fix**: se persiste `ib_exec_id` (ID real de IBKR, independiente de zona horaria) y se deduplica por `exec_id` **AND** `ib_exec_id` (probado: mismo fill con hora en otro esquema ya no se agrega).
- [x] **30/07/2026**: **Control de cantidad IBKR vs historial** en `sync_ibkr_flex.py` (`validar_discrepancias()`). Tras cada sync compara la posición IBKR (`OpenPosition`) contra el neto del historial por ticker; si no coinciden alerta en consola + `data/alertas_discrepancias.json` + recuadro rojo en el diálogo del sync. Detectó de una la discrepancia extra de TSLA (5≠4). El sync Flex antes no tenía ningún control (el de la GUI `validar_discrepancias_ibkr` solo corre en el botón "Sync IBKR").
- [x] **30/07/2026**: La GUI (`Recomendar_Compra_Venta.py`) **lee `data/alertas_discrepancias.json` al abrir** (`root.after`) y muestra un `messagebox` si la cantidad IBKR no coincide con el historial, sin depender de tener abierta la ventana del sync.
- [x] **30/07/2026**: `monitor_precios_intraday.py` v1.2.0 — **regla de toma de ganancia (take-profit)**. El pico intradiario de MSFT (+15.5%, high $458.69) no se vendió: el salto volvió la tendencia larga alcista (+40) y `obtener_max_ventas_permitidas` devuelve 1 → con `max_ventas=1` el monitor marcaba los niveles "alcanzados" pero no vendía (además el costo base real en cartera bajo Menor-Valor-Primero era $418.53, no el $398.77 que el usuario veía). **Nueva regla** independiente del tope por tendencia: si la ganancia sobre el costo real en cartera ≥ `TAKE_PROFIT_PCT` (8%), vende hasta `TAKE_PROFIT_MAX_VENTAS` (2) por día. Probado con el caso real (vende a $458.69 = 9.6%, no vende bajo 8%).
- [x] **30/07/2026**: **SPYM retirado de IBKR-UK Paper** en `tickers_descarga.json`. Es un ETF de EE.UU. e IBKR-UK lo rechaza por PRIIPs/KID (*"No Trading Permission… product does not have a KID"*): retail no puede operar ETFs sin KID. Solo afecta ETFs (las acciones, incl. NDAQ, no). SPYM sigue operándose en TYBA; no había posiciones ni operaciones de SPYM en IBKR-UK.

---

## Tareas Completadas - Agosto 2026

- [x] **05/08/2026**: **Capital completo del LIVE (Real) en "Historial de Operaciones"** (`sync_ibkr_flex.py`). Antes el sync Flex guardaba solo `capital: "GBP {cash}"` (descartaba el cash USD que igual leía, y no calculaba el valor de posiciones), por eso LIVE mostraba un solo monto GBP mientras PAPER mostraba el desglose. **Parte A** (v1.4.0): `parsear_xml` recolecta el cash de GBP **y** USD (`balances_por_moneda`) → la GUI muestra la línea "Cash: GBP… / USD…" (ya tenía el render). **Parte B** (v1.5.0): lee `positionValue` por posición (`stocks_por_moneda`) y `EquitySummaryInBase.total` (NAV base GBP) para armar el capital estilo Paper `£{NAV} = {acciones por moneda} + {cash por moneda}`, con fallback + aviso en el log si el Flex query no trae esos campos. Depende de que el Flex query incluya `positionValue`/`EquitySummaryInBase` (a confirmar en el próximo sync exitoso). Probado con XML sintético.
- [x] **06/08/2026**: `Trading_Claude.py` v2.9.0 — **abortar el análisis Slot 6 si la data de precios está desactualizada**. `sincronizar_precios_si_necesario()` ya intentaba bajar los precios (GitHub + `descargar_precios_cloud.py`) y devolvía `False` si seguían viejos, pero el llamador solo imprimía `[WARN] Continuando con datos locales…` y **corría igual** → sello "aprobado" sobre datos viejos (caso 06/08 por falta de red). Ahora, al fallar el sync, muestra aviso **prominente en el CMD** (*"NO SE PUEDE EJECUTAR EL ANALISIS SLOT 6 – DATA DESACTUALIZADA"*), hace chequeo de red (`_hay_conexion_internet`) y si no hay agrega *"CAUSA PROBABLE: SIN CONEXION A INTERNET"*; **aborta con `sys.exit(3)`**. `ejecutar_slot6_todas_plataformas.py` corta el loop al ver el exit 3 (sin reintentar ni seguir con las otras plataformas); `run_slot6_cmd.py` muestra estado *"CANCELADO – DATA DESACTUALIZADA"*. Probado (monkeypatch) con red y sin red; tests de reglas/integridad OK.
- [x] **06/08/2026**: **Trading FCP — 2 fixes de UX en la ventana "Slot 6 — Análisis en progreso"** (`Trading_FCP.py`). (1) Los botones "Sí, ejecutar / No, cerrar" (que lanzan el análisis contextual de Claude) quedaban **fuera del área visible**: el log con `expand=True` ocupaba todo y el `frame_accion` se empaquetaba al final, debajo → había que agrandar la ventana. Fix: el panel se ancla `side="bottom"` desde el inicio + el Text del log pide `height=12` mínimo + ventana 500→560. (2) La **ventana CMD** del análisis contextual **se cerraba al terminar** (se lanzaba con `python ... CREATE_NEW_CONSOLE`; al salir Python, la consola muere). Fix: lanzar con `cmd /k` (igual que el lanzador `.ps1`), con doble comilla externa para rutas con espacios → la ventana con los resultados **queda abierta**. Probados (layout con Tk oculto: panel en y=476..560; quoting con `cmd /c` + script temporal).
- [x] **07/08/2026**: **Confirmada la Parte B del capital LIVE** (`sync_ibkr_flex.py`). El usuario editó su Activity Flex Query en IBKR agregando **Position Value** (Open Positions) y la sección **Equity Summary in Base**. Verificado en el sync de 08:58: `ultimo_sync_real` ahora trae `stocks_por_moneda` (USD 7,789.94) y la línea "Capital:" de LIVE muestra el total desglosado como PAPER: `£11,492.65 = $7,789.94 + £201.25 + $7,401.17`. Sin cambios de código (la Parte B ya estaba; solo faltaban los campos del Flex). Aparte: `trigger_analisis_claude.json` se escribe sin BOM (el BOM hacía que el hook `check_slot6_trigger` reportara "PENDIENTE" aunque estuviera `confirmado`).
- [x] **21/08/2026**: **Fallo del Slot 6 por token OAuth vencido + auto-recuperación.** La corrida programada (08:01) y un reintento manual por la interfaz dejaron **8 borradores duplicados, todos SIN aprobar**: la revisión `claude -p --solo-revision` rebotó con `401 OAuth access token has expired`. **Diagnóstico** (con el git log del día como evidencia — 2 corridas mecánicas 08:02-08:11 y 08:46-08:50, y el fallo de la 2ª en ~1 min prueba que la espera no se activó): el pre-chequeo por `claude auth status` **no detecta** un token vencido server-side (reporta `loggedIn:true` igual), por eso `esperar_reautenticacion()` nunca se disparaba; y la renovación OAuth es **interactiva** (en la corrida desatendida de las 8 AM nadie la hace). **Fixes**: (1) `run_slot6_cmd.py` — la revisión corre en un **LOOP** que captura el 401 **durante** la corrida (patrones ampliados con "oauth access token has expired"/401), espera la reautenticación hasta 10 min y **reintenta solo**; si no se completa, deja `data/alerta_reauth_slot6.json`. (2) `Recomendar_Compra_Venta.py` — la GUI lee esa alerta al abrir y avisa (visible aunque nadie haya visto el CMD). **Slot 6 del día completado a mano** con el token ya válido: revisado y aprobado (claude-opus-4-8), vetos **PLTR ×2** (RSI 78.2, sobrecompra) y **OXY** (máximos + resistencia) en contexto cauto (Nasdaq −1%, VIX↑, Fed hawkish, Irán); **4 duplicados purgados**. **Límite conocido**: OAuth no se puede renovar solo; la corrida de las 8 AM sigue necesitando `claude auth login` en algún momento.
- [x] **24/08/2026**: `sync_ibkr_flex.py` v1.6.0 — **reintento con backoff ante DNS/conexión transitoria**. El sync cortaba al primer fallo de DNS (`[Errno 11002] getaddrinfo failed`), que resultó **intermitente** (resolvía y fallaba en segundos). Nuevo `_get_con_reintentos` envuelve los `requests.get` (SendRequest y GetStatement): ante `ConnectionError`/`Timeout` reintenta hasta 4× con backoff (15/30/45s) y solo se rinde si el fallo es persistente. Probado con mock (recupera al 3er intento; re-lanza tras agotar).
- [x] **25/08/2026**: **Duplicados manuales IBKR-UK Real** eliminados: AVGO (compra manual 08-20 @363) e IGLN.L (venta manual 08-24 @90.195), ambos duplicaban fills del sync. El de AVGO había **reaparecido tras un `git pull`** (el borrado desde la GUI era local y sin commitear). Post-fix: AVGO=1, IGLN.L=51 (cuadran con IBKR).
- [x] **25/08/2026**: **GUI — commit+push automático del historial** (`Recomendar_Compra_Venta.py` v3.12.0). Causa raíz del punto anterior: los borrados/cargas manuales se guardaban solo en el archivo local y un `git pull`/sync posterior los revertía. Nuevo `commitear_historial_git()` (add + commit + `pull --rebase --autostash` + push de `historial_operaciones.json`), llamado tras **eliminar / registrar / editar** operaciones. Silencioso ante errores (no rompe la GUI).
- [x] **29/08/2026**: **Reconciliación PLTR IBKR-UK Paper** — el sync por TWS API (`ib_insync`) solo trae ejecuciones **del día**, así que las 2 ventas del 08-19 (@173.52, @173.05) nunca se capturaron y el historial mostraba +2. Agregadas manualmente (con `exec_id` en formato Flex para que un futuro sync las deduplique) → PLTR=3=TWS.
- [x] **29/08/2026**: **Sync Flex para Paper** (`sync_ibkr_flex.py` v1.7.0 → v1.7.1). Parametrizado por **MODO**: `--paper` sincroniza la cuenta Paper (`config_flex_ibkr_paper.json` → `ultimo_sync_paper`, ops `modo=Paper`, alerta en `alertas_discrepancias_paper.json`); sin el flag, Real como siempre. **Motivo**: el sync por TWS API pierde trades de días no sincronizados; el Flex trae un **rango de 30 días** y no se pierden. Fix v1.7.1: aceptar `OpenPosition` **sin** `assetCategory` (el Flex de Paper no incluye ese campo → antes descartaba todas las posiciones). GUI v3.12.1 lee `alertas_discrepancias_paper.json`. **Bonus (bug latente):** el `.gitignore` estaba en **UTF-16** y git **no lo leía** (ninguna regla funcionaba → riesgo de commitear el token Flex); reescrito en UTF-8 + reglas de Paper. Nuevos: `config_flex_ibkr_paper_template.json`, `sync_ibkr_flex_paper.bat`. Verificado end-to-end contra el reporte real: 8 posiciones + 47 trades + capital total (`£1,027,251 = $stocks + £cash + $cash`); historial Paper cuadra con el Flex.
- [x] **29/08/2026**: **Tarea programada del Flex Paper** — creada `Sync IBKR Flex Paper` (L-V **08:05**, StartWhenAvailable + WakeToRun, corre `sync_ibkr_flex_paper.bat`) y **movido el análisis Slot 6** (`Trigger_Slot6_NY`) de 08:01 a **08:07** (lo cambió el usuario; la tarea está protegida y no se puede editar sin admin). Cronología final de días hábiles: **07:58 Real → 08:05 Paper → 08:07 análisis** (usa posiciones frescas de ambas cuentas).

---

## Tareas Completadas - Diciembre 2026

- [x] **21/12/2026**: **Slot 5 simula con el cierre real anterior** (`calcular_slot_5.py` v2.0.0). Antes compraba/vendía según el % desde el primer día de la ventana y daba todo por ejecutado. Ahora la orden sale del cierre de ayer y se ejecuta solo si High/Low llega al precio; vende primero la de menor precio, respeta ganancia mínima y `limite_valor`. GUI y onboarding importan esta simulación (eran 3 copias).
- [x] **21/12/2026**: **Slots 3/4 usan la misma simulación que el Slot 5** (`calcular_slots_3_4.py` y `comparar_slots_rentabilidad.py` v2.0.0, GUI v2.14.0; el onboarding la hereda). Si los factores empatan, queda el más cercano a 1.0 (antes el Slot 4 se quedaba con 0.5). Los Slots 1/2 no se tocaron: su análisis de 12 meses ya parte del cierre anterior.
- [x] **21/12/2026**: **Fix desempate del Slot 5.** Sin ventas simuladas todos los ajustes de venta empatan y se guardaba -30% (el primero probado): 20 de 29 tickers del Slot 5 dec14 y los 11 saltos de extremo a extremo nov30→dec14. Ahora gana el ajuste más cercano a 0% (`calcular_slot_5.py` v1.1.0 y `Analisis_de_Acciones.py` v2.12.1). Pendiente aparte: el simulador da por ejecutadas todas las órdenes sin comprobar High/Low (al día siguiente se alcanza el precio en ~26% de las ventas y ~38% de las compras), lo que empuja hacia +30%.
- [x] **21/12/2026**: **El monitor intraday no inicia sin Slot 6 de hoy aprobado.** Sin análisis usaba 3% fijo de ganancia mínima y no aplicaba el límite dinámico (menos prudente). `motivo_sin_slot6()` en `estado_sync_ibkr.py`; `monitor_precios_intraday.py` v1.5.0 no arranca y muestra la causa (también al cambiar de día si quedó abierto); `watchdog_monitor.ps1` lo comprueba antes de iniciarlo.
- [x] **18/12/2026**: **Sin sync de IBKR no hay Slot 6 ni envío de órdenes.** El token Flex Real venció el 17/12 y el Slot 6 de IBKR-UK Real del 17 y 18/12 se generó y aprobó con posiciones del 16/12: `verificar_calidad_sync_ibkr` toleraba 2 días y solo avisaba. Nuevo `estado_sync_ibkr.py` (regla única, causa y solución); `sync_ibkr_flex.py` v1.11.0 registra cada intento en `data/estado_sync_ibkr_{real,paper}.json`, escribe el error antes del diálogo modal (que colgaba la tarea 10 min) y oculta el token; `Trading_Claude.py` v2.14.0 reintenta 1 vez y sale con código 9; `ejecutar_slot6_todas_plataformas.py`, `run_slot6_cmd.py` y `verificar_slot6.py` muestran la causa y siguen con las demás plataformas; `enviar_ordenes_ibkr.py` v1.6.0 y `mcp_trading_server.py` v1.1.0 bloquean el Slot 6. 7 tests nuevos (`TestEstadoSyncIBKR`).

---

## Tareas Completadas - Octubre 2026

- [x] **16/10/2026**: **Onboarding de SPCX** (sin parámetros desde su alta: el Slot 6 lo excluía y no podía proponer ventas de las 7 acciones en TYBA). Pasos 3-7 del onboarding (sin el paso 2: sus 87 días de precios ya estaban en el CSV, que quedó idéntico); historial corto (salida a bolsa 12-jun-2026). Parámetros S1-S5: compra −0.8% a −1.2%, venta +0.7% a +1.5%, gan.mín 2.3–3.0%, múltiples 5/2, **límite 5**. Sigue en TYBA Real e IBKR-UK Paper. En TYBA hay 7 acciones (> límite): solo ventas hasta bajar de 5. **Recalcular a mediados de diciembre 2026** (6 meses de historial).
- [x] **15-16/10/2026**: **TWS degradado, GUI y monitor** (`Recomendar_Compra_Venta.py`, `monitor_precios_intraday.py` v1.4.0, `watchdog_monitor.ps1`). (1) El envío de órdenes Paper se colgaba: `qualifyContracts` sin respuesta (TWS llevaba 3 días sin reiniciarse, no mostraba gráficas; actualización pendiente). Verificado en TWS: 0 órdenes llegaron (sin riesgo de duplicar). Reiniciar/actualizar TWS lo resolvió (consultas de contrato en 0.2-0.4 s). **Resuelto 16/10**: `enviar_ordenes_ibkr` v1.4.0 fija `ib.RequestTimeout = TIMEOUT_TWS_SEG` (15 s) y timeout de conexión; si TWS no responde corta el envío con aviso "TWS no responde" (órdenes enviadas antes del corte + qué hacer) y marca como error los contratos no reconocidos (conId=0). Probado: normal OK, timeout forzado corta en 0.004 s, símbolo inexistente → error. Nuevo `Cerrar_Envio_Ordenes.bat`: `taskkill` por IMAGENAME pythonw.exe + WINDOWTITLE "Enviar*" (verificado en solo lectura: no toca Trading FCP ni Actualizar precios). `Trading_Claude` v2.13.1: el commit del Slot 6 ya no usa `git add -u`; sube solo decisiones, sustentos, señales y precios (probado en repo aislado: un archivo de la GUI modificado queda fuera). (2) Aprobación del Slot 6 del 15/10 había quedado sin commitear tras la revisión automática; subida. (3) GUI Señales de Trading: filas con Opc.Compra = ESPERAR en negrita (tag `esperar_compra`; Treeview no admite formato por celda; se combina con el rojo de tendencia larga). Quedó incluida en el commit automático del Slot 6 del 16/10 (`git add -u` de Trading_Claude sube todo lo modificado). (4) Monitor: el aviso "SIN TWS" solo aparece si el corte dura ≥ `ALERTA_SIN_TWS_MIN_CORTE_MIN` (2 min); cortes breves quedan en el log (16/10 un corte de 26 s generó un popup). (5) Watchdog: al cierre también cierra las ventanas CMD "Monitor Intraday" (se acumulaban por `cmd /k`). Nota: `TZ=America/New_York date` en Git Bash devuelve UTC (diagnóstico erróneo de horarios el 05, 08 y 15/10); usar zoneinfo.
- [x] **10/10/2026**: **Búsqueda de tickers oscilantes + onboarding de COHR** (`Trading_Claude.py` v2.13.0). (1) Escaneo de S&P 500 + Nasdaq-100 (517 acciones, 28-sep→09-oct): 138 con |var| ≥5%, 80 con algún día ±5%. (2) Simulación fuera de muestra de GLW, COHR, BE, TER, ORCL (parámetros optimizados con datos hasta 09-abr, prueba 09-abr→09-oct con `simular_slot`): solo **COHR** superó a buy & hold (+19.6% en 6m, +43% anual vs +21%); GLW −15% y ORCL −27% (ciclo auge/desplome −50% en julio: el método compra cada baja, llega al límite arriba y queda atrapado sin stop-loss); BE ganó +19% pero B&H +75%. (3) Onboarding COHR (444 días de precios, Slots 1-5, **límite 5**), en `tickers_globales` y activado en **IBKR-UK Paper**. (4) **Fix límite por ticker**: `Trading_Claude` ignoraba `limite_valor` y usaba siempre 10; nuevo `obtener_limite_ticker()` (misma fuente que el monitor) como base del tope dinámico de Paper y del límite en las demás plataformas; `validar_recomendaciones_ibkr` ahora recorta la compra al tope de la decisión (antes 10 fijo → caso JNJ 05/10 cartera 3 + compra 3 con tope 5 ahora da compra 2). Todos los demás tickers tienen límite 10 → sin cambios para ellos; tests OK. (5) **Hallazgo**: el hook `check_slot6_trigger.py` (UserPromptSubmit) hace `git checkout -- data/auto_update_log.csv` en cada mensaje, incluidas notificaciones de tareas → borró las filas de COHR 2 s después del onboarding; re-agregadas conservando las líneas originales y commiteadas (6fc726c). Cambios locales al CSV deben commitearse en el mismo turno. **Fix del hook aplicado el 12/10**: antes del `git checkout` compara el CSV local con HEAD (módulo csv, ~0.3 s, solo si hay cambios): descarta si lo nuevo son días posteriores al último de cada ticker (descarga diaria normal); si hay tickers que HEAD no tiene o días históricos (relleno), NO descarta, respalda en `data/backups/auto_update_log_local_*.csv` y muestra aviso "PRECIOS LOCALES SIN COMMITEAR". Las correcciones de precio en días existentes siguen descartándose. Probado en repo aislado (5 casos + flujo completo).
- [x] **05/10/2026**: **Slot 6 en cero por `historial_operaciones.json` dañado + blindaje** (`Trading_Claude.py` v2.11.0, `revisar_y_aprobar_slot6.py` v1.3.0, `ejecutar_slot6_todas_plataformas.py` v1.3.0). El usuario vio todas las órdenes de IBKR-UK Paper en ESPERAR/0. **Causa**: los syncs Flex **Real y Paper arrancaron en el mismo segundo** (08:50:21, tareas atrasadas al despertar la PC) y **escribieron el archivo a la vez** (08:51:17) → 6 corrupciones en operaciones de ene–mar (claves partidas, comilla faltante, líneas duplicadas, compra META 05-03 sin tipo/precio), CRLF y JSON inválido; se commiteó así (`b076dc2`). `Trading_Claude.cargar_cartera` tragaba la excepción y devolvía `{}` → Slot 6 de las 4 plataformas con cartera=0 (IBKR: 11/11 "Capital insuficiente"; TYBA/TRII: compras sin límite y sin ventas) y **la revisión de Claude lo aprobó sin ajustes**. **Arreglo**: reconstruido desde la versión sana `0ab6573` + los 2 cambios legítimos del sync (ultimo_sync_real); validado (1281 ops, posiciones Paper = IBKR 9/9) — commit `fe3a6dc`. Slot 6 regenerado y revisado (12 ajustes: vetos de compras en sobrecompra con bono 10a ~5.3%, AAPL Paper sin venta, JNJ Paper compra limitada a 2 por límite) — commits `cac1022`, `a959672`. **Blindaje**: (1) `cargar_cartera` aborta con **exit 4** si no puede leer el historial; `ejecutar_slot6_todas_plataformas` corta todas las plataformas ante exit 4 (como el 3). (2) `revisar_y_aprobar_slot6`: `alerta_cartera` marca ⛔ si todos los tickers tienen cartera=0 y el análisis anterior tenía posiciones, o ≥50% con "Capital insuficiente"; `--aprobar` devuelve **5 (bloqueado)** salvo `--forzar`. Probado con los datos rotos reales: exit 4, 4/4 alertas, aprobación bloqueada; 0 alertas sobre los datos corregidos. **Resueltos el mismo día**: (a) **lock de escritura del historial** — `git_utils` v1.1.0 agrega `historial_lock()` (`.git/trading_historial_lock`, orden historial_lock → git_lock) y `escribir_json_atomico()` (.tmp + os.replace); `sync_ibkr_flex` v1.10.0 y `sync_ibkr_automatico` v1.5.0 hacen leer→escribir→commit bajo el lock. Prueba con 2 procesos × 200 ciclos: sin lock 398/400 escrituras perdidas por lectura de archivo a medio escribir; con lock 400/400. (b) **`cargar_cartera`** (`Trading_Claude.py` v2.11.1): ordena por fecha+hora, cuenta neto sin recortar a 0 por paso (las ventas en corto del 22/09 se ignoraban → Paper AAPL 2 vs real 0, META 3 vs 2) y conserva como lotes los N más caros (Menor Valor Primero, igual que el monitor). Resultado: las 4 plataformas = neto del historial; Paper = IBKR 10/10. Con el costo corregido se anularon ventas del 05/10 bajo la ganancia mínima: Paper META (+2.87% < 4%) y JNJ (+3.2% < 6%), TRII GOOGL (+2.6%) y TSLA (+1.9%). **Siguen pendientes**: (c) el sync Flex Paper no responde desde la sesión de Claude (cuelga en la solicitud); (d) ~~el watchdog del monitor no corrió el 05/10~~ **RESUELTO el mismo día**: el monitor arrancó a las 10:48 local (11:48 NY) porque la laptop estuvo **a batería de 08:49 a 10:48** (eventos Kernel-Power 105 AcOnline=false/true) y la tarea *Watchdog Monitor Intraday* tenía "no iniciar con batería" + "detener al pasar a batería"; *Monitor Precios Intraday* (8:35) fue rechazada (0x800710E0) por "detener al pasar a batería" y no tenía "iniciar si se perdió". Corregido en el Programador de tareas: Watchdog → inicia y sigue con batería; Monitor Precios Intraday → no se detiene con batería + `StartWhenAvailable`; Trigger_Slot6_NY → no se detiene con batería (estas dos requieren PowerShell de administrador, aplicado por el usuario). Nota: la batería bajó de 100% a 19% en 2 h con TWS + monitor; en horario de mercado conviene tener la laptop conectada. (f) **Lock extendido a los escritores manuales** (`git_utils` v1.2.0: `guardar_historial_seguro()` = historial_lock + `verificar_historial_legible()` + escritura atómica): GUI `guardar_historial_operaciones` (v3.16.2; el rescate de operaciones de sync `preservar_operaciones_de_sync` ahora corre dentro del lock), `enviar_ordenes_ibkr` (v1.3.0) y `automatizar_trading` (v1.2.0, 2 puntos). **Hallazgo grave corregido**: la GUI y `enviar_ordenes_ibkr` devolvían un historial VACÍO si no podían leer el archivo y al guardar lo pisaban → con el archivo dañado del 05/10, el botón "Sync Historial" habría **borrado todo el historial**; ahora se niegan a sobrescribir un archivo ilegible (`HistorialIlegibleError`). `DESCARGAR_DATA_AUTOMATICO.py` no se tocó: escribe en otra carpeta (ANALISIS EMPRESAS EN BOLSA NY/ACCIONES_INVESTING), no en el historial del trading. Probado con copias: archivo dañado → no se pisa (enviar_ordenes y GUI); op de sync agregada con la ventana abierta → preservada; lock tomado por otro proceso → espera y escribe. (e) ~~ventas enviables sin ganancia mínima en `accion=comprar`~~ **RESUELTO el mismo día** (`Trading_Claude.py` v2.12.0): `validar_reglas_negocio` evalúa la ganancia mínima (dinámica si aplica) para **cualquier** acción con `cantidad_venta>0` — `vender` → esperar (como antes), `comprar` → `cantidad_venta=0` y la compra sigue; también al reconvertir a `comprar` una venta bloqueada, y el recorte de ventas múltiples usa el mínimo dinámico en vez del 3% fijo; `cantidad_venta=0` si cartera=0. Reproducido sobre el borrador del 05/10: anula exactamente las 4 ventas corregidas a mano (Paper JNJ/META, TRII GOOGL/TSLA) y ninguna otra. 3 tests nuevos en `TestGananciaMinima` (`test_reglas_negocio.py` v1.1.0, 33 tests; el del caso JNJ falla con el código anterior).

## Tareas Completadas - Septiembre 2026

- [x] **27/09/2026**: **Diagnóstico y fixes del monitor intradía** (`monitor_precios_intraday.py` v1.3.0, `Recomendar_Compra_Venta.py` v3.16.1). El usuario cuestionó que el monitor (hecho para operar con margen >3%) rindiera tan poco. **Rendimiento real jul–sep** (32 órdenes del log cruzadas con fills IBKR, todas ejecutadas con slippage mínimo): 23 ventas, todas **+5.8% a +26.5%** sobre el lote (+$581); 7 de 8 compras terminaron en ganancia → **≈ +$700** (~13% de la ganancia de Paper en 3m). **Rinde bien por operación pero opera poco**, por: (1) mar–jun corrió **sin TWS** → 58 señales solo registradas (`ejecutado=false`); las 30 compras perdidas valdrían hoy +$2,263. (2) Tope `1 + hechas < max_*`: con tendencia > +30 `max_ventas=1` → nunca vendía escalonado (1 venta en 3m vs 128 días-ticker con máximo ≥ +3%); simétrico en compras con tendencia < −30. (3) El take-profit (lote ≥ +8%) se disparaba en la **apertura con el día plano** (14 de 23 ventas, día entre −0.2% y +1.7%) → liquidaba la posición a diario en tendencia alcista (acciones vendidas valen hoy +$224 más). **Fixes**: **A** — topes cuentan solo las escalonadas del monitor (`total = hechas`, compras y ventas) + bug: `ventas_hechas` no se incrementaba dentro del ciclo (vendía 4 con tope 2). **B** — TP exige además pico del día ≥ `ganancia_min + TAKE_PROFIT_PICO_EXTRA_PCT` (3% → +6%); las subidas normales las cubren las escalonadas. **C** — sin TWS en horario: popup de Windows (máx. 1/hora) + `data/alerta_monitor_sin_tws.json`, que la GUI muestra al abrir (`mostrar_alerta_monitor_sin_tws`); se desactiva sola al reconectar. Probado con mocks (ticker simulado, antes/después) + tests del proyecto OK. **Pendiente**: evaluar el efecto con datos reales (re-evaluación de Paper ~26/10).

- [x] **26/09/2026**: **Rentabilidad sobre capital + selector de ventana** (`Recomendar_Compra_Venta.py` v3.16.0, `calcular_rentabilidad_real.py` v1.1.1). Pregunta del usuario: ¿se cumple la meta de **60% anual**? La métrica existente (Rent% = ganancia / compras acumuladas, +4–7%) subestima porque el capital se recicla muchas veces → no es comparable con una meta anual. **Cambios**: (1) ventana "📈 Rentabilidad" suma columnas **Rent s/cap%** (ganancia / capital pico comprometido = máx(compras − ventas acum)) y **Anual%** (`(1+r)^(365/días) − 1`); (2) selector **Todo / Año / 6m / 3m** para esas dos columnas, **sin filtrar tickers**: la cartera previa a la ventana entra como compra sintética al último cierre anterior (`_serie_ventana`, reusa `_serie_diaria`). "Año" = año en curso desde 1-ene. (3) `calcular_rentabilidad_real.py` tenía la 1ª línea corrupta (`Sigo dudando Dmelo"""`) → corregida y agregada al repo (antes estaba untracked). **Resultados al 26-09** (anualizado Todo / 6m / 3m): IBKR Real +34.7% / +40.4% / **+106.4%**; IBKR Paper +31.3% / +49.2% / **+134.7%**; TYBA +19.3% / +18.1% / **+72.7%**; TRII +6.5% / +15.3% / **+77.0%** (TRII 3m explicado ~50% por NUGT en tenencia pasiva, +$904). SPY 3m ≈ +3%. **Conclusión**: la meta no se cumple en el acumulado del año (mayo/junio negativos), pero sí en los últimos 3 meses en todas las plataformas; es un solo trimestre y agosto pesa mucho → reconfirmar con octubre. Commit `8ff616a`. **Ampliación (mismo día)**: columnas **B&H Anual%** (canasta equiponderada de los mismos tickers en cartera/operados en la ventana, comprada al cierre previo al inicio) y **Exceso** (Anual% − B&H, en pp), también regidas por el selector. Resultado 3m: Paper +12.2 pp, IBKR Real +10.2 pp, TYBA −24.4 pp, TRII −25.5 pp; **Paper es la única que supera a B&H en todas las ventanas** (+5 a +12 pp). Análisis complementario: ~~el monitor intradía aportó ≈ +$4 frente al cierre del día~~ **(CORREGIDO 27/09: métrica equivocada; el monitor aportó ≈ +$700 en jul–sep, ver entrada 27/09)**. Parte de la ventaja de Paper viene también de los parámetros dinámicos (más capital/operaciones en META, PLTR, AAPL, MSFT).

- [x] **15/09/2026**: **Fix dedup por zona horaria + limpieza META Paper** (`sync_ibkr_flex.py` v1.9.1). El sync Paper marcó META IBKR=2 vs Historial=1: la venta de 1 META @656.7 del 14-09 quedó **duplicada** (misma operación capturada por `sync_flex` y `sync_ibkr`). El dedup por firma (v1.8.x) NO la cazó porque comparaba el campo **`hora`**, que las dos fuentes guardan en **zonas horarias distintas** (sync_flex en ET `09:30`, sync_ibkr en UTC `13:30`) → las veía a ~4h de diferencia (> tolerancia 300s) y las trataba como fills distintos. **Fix**: `_segundos()` ahora toma el timestamp del **`exec_id`** (HHMMSS en UTC, consistente entre fuentes; ambos exec eran `133000` vs `133010` = 10s), con fallback a `hora` si el exec_id no trae timestamp. Es también la causa de que MSFT 09-09 se hubiera escapado. Eliminado el duplicado `sync_ibkr` → los 10 tickers Paper cuadran. Tests OK (caso real de zona horaria + regresiones).
- [x] **14/09/2026**: **Fix de fondo del flujo de git — FASE 2 (migración del resto de puntos).** Migrados a `git_utils.commit_pull_push` (lock compartido + pull --rebase --autostash + reintento): `Recomendar_Compra_Venta.subir_estado_ibkr_a_github` (v3.15.0), `sync_ibkr_automatico.subir_a_github` (v1.4.0), y `Trading_Claude._push` (v2.10.0, con `git add -u`). El hook `check_slot6_trigger.py:git_pull` ahora hace el pull **bajo el lock** (timeout 30s, omite si no lo consigue; fallback al comportamiento previo si git_utils no importa). **Hallazgo (rule 11):** `sincronizar_desde_github`/`sincronizar_github_headless` (en Recomendar, DESCARGAR_DATA y automatizar_trading) hacen **solo `git fetch` + `git show`** (read-only, el merge es en Python) → NO causan rebases atascados ni pérdidas, así que NO necesitan lock; se dejaron sin tocar. `ejecutar_slot6_todas_plataformas` solo limpia merges atascados (no commitea/pushea) → sin cambios. Con esto, TODOS los puntos que commitean/pushean quedan serializados por el lock. Commiteado end-to-end con el propio `commit_pull_push`.
- [x] **11/09/2026**: **Fix de fondo del flujo de git — FASE 1 (lock compartido).** Causa raíz de las pérdidas recurrentes (venta TSLA 03‑09, compra GOOGL Real, ops TYBA 09‑09, feature "Todos" atrapada en autostash, error de push en `trigger_slot6_ny.ps1`): varios procesos tocaban git EN PARALELO → rebases atascados/reverts/autostash colgado. **Nuevo `git_utils.py` v1.0.0**: `git_lock(timeout)` (lock advisory por archivo `.git/trading_git_lock`, roba locks stale de procesos muertos) + `commit_pull_push(archivos, mensaje)` (bajo el lock: limpia rebase/merge colgado → add → commit → loop `pull --rebase --autostash` + push con **reintento** → devuelve ok=True SOLO si el push realmente entró). **Migrados 3 puntos** (los que más chocan a la mañana): `sync_ibkr_flex.git_commit_push` (v1.9.0), `Recomendar_Compra_Venta.commitear_historial_git` (v3.14.0, sigue en hilo para no congelar la GUI), y `trigger_slot6_ny.ps1` (lock + pull-before-push + reintento en PowerShell, mismo lock file que el Python). Tests OK: exclusión mutua entre hilos, robo de lock stale, y caso "nada para commitear". Falta la Fase 2 (migrar el resto de puntos de git) — ver Pendientes en CLAUDE.md.
- [x] **10/09/2026**: **Filtro "Todos" en Historial de Operaciones** (`Recomendar_Compra_Venta.py` v3.13.0). Nueva opción "Todos" en el combo Plataforma: agrega columna **Plataforma** a la tabla de cartera (desglose por plataforma+modo) y a la tabla de operaciones (mostrando **solo acciones en cartera**, ordenadas agrupadas por plataforma). Saldos FIFO calculados **por grupo** (una venta de una plataforma no consume compras de otra). "Capital y Posiciones" y "Resumen" se ocultan/blanquean con "Todos" (mezclar USD/GBP daría números erróneos). Validado: tenencias por grupo coinciden con el sync (IBKR-UK Paper 10/10, Real 3/3). Nota: durante el desarrollo, la feature sin commitear quedó atrapada en un autostash de un rebase colgado (otro caso del problema de git recurrente) — recuperada del autostash y commiteada.
- [x] **10/09/2026**: **Fix regresión del dedup: la firma no incluía plataforma+modo.** Al día siguiente de desplegar el dedup por firma (v1.8.0), el sync Real marcó un falso descuadre "GOOGL: IBKR=1, Historial=0". Causa: la firma de fill era `(ticker, tipo, cantidad, precio, día)` sin **plataforma/modo**, y como la lista de operaciones existentes mezcla Paper y Real, la compra de **GOOGL Real** se dedupeó por error contra la de **GOOGL Paper** del mismo día/precio (GOOGL se opera en ambas cuentas) → se omitió y se perdió. La duda del usuario ("¿por qué no salió en syncs anteriores?") fue la pista: el descuadre apareció exactamente el día después del deploy. **Fix** (`sync_ibkr_flex.py` v1.8.1): agregar `plataforma`+`modo` a la firma. 8 tests OK, incluido el nuevo caso "Real no se mezcla con Paper". Re-ejecutado el sync Real → recupera la compra de GOOGL Real y el descuadre desaparece.
- [x] **09/09/2026**: **Duplicado MSFT Paper + dedup del sync endurecido.** El sync Paper marcó MSFT IBKR=4 vs Historial=5: la compra de 1 MSFT @ $493.52 del 08-09 quedó registrada dos veces (`sync_ibkr` exec ...133012 y `sync_flex` exec ...133001, mismo fill con ~11s de diferencia) — 3ra vez del patrón (tras 31-ago). Eliminado el duplicado `sync_ibkr` (los 10 tickers Paper cuadran). **Fix de fondo**: `sync_ibkr_flex.py` v1.8.0 — extraído el dedup a `filtrar_operaciones_nuevas()` con un **3er nivel por FIRMA de fill** (ticker+tipo+cantidad+precio+día + tolerancia de tiempo de 300s), que caza el mismo fill capturado por dos fuentes (Flex vs TWS API) con `exec_id`/hora distintos y solo una con `ib_exec_id`. Es count-aware y **no colapsa fills múltiples legítimos** (si ambos traen `ib_exec_id` distinto, son fills reales distintos). 7 tests unitarios OK. Nota: `sync_ibkr_automatico.py` (TWS API) tiene un dedup similar solo-`exec_id`, pero como TWS solo captura fills del día en curso, el patrón siempre entra por el Flex; se deja como spot conocido.
- [x] **01/09/2026**: **Descuadre IBKR-UK Paper por duplicados del sync Flex.** Tras el sync del 08:05 la GUI marcó discrepancia (AMZN 4≠1, MSFT 1≠2, NVDA 10≠8, PLTR 3≠5). Causa: el Flex re-importó fills **ya registrados** porque el dedup compara `exec_id`/`ib_exec_id` y las copias viejas eran entradas **legacy** (`fuente:null`, sin `exec_id`) → no matcheaban y se duplicaban (en AMZN/AVGO el duplicado vino de `sync_ibkr` vs `sync_flex` con `exec_id` a 1s de diferencia). Eliminadas **12 entradas duplicadas** (conservando la copia con `exec_id`/`ib_exec_id` real); los 8 tickers Paper cuadran con IBKR. El sábado estaba bien porque los duplicados los inyectó el sync de ese día. Pendiente de fondo: endurecer el dedup de `sync_ibkr_flex.py` para matchear contra entradas sin `exec_id`.
- [x] **01/09/2026**: **Ticker `TESLA` legacy eliminado** de `Resultado_de_Analisis.json` (clave `Datos_TESLA_ENE25_NOV25`); el correcto es `TSLA` (con 2 períodos). No estaba referenciado en ningún archivo activo.
- [x] **04/09/2026**: **Venta TSLA IBKR-UK Real perdida por push rechazado + enredo de git concurrente.** El usuario vendió 2 TSLA @ $370 en IBKR-UK Real (09-03), pero no aparecía en el historial pese a que "el sync corrió ok". **Diagnóstico**: el sync Flex de las 07:58 (commit `cfc5d02`) **sí capturó la venta** (con `exec_id` real `TSLA_20260903133137_SLD_2`, TSLA 2→0) y mostró la ventana verde de éxito legítima, pero su **`git push` fue rechazado** (`! [rejected] main`), y como corrían la GUI y el CMD del Slot 6 tocando git en paralelo, se armaron **dos líneas divergentes** desde `bb896ce`: la remota (`552ef1d` → `007e1fb`: precios + Slot 6 09-04 + ventas TYBA manuales) y la local (`cfc5d02`…`37f3b4b`: syncs 09-04 + venta TSLA @370 + AVGO @350 TYBA). Ninguna tenía todo (diferían en **5 operaciones**). **Solución**: reset de `main` a `007e1fb` + merge manual de las 2 ops faltantes (TSLA @370, AVGO @350) + refresco de `ultimo_sync_real` (09-04, TSLA fuera); IBKR-UK Real cuadra con IBKR (TSLA=0); pusheado a `a80df59`. Sin pérdida de datos (reflog + backup). **Bug de fondo pendiente**: el sync loguea `[WARN] Git falló` ante push rechazado pero termina como "OK" y no reintenta; combinado con git concurrente de la GUI/CMD, se pierde el commit del sync.
- [x] **01/09/2026**: **Recálculo del análisis de 12m en lote + botón en la GUI.** Se aclaró que el botón "Calcular Slots 1/2" solo **pondera** el análisis ya guardado (por eso tarda <1s), y que `Resultado_de_Analisis.json` estaba sin regenerar desde el **22-jun** (períodos terminando en feb-26). **Nuevo script `recalcular_analisis_todos.py` v1.1.0**: para cada ticker arma los últimos 12 meses desde `auto_update_log.csv` (que tiene cobertura completa, no hacen falta CSVs nuevos) y corre el análisis completo (Completo/6m/3m × Rentab/Margen) reutilizando `extraer_ticker` + `analizar_ticker` + `guardar_en_resultado_json`; **paraleliza** entre tickers (~5h en serie → ~45 min). **Fix de escala ×100**: `guardar_en_resultado_json` multiplicaba `promedio_min/max` ×100 (valores absurdos ~343); se pre-divide ÷100 para dejarlos en escala real (un dígito). Esto **arregló de paso 7 tickers en vivo** que estaban a escala ×100 (OXY, QQQM, PPLT, IGLN.L, JNJ, NUGT, NDAQ). **Nuevo botón "Recalcular Analisis 12m"** en la ventana Parámetros Activos (`Analisis_de_Acciones.py`): confirma, abre ventana de progreso en vivo (subprocess con `-u`, no congela la GUI) y al terminar avisa para apretar "Calcular Slots 1/2". Verificado end-to-end: 23 tickers regenerados (`SEP25_AGO26`), estructura/escala/rango OK, Slot 1/2 con `origen=ponderado_SEP25_AGO26` (vig 01-09 → 01-12).

---

## Procedimiento Slot 3 y Slot 4 (Detallado)

### Propósito

| Slot | Nombre | Horizonte | Descripción |
|------|--------|-----------|-------------|
| **Slot 3** | CLAUDE-largo | 5-7 días | Parámetros más amplios para capturar movimientos mayores |
| **Slot 4** | CLAUDE-corto | 2-3 días | Parámetros más ajustados para operaciones rápidas |

### Paso 1: Comparar Slot 1 vs Slot 2

Para cada ticker, simular los últimos 2 meses con los parámetros de Slot 1 y Slot 2, y determinar cuál genera mayor rentabilidad.

**Script**: `comparar_slots_rentabilidad.py`

```bash
python comparar_slots_rentabilidad.py --meses 2
```

**Resultado**: Archivo `data/comparacion_slots.json` con el mejor slot por ticker.

### Paso 2: Optimizar Factor por Ticker

Para cada ticker y su mejor slot (del paso 1), probar diferentes factores de ajuste y encontrar el que maximiza la rentabilidad. Si empatan, queda el más cercano a 1.0.

**Simulación** (pasos 1 y 2): la misma del Slot 5, con órdenes sobre el cierre real anterior que se ejecutan solo si el High/Low del día llega al precio.

**Límites de factores:**

| Slot | Factor Mínimo | Factor Máximo | Paso |
|------|---------------|---------------|------|
| **Slot 3 (largo)** | 1.0 | 1.5 | 0.1 |
| **Slot 4 (corto)** | 0.5 | 1.0 | 0.1 |

**Script**: `calcular_slots_3_4.py`

```bash
python calcular_slots_3_4.py           # Solo mostrar resultados
python calcular_slots_3_4.py --guardar # Guardar en parametros_activos.json
```

### Cómo se Aplica el Factor

```python
compra_pct_nuevo = compra_pct_base * factor
venta_pct_nuevo = venta_pct_base * factor

# Ganancia mínima ajustada según dirección
if factor > 1.0:  # Largo plazo - más ganancia
    ajuste = (factor - 1.0) * 1.5
    ganancia_min = min(gan_base + ajuste, 3.5)
else:  # Corto plazo - menos ganancia
    ajuste = (1.0 - factor) * 1.5
    ganancia_min = max(gan_base - ajuste, 1.5)
```

**Ejemplo**: Si Slot 2 tiene `compra_pct=-2%` y `venta_pct=3%`:
- Factor 1.5 → `compra_pct=-3%`, `venta_pct=4.5%` (más amplio)
- Factor 0.7 → `compra_pct=-1.4%`, `venta_pct=2.1%` (más ajustado)

### Ejecución desde GUI (Recomendado)

1. Abrir `Analisis_de_Acciones.py`
2. Ir a **"Parámetros Activos"**
3. Clic en botón **"Calcular Slot 3/4"** (naranja)
4. Ver tabla de resultados
5. Clic en **"Guardar Slot 3 y 4"** para confirmar

### Ejemplo de Resultados

| Ticker | Base | Rent Base | Factor S3 | Rent S3 | Factor S4 | Rent S4 |
|--------|------|-----------|-----------|---------|-----------|---------|
| AAPL | S2 | 3.05% | 1.2 | 3.38% | 0.5 | 3.15% |
| META | S2 | 8.36% | 1.4 | 10.11% | 1.0 | 8.36% |
| NVDA | S2 | -0.11% | 1.1 | 0.04% | 0.7 | 1.01% |

### Archivos Generados

| Archivo | Contenido |
|---------|-----------|
| `data/comparacion_slots.json` | Mejor slot (1 o 2) por ticker |
| `data/parametros_activos.json` | Parámetros de Slot 3 y 4 (si se guarda) |

### Campos Guardados por Ticker

```json
{
  "ticker_symbol": "AAPL",
  "origen": "Slot2",
  "factor_aplicado": 1.2,
  "compra_pct": -2.4,
  "venta_pct": 3.6,
  "ganancia_min_pct": 3.0,
  "compra_multiple": 2,
  "venta_multiple": 1,
  "fecha_inicio": "2026-03-01",
  "fecha_fin": "2026-04-30"
}
```

### Frecuencia de Recálculo

- **Cada 2 meses** o cuando se actualicen Slot 1 y 2
- Usar datos de los **últimos 2 meses** para la simulación

---

## Procedimiento Slot 5 (Detallado)

### Propósito

| Parámetro | Valor |
|-----------|-------|
| **Vigencia** | 15 días calendario |
| **Recálculo** | Cada 15 días |
| **Data análisis** | Últimos 30 días calendario |
| **Base** | Mejor de Slots 1-4 por ticker |
| **Ajuste** | ±30% en compra_pct y venta_pct |

### Procedimiento por Ticker

1. **Determinar mejor slot base**: Simular Slots 1, 2, 3 y 4 con datos de 30 días, elegir el de mayor rentabilidad
   - **Simulación**: cada día la orden se calcula con el cierre real del día anterior. Compra si el Low llega al precio; vende si el High llega al precio (nunca bajo la ganancia mínima), primero la acción de menor precio. No vende el mismo día que compra.
2. **Optimizar ajuste**: Probar combinaciones de ajuste (-30% a +30%, paso 5%) en compra_pct y venta_pct
3. **Guardar mejor combinación**: El ajuste que maximiza rentabilidad; si empatan, el más cercano a 0%

### Script CLI

```bash
python calcular_slot_5.py              # Solo mostrar resultados
python calcular_slot_5.py --guardar    # Guardar en parametros_activos.json
```

### Ejecución desde GUI (Recomendado)

1. Abrir `Analisis_de_Acciones.py`
2. Ir a **"Parámetros Activos"**
3. Clic en botón **"Calcular Slot 5"** (azul)
4. Ver tabla de resultados
5. Clic en **"Guardar Slot 5"** para confirmar

### Campos Guardados por Ticker

```json
{
  "ticker_symbol": "AMZN",
  "origen": "Slot3 hasta ±30%",
  "slot_base": "3",
  "ajuste_compra": 30,
  "ajuste_venta": -30,
  "compra_pct": -3.25,
  "venta_pct": 2.80,
  "ganancia_min_pct": 3.0,
  "fecha_inicio": "2026-03-01",
  "fecha_fin": "2026-03-15"
}
```

### Calendario de Recálculos Slot 5

| Vigencia | Recálculo |
|----------|-----------|
| 01-Mar a 15-Mar-2026 | 01-Mar-2026 |
| 16-Mar a 31-Mar-2026 | 16-Mar-2026 |
| 01-Abr a 15-Abr-2026 | 01-Abr-2026 |

---

## Procedimiento Onboarding Nuevos Tickers (Detallado)

Al agregar un nuevo ticker desde la GUI ("Actualizar precios de acciones" → "Agregar Ticker"), se ofrece ejecutar un proceso completo de onboarding:

### Pasos del Proceso

| # | Paso | Descripción |
|---|------|-------------|
| 1 | Descargar de yfinance | Datos desde 01-01-2025 hasta hoy |
| 2 | Agregar al CSV | Añade datos a `auto_update_log.csv` |
| 3 | Extraer CSV 12m | Crea archivo temporal con datos de 12 meses |
| 4 | Análisis completo | Ejecuta análisis Completo, 6m, 3m |
| 5 | Calcular Slot 1/2 | Genera parámetros ponderados |
| 6 | Calcular Slot 3/4 | Calcula derivados con factor óptimo |
| 7 | Calcular Slot 5 | Optimiza con ajuste ±30% |

### Características

- **No congela la interfaz**: Ejecuta en hilo separado (threading)
- **Tiempo estimado**: ~9 minutos (probado con KMI)
- **Progreso visible**: Muestra estado en label de status con porcentaje
- **Confirmación opcional**: El usuario puede elegir solo agregar el ticker sin onboarding
- **Ticker se agrega solo si tiene éxito**: Si falla el onboarding, el ticker NO se agrega a la lista
- **Reutiliza scripts existentes**: Usa `extraer_ticker_csv.py` y `analizar_ticker_headless.py`

### Ejecución Manual

```bash
python onboarding_nuevo_ticker.py TICKER
python onboarding_nuevo_ticker.py AAPL
```

### Archivos Modificados

| Archivo | Cambio |
|---------|--------|
| `data/auto_update_log.csv` | Nuevos precios del ticker |
| `data/parametros_activos.json` | Parámetros en Slots 1-5 |
| `data/tickers_descarga.json` | Ticker agregado a la plataforma |
| `data/Resultado_de_Analisis.json` | Resultados de optimización |
| `DATA/{TICKER}/Datos_{TICKER}_*.csv` | CSV de 12 meses para análisis |

### Notas Técnicas

- El script importa funciones de `extraer_ticker_csv.py` para generar CSVs con columnas correctas (tildes: Último, Máximo, Mínimo)
- Las fechas se convierten a string antes de guardar en JSON para evitar errores de serialización
- Si el archivo `Resultado_de_Analisis.json` se corrompe, se puede reparar eliminando la entrada incompleta

---

## Tarea Programada Windows - Sync IBKR (16:30)

Para crear la tarea en Windows Task Scheduler:

1. Buscar **"Task Scheduler"** en Windows
2. Clic en **"Create Basic Task..."**
3. Nombre: `Sync_IBKR_Automatico` → Next
4. Trigger: **Weekly** → Next
5. Hora: **16:30**, marcar **Mon, Tue, Wed, Thu, Fri** → Next
6. Action: **Start a program** → Next
7. Program: `python`
8. Arguments: `C:\Users\favio\Desktop\TRADING\sync_ibkr_automatico.py`
9. Next → Finish

**Nota:** El script valida la hora de NY antes de sincronizar. Si no son las 16:30 NY, pregunta si desea continuar.

**Recuperación**: Si el entorno virtual falla, ejecutar `reparar_entorno.bat`

---

## Configuración IBKR (Detallada)

**Estado**: Cuenta activa (Cash, UK)

| Config | Valor |
|--------|-------|
| Cuenta Paper | DUO261454 (puerto 7497) |
| Cuenta Real | Puerto 7496 |
| Órdenes | GTC (90 días) o DAY |
| API | ib_insync |

**Flujo**: Generar señales → TWS → Órdenes GTC → IBKR ejecuta automáticamente

---

*Archivo actualizado el 12-03-2026*
