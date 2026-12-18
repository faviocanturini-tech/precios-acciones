#!/usr/bin/env python3
"""
Lanzador del analisis Slot 6 en CMD.

Separa las dos capas para que un fallo de Claude NO impida el analisis mecanico:
  PASO 1 - Analisis MECANICO (Python puro): ejecutar_slot6_todas_plataformas.py
           Genera el borrador de decisiones. NO necesita sesion de Claude.
  PASO 2 - REVISION de Claude (Paso B): claude -p --solo-revision
           Revisa, veta y estampa el sello. Necesita sesion OAuth de Claude.

Si la auth de Claude falla, el borrador mecanico igual queda generado y el
mensaje final lo dice con claridad (en vez de mentir con "completado").

(02/12/2026) No arranca desde las 11:00 NY (fuera de horario). Si termina OK,
feriado o fuera de horario, la ventana CMD se cierra sola a los 15 min; con
error queda abierta para leerlo.

Uso:
    python run_slot6_cmd.py                 # flujo completo (mecanico + revision)
    python run_slot6_cmd.py --solo-revision # solo revision (el mecanico ya corrio)
"""
import subprocess
import sys
import time
import threading
import shutil as _shutil
from pathlib import Path

BASE_DIR   = Path(__file__).parent
LOG_CLAUDE = BASE_DIR / "data" / "tmp_paper.log"
ALERTA_REAUTH = BASE_DIR / "data" / "alerta_reauth_slot6.json"  # alerta persistente para la GUI


def escribir_alerta_reauth():
    """Deja una alerta persistente (la GUI la muestra al abrir) cuando la revision
    del Slot 6 no se pudo completar por falta de reautenticacion. Util para la
    corrida DESATENDIDA de las 8 AM, donde nadie ve el CMD."""
    import json
    from datetime import datetime
    try:
        ALERTA_REAUTH.write_text(json.dumps({
            "hay_alerta": True,
            "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "mensaje": ("La revision del Slot 6 NO se completo: el token OAuth de Claude "
                        "estaba vencido. Reautentica con 'claude auth login' y volve a "
                        "correr el Slot 6 (o run_slot6_cmd.py --solo-revision)."),
        }, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        pass


def limpiar_alerta_reauth():
    """Limpia la alerta de reautenticacion cuando la revision SI se completo."""
    import json
    try:
        if ALERTA_REAUTH.exists():
            ALERTA_REAUTH.write_text(json.dumps({"hay_alerta": False}, ensure_ascii=False),
                                     encoding="utf-8")
    except OSError:
        pass


def _to_win(p):
    """Convierte /c/Users/... -> C:\\Users\\... (rutas MSYS2/Git Bash en Windows)."""
    if p and len(p) > 2 and p[0] == '/' and p[2] == '/':
        return p[1].upper() + ':' + p[2:].replace('/', '\\')
    return p


_py = _shutil.which('python') or _shutil.which('python3')
PYTHON = _to_win(_py) if _py else _to_win(sys.executable.strip('"').strip("'"))

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def mostrar_progreso(stop_event, etiqueta="Trabajando"):
    frames = ['|', '/', '-', '\\']
    inicio = time.time()
    i = 0
    while not stop_event.is_set():
        elapsed = int(time.time() - inicio)
        mins, secs = divmod(elapsed, 60)
        print(f"\r  {frames[i % 4]}  {etiqueta}...  {mins:02d}:{secs:02d} transcurridos   ",
              end="", flush=True)
        i += 1
        time.sleep(0.5)
    print("\r" + " " * 60 + "\r", end="", flush=True)  # limpiar la linea del spinner


def claude_autenticado():
    """Verifica el token OAuth de la CLI de Claude via 'claude auth status'.

    Devuelve:
      True  -> sesion valida (token OAuth vigente)
      False -> token vencido / sin sesion (hay que reautenticar)
      None  -> no se pudo verificar (claude no esta en PATH, timeout, salida ambigua)
    """
    try:
        r = subprocess.run(["claude", "auth", "status"], cwd=BASE_DIR,
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None

    salida = (r.stdout or "") + "\n" + (r.stderr or "")
    low = salida.lower().replace(" ", "")

    # Senales explicitas de token vencido / sin sesion
    if any(s in low for s in ('"loggedin":false', "notloggedin", "notauthenticated",
                              "sessionexpired", "oauthsessionexpired",
                              "couldnotberefreshed", "pleaserun/login",
                              "failedtoauthenticate", "invalidapikey")):
        return False

    # Senal explicita de sesion valida
    if '"loggedin":true' in low:
        return True

    # Intento de parseo JSON como respaldo
    import json as _json
    try:
        return bool(_json.loads(r.stdout).get("loggedIn"))
    except (ValueError, TypeError, AttributeError):
        return None


def imprimir_aviso_reauth():
    """Aviso claro CON instrucciones para reautenticar la sesion de Claude.

    El proceso NO termina: queda esperando la autenticacion y continua solo.
    """
    print()
    print("  " + "#" * 60)
    print("  ##  SE NECESITA REAUTENTICAR CLAUDE                        ##")
    print("  " + "#" * 60)
    print("  El token OAuth de Claude expiro. La REVISION del Slot 6 no puede")
    print("  correr sin el (el analisis mecanico ya se genero).")
    print()
    imprimir_pasos_login()
    print()
    print("  >> NO cierres esta ventana. Apenas te autentiques, el proceso")
    print("     DETECTA la sesion y CONTINUA SOLO con la revision (espera 10 min). <<")
    print("  " + "#" * 60)


def _ruta_claude():
    """Ruta del ejecutable de Claude, para el caso 'claude no se reconoce como comando'."""
    return _shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude.exe")


def abrir_login_automatico():
    """(17/11/2026) Abre SOLO una ventana CMD nueva que ejecuta 'claude auth login'
    (que a su vez abre el navegador), y emite un pitido para llamar la atencion.
    Antes habia que abrir el CMD y escribir el comando a mano, y si el usuario no
    veia el aviso a tiempo se agotaban los 10 min de espera.
    Devuelve True si pudo abrir la ventana."""
    ruta = _ruta_claude()
    try:
        # Linea de comando como STRING: con lista, Python escapa las comillas como \"
        # y cmd.exe no las entiende. cmd /k "..." quita solo las comillas externas.
        subprocess.Popen(
            f'cmd /k "title Claude - Autenticacion Slot 6 & echo Autorizando Claude '
            f'para el Slot 6. Completa el login en el NAVEGADOR y luego cerra esta '
            f'ventana. & echo. & "{ruta}" auth login"',
            cwd=BASE_DIR, creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
    except OSError as e:
        print(f"  [!] No se pudo abrir la ventana de login automaticamente: {e}")
        return False
    try:
        import winsound
        for _ in range(3):
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            time.sleep(0.4)
    except Exception:
        pass
    print("  >> Se abrio AUTOMATICAMENTE una ventana con 'claude auth login'.")
    print("     Solo completa el login en el NAVEGADOR (clic en 'Autorizar').")
    return True


def imprimir_pasos_login():
    """Instrucciones paso a paso para reautenticar (antes solo decia 'claude auth login')."""
    print("  COMO AUTENTICARTE (paso a paso):")
    print("    1. Abri OTRA terminal SIN cerrar esta:")
    print("       tecla Windows -> escribi  cmd  -> Enter.")
    print("    2. En esa terminal escribi y da Enter:")
    print("          claude auth login")
    print("       Si dice 'claude no se reconoce como comando', usa la ruta completa:")
    print(f"          \"{_ruta_claude()}\" auth login")
    print("    3. Se abre el NAVEGADOR: inicia sesion con tu cuenta de Claude (si la")
    print("       pide) y hace clic en 'Autorizar'. Si no se abre solo, copia el enlace")
    print("       que muestra la terminal y pegalo en el navegador.")
    print("    4. La terminal confirma el login. Para verificar:  claude auth status")


def esperar_reautenticacion(timeout_seg=600, intervalo=5):
    """Tras detectar el token vencido, ESPERA (polling) a que la sesion de
    Claude quede valida para continuar la revision automaticamente, sin que el
    usuario tenga que ejecutar ningun comando extra.

    Devuelve True si se autentico dentro del tiempo, False si se agoto el tiempo.
    """
    imprimir_aviso_reauth()
    print()
    abrir_login_automatico()
    print()
    print(f"  Esperando autenticacion (hasta {timeout_seg // 60} min)... "
          f"el proceso continuara solo al detectarla.")
    inicio = time.time()
    while time.time() - inicio < timeout_seg:
        if claude_autenticado() is True:
            print("\r" + " " * 64 + "\r", end="", flush=True)
            print("  [OK] Sesion de Claude detectada. Continuando con la revision automaticamente...")
            print()
            return True
        elapsed = int(time.time() - inicio)
        m, s = divmod(elapsed, 60)
        print(f"\r  esperando 'claude auth login'...  {m:02d}:{s:02d} transcurridos   ",
              end="", flush=True)
        time.sleep(intervalo)
    print("\r" + " " * 64 + "\r", end="", flush=True)
    print("  Tiempo de espera agotado sin autenticacion.")
    return False


SOLO_REVISION = "--solo-revision" in sys.argv

# ============================================================================
# CIERRE AUTOMATICO DE LA VENTANA CMD (02/12/2026)
# ============================================================================
MINUTOS_CIERRE = 15


def _procesos_windows():
    """{pid: (ppid, nombre_exe_minusculas)} via Toolhelp32 (sin dependencias)."""
    import ctypes
    from ctypes import wintypes

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD),
                    ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t),
                    ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                    ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", ctypes.c_wchar * 260)]

    k32 = ctypes.windll.kernel32
    k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    snap = k32.CreateToolhelp32Snapshot(0x00000002, 0)  # TH32CS_SNAPPROCESS
    if snap in (None, wintypes.HANDLE(-1).value):
        return {}
    procs = {}
    try:
        e = PROCESSENTRY32W()
        e.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        ok = k32.Process32FirstW(snap, ctypes.byref(e))
        while ok:
            procs[e.th32ProcessID] = (e.th32ParentProcessID, e.szExeFile.lower())
            ok = k32.Process32NextW(snap, ctypes.byref(e))
    finally:
        k32.CloseHandle(snap)
    return procs


def _pid_ventana_cmd():
    """PID del cmd.exe que hospeda este script, o None.
    Sube por los padres SOLO mientras sean python*.exe (el python del .venv es un
    lanzador que crea otro python). El primer padre que no es python TIENE que ser
    cmd.exe; si es otra cosa (bash de Claude Code, un IDE...) no se cierra nada."""
    import os
    try:
        procs = _procesos_windows()
        pid = os.getpid()
        for _ in range(5):
            ppid = procs.get(pid, (None, ""))[0]
            if not ppid or ppid not in procs:
                return None
            nombre = procs[ppid][1]
            if nombre == "cmd.exe":
                return ppid
            if not nombre.startswith("python"):
                return None
            pid = ppid
    except Exception:
        return None
    return None


def programar_cierre_ventana(minutos=MINUTOS_CIERRE):
    """Programa (en un proceso oculto e independiente) el cierre de ESTA ventana
    CMD dentro de 'minutos'. No bloquea: este script termina enseguida (evita el
    rechazo de instancias solapadas, error 4320)."""
    from datetime import datetime, timedelta
    pid_cmd = _pid_ventana_cmd()
    print("=" * 60)
    if pid_cmd is None:
        print("  Esta ventana queda abierta (no se detecto la consola CMD); cerrala cuando quieras.")
        print("=" * 60)
        return
    seg = int(minutos * 60)
    hora = (datetime.now() + timedelta(minutes=minutos)).strftime("%H:%M")
    # ping como espera: 'timeout' falla sin consola. El filtro IMAGENAME evita matar
    # otro proceso si el PID se reutilizo (p.ej. si cerraste la ventana antes).
    orden = (f'cmd /c "ping -n {seg + 1} 127.0.0.1 >nul & '
             f'taskkill /F /T /PID {pid_cmd} /FI "IMAGENAME eq cmd.exe" >nul 2>&1"')
    try:
        subprocess.Popen(orden, cwd=BASE_DIR, close_fds=True,
                         creationflags=0x00000200 | 0x08000000)
        # CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW. NO usar DETACHED_PROCESS:
        # anula CREATE_NO_WINDOW y 'ping' abre su propia consola visible.
        print(f"  Esta ventana se cerrara automaticamente a las {hora} (en {minutos} min).")
    except OSError as e:
        print(f"  Esta ventana queda abierta (no se pudo programar el cierre: {e}).")
    print("=" * 60)

# ============================================================================
# PASO 2: REVISION Y APROBACION DE CLAUDE (necesita sesion OAuth)
# ============================================================================
PROMPT_REVISION = (
    "El analisis MECANICO del Slot 6 de HOY ya fue generado. Solo falta TU revision "
    "y aprobacion (Paso B). NO vuelvas a correr ejecutar_slot6_todas_plataformas.py "
    "ni Trading_Claude.py. Pasos: "
    "1) python revisar_y_aprobar_slot6.py --revisar y evalua cada decision marcada "
    "aplicando los Pasos 0/2.1/2.5 (vetar compras en maximos/sobrecompra que no correspondan, "
    "sin sobre-vetar dips legitimos). "
    "2) Prepara un archivo de ajustes JSON y ejecuta "
    "python revisar_y_aprobar_slot6.py --aprobar --modelo claude-opus-4-8 --ajustes <archivo>. "
    "3) Verifica con python revisar_y_aprobar_slot6.py --estado. "
    "NO termines hasta que revision_claude.aprobado=true en TODAS las plataformas generadas hoy. "
    "Si falta IBKR-UK por no estar sincronizado, es un bloqueo intencional: NO lo generes ni lo "
    "corrijas, aprueba solo las plataformas que si tienen analisis de hoy."
)

def _correr_revision_claude():
    """Ejecuta la revision de Claude (claude -p) UNA vez.
    Devuelve (ok, auth_fallo). auth_fallo=True si el fallo fue por token vencido."""
    stop_event = threading.Event()
    hilo = threading.Thread(target=mostrar_progreso,
                            args=(stop_event, "Revisando con Claude"), daemon=True)
    hilo.start()
    with open(LOG_CLAUDE, 'w', encoding='utf-8', errors='replace') as log:
        r2 = subprocess.run(
            ["claude", "-p", PROMPT_REVISION, "--dangerously-skip-permissions"],
            cwd=BASE_DIR, stdout=log, stderr=log
        )
    stop_event.set()
    hilo.join(timeout=2)

    ok = (r2.returncode == 0)
    auth_fallo = False
    if not ok:
        # Escanear el log SOLO tras un fallo, para detectar si fue por autenticacion.
        # Se agrego "oauth access token has expired" (el error real del 2026-08-21)
        # y "401", que es la senal server-side de token vencido.
        try:
            logtxt = LOG_CLAUDE.read_text(encoding='utf-8', errors='replace').lower()
            auth_fallo = any(s in logtxt for s in (
                "failed to authenticate", "oauth session expired",
                "oauth access token has expired", "token has expired",
                "could not be refreshed", "not authenticated",
                "please run /login", "invalid api key", "error: 401", "401 oauth",
            ))
        except OSError:
            pass
    return ok, auth_fallo



def main():
    """Flujo del Slot 6. Solo corre al ejecutar el script, NO al importarlo
    (08/10/2026: un import para reusar limpiar_alerta_reauth relanzó el Slot 6)."""
    print("=" * 60)
    print("  SLOT 6 - ANALISIS DIARIO")
    print("=" * 60)
    print()

    # Corte por horario (02/12/2026): ningun analisis empieza desde las 11:00 NY.
    # Aplica tambien a --solo-revision. Regla unica en ejecutar_slot6_todas_plataformas.
    from ejecutar_slot6_todas_plataformas import fuera_de_horario_slot6, imprimir_fuera_de_horario
    fuera, hora_ny = fuera_de_horario_slot6()
    if fuera:
        imprimir_fuera_de_horario(hora_ny)
        print()
        print("=" * 70)
        print("  ESTADO: FUERA DE HORARIO - ANALISIS NO EJECUTADO")
        print("=" * 70)
        print()
        programar_cierre_ventana()
        return

    # ============================================================================
    # PASO 1: ANALISIS MECANICO (Python puro, NO necesita Claude)
    # ============================================================================
    mecanico_ok = True
    data_desactualizada = False
    if not SOLO_REVISION:
        print("  [1/2] Generando analisis mecanico (script, sin Claude)...")
        print("  " + "-" * 56)
        r1 = subprocess.run(
            [PYTHON, "ejecutar_slot6_todas_plataformas.py", "--force"],
            cwd=BASE_DIR
        )
        if r1.returncode == 6:  # feriado NYSE: no hay nada que revisar ni aprobar
            print("  " + "-" * 56)
            print("  [1/2] FERIADO NYSE: mercado cerrado. Slot 6 omitido (sin revision de Claude).")
            print()
            programar_cierre_ventana()
            return
        if r1.returncode == 8:  # cruzo las 11:00 NY justo al arrancar el mecanico
            print("  " + "-" * 56)
            print("  [1/2] FUERA DE HORARIO: Slot 6 no ejecutado (sin revision de Claude).")
            print()
            programar_cierre_ventana()
            return
        # 9 = alguna cuenta de IBKR sin sincronizar: el resto si se genero y se revisa.
        mecanico_ok = (r1.returncode in (0, 9))
        data_desactualizada = (r1.returncode == 3)  # DATA DE PRECIOS DESACTUALIZADA
        print("  " + "-" * 56)
        if r1.returncode == 9:
            print("  [1/2] Analisis mecanico PARCIAL: IBKR sin sincronizar (ver causa arriba).")
        elif mecanico_ok:
            print("  [1/2] Analisis mecanico OK (borrador generado).")
        elif data_desactualizada:
            print("  [1/2] CANCELADO: DATA DE PRECIOS DESACTUALIZADA (ver aviso arriba).")
        else:
            print(f"  [1/2] ERROR: el analisis mecanico fallo (codigo {r1.returncode}).")
        print()
    else:
        print("  [1/2] Analisis mecanico ya generado por quien invoca (omitido).")
        print()

    claude_ok = False
    auth_fallo = False
    if SOLO_REVISION or mecanico_ok:
        print("  [2/2] Revision y aprobacion de Claude (Paso B)...")
        print("  (Esto tarda entre 2 y 5 minutos normalmente)")

        # Pre-chequeo rapido: si 'claude auth status' YA dice vencido, esperar antes de
        # gastar un intento. OJO: 'claude auth status' NO detecta un token expirado
        # server-side (reporta loggedIn:true igual) -> por eso el loro de reintento de
        # abajo tambien captura el 401 que aparece DURANTE la corrida (bug 2026-08-21).
        if claude_autenticado() is False:
            print("  [2/2] Token OAuth vencido (pre-chequeo). Esperando reautenticacion...")
            esperar_reautenticacion()

        MAX_INTENTOS_AUTH = 3
        for intento in range(1, MAX_INTENTOS_AUTH + 1):
            if intento > 1:
                print(f"  [2/2] Token renovado. Reintentando la revision (intento {intento}/{MAX_INTENTOS_AUTH})...")
            claude_ok, auth_fallo = _correr_revision_claude()
            if claude_ok:
                break
            if auth_fallo:
                # El token vencio ANTES o DURANTE la revision. No rendirse: esperar la
                # reautenticacion (polling hasta 10 min) y reintentar automaticamente.
                print("  [2/2] La revision fallo por AUTENTICACION (token OAuth vencido).")
                if esperar_reautenticacion():
                    continue   # reautenticado -> reintentar la revision
                else:
                    break      # se agoto la espera -> rendirse (se avisa abajo)
            else:
                break          # fallo NO relacionado a auth -> no reintentar

        print("  [2/2] " + ("Revision de Claude OK." if claude_ok
                            else "La revision de Claude NO se completo."))
        if claude_ok:
            limpiar_alerta_reauth()
        elif auth_fallo:
            imprimir_aviso_reauth()
            escribir_alerta_reauth()   # alerta persistente para la GUI (corrida desatendida)
        print()
    else:
        print("  [2/2] Omitido: el analisis mecanico fallo, no hay nada que revisar.")
        print()

    # ============================================================================
    # RESULTADOS (verificar_slot6.py muestra decisiones + estado del sello)
    # ============================================================================
    print("=" * 60)
    print("  RESULTADOS DEL ANALISIS")
    print("=" * 60)
    print()

    subprocess.run([PYTHON, "verificar_slot6.py"], cwd=BASE_DIR)

    # ============================================================================
    # ESTADO FINAL HONESTO (que hacer segun lo que realmente paso)
    # ============================================================================
    print()
    print("=" * 70)
    hubo_error = True  # solo el estado OK cierra la ventana sola
    from estado_sync_ibkr import ibkr_bloqueados_hoy, texto_bloqueo
    bloqueados = ibkr_bloqueados_hoy()
    for r in bloqueados:
        print(texto_bloqueo(r))
    if bloqueados:
        print("  Cuando el sync funcione, repetir el Slot 6 antes de las 11:00 NY.")
        print("=" * 70)
    if not SOLO_REVISION and data_desactualizada:
        print("  ESTADO: CANCELADO - DATA DE PRECIOS DESACTUALIZADA")
        print("  No se generaron decisiones (no se corrio sobre datos viejos).")
        print("  Revisa la conexion a internet / descarga de precios y reintenta.")
    elif not SOLO_REVISION and not mecanico_ok:
        print("  ESTADO: ERROR - EL ANALISIS MECANICO FALLO")
        print("  No se generaron decisiones. Revisa el error de arriba y reintenta.")
    elif auth_fallo:
        print("  ESTADO: BORRADOR GENERADO, PERO SIN REVISION DE CLAUDE")
        print("  Se agoto la espera de reautenticacion (10 min). Para completarlo:")
        print()
        imprimir_pasos_login()
        print("    5. Ya autenticado, en ESA MISMA terminal retoma SOLO la revision")
        print("       (el borrador mecanico ya esta generado, no hace falta repetirlo):")
        print(f"          cd /d {BASE_DIR}")
        print("          python run_slot6_cmd.py --solo-revision")
    elif not claude_ok and (SOLO_REVISION or mecanico_ok):
        print("  ESTADO: BORRADOR GENERADO, PERO LA REVISION DE CLAUDE FALLO")
        print(f"  Revisa el detalle en: data\\{LOG_CLAUDE.name}")
        print("  Luego reintenta:  python run_slot6_cmd.py --solo-revision")
    elif bloqueados:
        cuentas = ", ".join(f"IBKR-UK {r['modo']}" for r in bloqueados)
        print(f"  ESTADO: INCOMPLETO - SIN ANALISIS PARA {cuentas} (NO SINCRONIZADO)")
        print("  Las demas plataformas tienen revision y sello de Claude.")
    else:
        print("  ESTADO: OK - ANALISIS CON REVISION Y SELLO DE CLAUDE")
        hubo_error = False
    print("=" * 70)

    print()
    if hubo_error:
        # Con error la ventana queda abierta para poder leer que paso.
        print("=" * 60)
        print("  Esta ventana queda abierta para que revises el error; cerrala cuando quieras.")
        print("=" * 60)
    else:
        programar_cierre_ventana()
    # NOTA: no usar input()/pause aqui. El lanzador abre la consola con 'cmd /k',
    # que mantiene la ventana abierta por si solo. Bloquear con input() dejaria el
    # proceso vivo y provocaba el rechazo de instancias solapadas (error 4320).


if __name__ == "__main__":
    main()
