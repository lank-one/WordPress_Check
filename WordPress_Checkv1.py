import sys
import csv
import requests
import urllib3
import subprocess
import shutil
import concurrent.futures
import json

# Intentamos importar tqdm, si no está, avisamos amablemente
try:
    from tqdm import tqdm
except ImportError:
    print("\n[-] Error: La librería 'tqdm' no está instalada.")
    print("[-] Instálala ejecutando en tu terminal: pip install tqdm")
    sys.exit(1)

# ==========================================
# DEFINICIÓN DE COLORES ANSI
# ==========================================
class Color:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    CYAN = '\033[96m'
    RESET = '\033[0m'

# Configuraciones iniciales
csv.field_size_limit(2147483647)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def read_file(filename, col_index):
    domains = []
    try:
        with open(filename, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            next(reader, None)

            for row in reader:
                if len(row) > col_index and row[col_index].strip():
                    domains.append(row[col_index].strip())

        print(f"{Color.CYAN}\n[+] Archivo '{filename}' cargado. Se leyeron {len(domains)} dominios.{Color.RESET}")
        return domains

    except FileNotFoundError:
        print(f"{Color.RED}\n[-] Error: El archivo '{filename}' no se encuentra en la ruta indicada.{Color.RESET}")
        return []
    except Exception as e:
        print(f"{Color.RED}\n[-] Ocurrió un error al leer el archivo: {e}{Color.RESET}")
        return []

def worker_scan(domain, wpscan_instalado):
    """Función independiente para cada hilo. Retorna los logs y el resultado."""
    url = f"http://{domain}" if not domain.startswith(('http://', 'https://')) else domain
    es_wp = False
    mensajes_log = [f"\n[*] Analizando {url}..."]

    try:
        response = requests.get(url, timeout=3, verify=False)

        if "wp-content" in response.text or "wp-includes" in response.text:
            mensajes_log.append(f"  {Color.GREEN}[+] Detectado por Requests (Patrones básicos){Color.RESET}")
            es_wp = True

        if wpscan_instalado:
            try:
                resultado_wpscan = subprocess.run(
                    ["wpscan", "--url", url, "--no-update", "--random-user-agent"],
                    capture_output=True,
                    text=True,
                    timeout=45
                )
                if "Scan Aborted" not in resultado_wpscan.stdout and "WordPress version" in resultado_wpscan.stdout:
                    mensajes_log.append(f"  {Color.GREEN}[+] Detectado y confirmado por WPScan{Color.RESET}")
                    es_wp = True
            except subprocess.TimeoutExpired:
                mensajes_log.append(f"  {Color.YELLOW}[!] WPScan tardó demasiado y se omitió.{Color.RESET}")
            except Exception as e:
                mensajes_log.append(f"  {Color.RED}[!] Error en WPScan: {e}{Color.RESET}")

        if es_wp:
            mensajes_log.append(f"{Color.GREEN}[!] -> ¡{url} usa WordPress!{Color.RESET}")
        else:
            mensajes_log.append(f"{Color.RED}[-] -> No es WordPress: {url}{Color.RESET}")

    except requests.exceptions.Timeout:
        mensajes_log.append(f"{Color.YELLOW}[!] Timeout: {url} ha tardado demasiado en responder.{Color.RESET}")
    except requests.exceptions.ConnectionError:
        mensajes_log.append(f"{Color.YELLOW}[!] Error de conexión: No se pudo alcanzar {url}.{Color.RESET}")
    except requests.exceptions.RequestException as e:
        mensajes_log.append(f"{Color.RED}[!] Error inesperado con {url}: {e}{Color.RESET}")

    return domain, mensajes_log, es_wp

def main():
    loaded_domains = []
    dominios_con_wp = []

    print(f"{Color.CYAN}\n[*] Comprobando dependencias del sistema...{Color.RESET}")
    wpscan_instalado = shutil.which("wpscan") is not None
    if not wpscan_instalado:
        print(f"{Color.YELLOW}[-] Aviso: 'wpscan' no está instalado en este sistema.")
        print(f"[-] El escaneo cruzado en la Opción 2 fallará si no lo instalas.{Color.RESET}")
    else:
        print(f"{Color.GREEN}[+] 'wpscan' detectado correctamente.{Color.RESET}")

    while True:
        print("\n" + "="*40)
        print("    COMPROBACIÓN DE WORDPRESS EN DOMINIOS")
        print("="*40)
        print("1. Indicar archivo CSV a leer")
        print("2. Comprobación de WordPress en listado (Multihilo)")
        print("3. Exportación de resultados")
        print("0. Salir")
        print("="*40)

        opcion = input("Seleccionar una opción: ")

        if opcion == '1':
            filepath = input("Introduce la ruta del archivo (ej. export.csv): ")
            col_letra = input("Introduce la letra de la columna a leer (ej. A, B, C): ").strip().upper()

            if len(col_letra) == 1 and 'A' <= col_letra <= 'Z':
                col_index = ord(col_letra) - 65
                loaded_domains = read_file(filepath, col_index)
            else:
                print(f"{Color.RED}\n[-] Letra de columna no válida. Debes usar una sola letra de la A a la Z.{Color.RESET}")

        elif opcion == '2':
            if not loaded_domains:
                print(f"{Color.YELLOW}\n[-] ¡Aviso! Primero hay que cargar un archivo usando la Opción 1.{Color.RESET}")
            else:
                try:
                    num_hilos = int(input(f"{Color.CYAN}¿Cuántos hilos (threads) quieres usar? (Recomendado: 10-20): {Color.RESET}"))
                except ValueError:
                    print(f"{Color.RED}Valor no válido. Se usarán 10 hilos por defecto.{Color.RESET}")
                    num_hilos = 10

                print(f"{Color.CYAN}\n[*] Iniciando análisis de {len(loaded_domains)} dominios...{Color.RESET}\n")
                dominios_con_wp.clear()

                # ==========================================
                # MULTIHILO CON BARRA DE PROGRESO (TQDM)
                # ==========================================
                with concurrent.futures.ThreadPoolExecutor(max_workers=num_hilos) as executor:
                    futuros = [executor.submit(worker_scan, domain, wpscan_instalado) for domain in loaded_domains]

                    for futuro in tqdm(concurrent.futures.as_completed(futuros), total=len(futuros), desc="Progreso", unit="dom"):
                        domain, logs, es_wp = futuro.result()

                        if es_wp:
                            dominios_con_wp.append(domain)

                        for msg in logs:
                            tqdm.write(msg)

                print(f"{Color.CYAN}\n[+] Análisis finalizado. Se encontraron {len(dominios_con_wp)} sitios con WordPress.{Color.RESET}")

        elif opcion == '3':
            if not dominios_con_wp:
                print(f"{Color.YELLOW}\n[-] No hay dominios con WordPress identificados para exportar. Ejecuta la Opción 2 primero.{Color.RESET}")
            else:
                print(f"\n{Color.CYAN}Selecciona el formato de exportación:{Color.RESET}")
                print("1. TXT (Lista simple)")
                print("2. JSON (Nativo para MongoDB)")
                print("3. CSV (Formato tabular)")
                formato = input("Elige una opción (1-3): ")

                try:
                    if formato == '1':
                        filename_out = "wp_targets.txt"
                        with open(filename_out, 'w', encoding='utf-8') as f:
                            for target in dominios_con_wp:
                                f.write(f"{target}\n")
                                
                    elif formato == '2':
                        filename_out = "wp_targets.json"
                        # Estructura BSON/JSON óptima para MongoDB
                        data_to_export = [{"domain": target, "cms": "WordPress"} for target in dominios_con_wp]
                        with open(filename_out, 'w', encoding='utf-8') as f:
                            json.dump(data_to_export, f, indent=4)
                            
                    elif formato == '3':
                        filename_out = "wp_targets.csv"
                        with open(filename_out, 'w', encoding='utf-8', newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow(["domain", "cms"]) # Cabeceras
                            for target in dominios_con_wp:
                                writer.writerow([target, "WordPress"])
                                
                    else:
                        print(f"{Color.RED}\n[-] Opción no válida. Cancelando exportación.{Color.RESET}")
                        continue

                    print(f"{Color.GREEN}\n[+] Se han exportado {len(dominios_con_wp)} dominios al archivo '{filename_out}'.{Color.RESET}")
                    
                    # Ayuda visual para el comando de importación
                    if formato == '2':
                        print(f"{Color.CYAN}[i] Comando recomendado para importar a MongoDB:{Color.RESET}")
                        print(f"    mongoimport --db <nombre_db> --collection <nombre_coleccion> --file {filename_out} --jsonArray")
                    elif formato == '3':
                        print(f"{Color.CYAN}[i] Comando recomendado para importar a MongoDB:{Color.RESET}")
                        print(f"    mongoimport --db <nombre_db> --collection <nombre_coleccion> --type csv --headerline --file {filename_out}")

                except Exception as e:
                    print(f"{Color.RED}\n[-] Error al exportar el archivo: {e}{Color.RESET}")

        elif opcion == '0':
            print(f"{Color.CYAN}\n[*] Saliendo... {Color.RESET}")
            sys.exit(0)

        else:
            print(f"{Color.RED}\n[-] Opción no válida. Por favor, selecciona 1, 2, 3 o 0.{Color.RESET}")

if __name__ == "__main__":
    main()
