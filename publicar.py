import random
import sys
import time
import webbrowser
from pathlib import Path

import pyautogui

pyautogui.FAILSAFE = False

# Configuración
ARCHIVO_URL = Path(__file__).parent / "1publicacion.txt"
ARCHIVO_GRUPOS = Path(__file__).parent / "1grupos2.txt"
MIN_MINUTOS = 30  # 0.5 horas
MAX_MINUTOS = 90  # 1.5 horas

_cola_grupos: list[str] = []


def leer_url(ruta: Path) -> str:
    """Lee la primera URL no vacía del archivo indicado."""
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {ruta}")
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        url = linea.strip()
        if url:
            return url
    raise ValueError(f"El archivo {ruta} está vacío.")


def obtener_grupo_aleatorio(ruta: Path) -> str:
    """Devuelve una línea aleatoria de 1grupos2.txt sin repetir hasta completar la lista."""
    global _cola_grupos
    if not _cola_grupos:
        if not ruta.exists():
            raise FileNotFoundError(f"No se encontró el archivo: {ruta}")
        lineas = [l.strip() for l in ruta.read_text(encoding="utf-8").splitlines() if l.strip()]
        if not lineas:
            raise ValueError(f"El archivo {ruta} está vacío.")
        random.shuffle(lineas)
        _cola_grupos = lineas
    return _cola_grupos.pop()


def mover_mouse_al_centro():
    """Mueve el cursor al centro de la pantalla."""
    ancho, alto = pyautogui.size()
    pyautogui.moveTo(ancho // 2, alto // 2, duration=0.3)


def scroll_desde_centro(veces: int, cantidad_por_scroll: int = -400, pausa: float | None = None):
    """Mueve el mouse al centro y realiza scroll hacia abajo N veces."""
    mover_mouse_al_centro()
    for _ in range(veces):
        pyautogui.scroll(cantidad_por_scroll)
        time.sleep(pausa if pausa is not None else random.uniform(0.6, 1.2))


def presionar_shift_tab_y_enter(veces: int, espera: float = 2.0, pausa_tab: float = 0.05):
    """Presiona Shift+Tab N veces con la pausa indicada y luego Enter."""
    for _ in range(veces):
        pyautogui.hotkey("shift", "tab")
        time.sleep(pausa_tab)
    pyautogui.press("enter")
    time.sleep(espera)


def presionar_tab_y_enter(veces: int, espera: float = 2.0):
    """Presiona Tab N veces con una pausa de 0.5s entre cada tab y luego Enter."""
    for _ in range(veces):
        pyautogui.press("tab")
        time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(espera)


def cerrar_navegador():
    """Cierra la ventana activa del navegador (Alt+F4 en Windows)."""
    pyautogui.hotkey("alt", "f4")
    time.sleep(1)


def ejecutar_ciclo():
    """Ejecuta un ciclo completo usando el navegador predeterminado y teclado."""
    url = leer_url(ARCHIVO_URL)
    print(f"\nAbriendo navegador predeterminado en: {url}")
    webbrowser.open(url, new=1)
    time.sleep(10)

    # 1. Desde el centro de la pantalla hacer scroll 4 veces hacia abajo
    print("Haciendo scroll 4 veces desde el centro...")
    scroll_desde_centro(4)

    # 2. Clic botón compartir: shift + 9 veces tab
    print("Seleccionando 'Compartir' (Shift + 9 Tab)...")
    presionar_shift_tab_y_enter(9, espera=10.0, pausa_tab=0.5)

    # 3. Clic en grupo: shift + 6 veces tab
    print("Seleccionando 'Grupo' (Shift + 6 Tab)...")
    presionar_shift_tab_y_enter(6, espera=10.0, pausa_tab=0.5)

    # 4. 2 veces tab, escribir grupo aleatorio de 1grupos2.txt, pausa 1s, 1 tab + enter, pausa 10s
    for _ in range(2):
        pyautogui.press("tab")
        time.sleep(0.5)

    grupo = obtener_grupo_aleatorio(ARCHIVO_GRUPOS)
    print(f"Escribiendo grupo: {grupo}")
    pyautogui.write(grupo, interval=0.05)
    time.sleep(1.0)

    pyautogui.press("tab")
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(10.0)

    # 5. Clic publicar: shift + 5 veces tab
    print("Seleccionando 'Publicar' (Shift + 5 Tab)...")
    presionar_shift_tab_y_enter(5, espera=30.0, pausa_tab=0.5)

    # 6. Cerrar navegador
    print("Cerrando navegador...")
    cerrar_navegador()
    print("Ciclo completado.")


def contador_regresivo(segundos_totales: int):
    """Muestra un contador regresivo en consola hasta el próximo ciclo."""
    restante = segundos_totales
    while restante > 0:
        horas, rem = divmod(restante, 3600)
        minutos, segundos = divmod(rem, 60)
        sys.stdout.write(f"\rPróximo ciclo en: {horas:02d}:{minutos:02d}:{segundos:02d} ")
        sys.stdout.flush()
        time.sleep(1)
        restante -= 1
    print("\r¡Iniciando nuevo ciclo!                     ")


def main():
    print("Iniciando automatización. Presiona Ctrl+C para detener.")
    while True:
        try:
            ejecutar_ciclo()
        except Exception as e:
            print(f"\nError durante el ciclo: {e}")

        espera_minutos = random.uniform(MIN_MINUTOS, MAX_MINUTOS)
        espera_segundos = int(espera_minutos * 60)
        print(f"Esperando {espera_minutos:.1f} minutos ({espera_segundos} segundos)...")
        contador_regresivo(espera_segundos)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrograma detenido por el usuario.")
