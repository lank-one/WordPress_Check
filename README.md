# WordPress_Check: Reconocimiento de WordPress en Profundidad 

WordPress_Check es una herramienta automatizada en Python diseñada para entornos de Pentesting y CTFs. Permite insertar grandes listados de dominios en formato CSV y realizar un escaneo multihilo en profundidad para identificar instalaciones de WordPress, combinando técnicas de detección pasiva y activa.

## Características Principales

* **Reconocimiento en Profundidad (Dual Check):**
  * *Capa 1 (Rápida):* Peticiones HTTP directas (`requests`) analizando el código fuente en busca de rutas por defecto de WordPress (`wp-content`, `wp-includes`).
  * *Capa 2 (Profunda):* Integración automatizada con `wpscan` por debajo para evadir falsos negativos donde las rutas comunes han sido ofuscadas, utilizando User-Agents aleatorios y evitando actualizaciones automáticas de DB para ganar velocidad.
* **Multithreading:** Implementación de un *Thread Pool* personalizable (10-20+ hilos) para escanear cientos de dominios en segundos.
* **Interfaz Visual:** Barra de progreso dinámica integrada (`tqdm`) y salida formateada con códigos de color ANSI para monitorizar hits y timeouts en tiempo real.
* **Lectura Dinámica de CSV:** Permite al usuario indicar la columna exacta (A, B, C...) de donde extraer los dominios, saltándose automáticamente las cabeceras.
* **Exportación Multi-formato:** Soporta volcado de resultados a:
  * TXT (Lista simple).
  * CSV (Formato tabular).
  * JSON (Estructura optimizada para importación directa a bases de datos).

## Requisitos y Dependencias

El script requiere **Python 3** y las siguientes herramientas/librerías.

1. Instalar dependencias de Python:
```bash
pip install requests tqdm
```

2. Instalar WPScan (Necesario para la Capa 2 de escaneo):
* **En Kali Linux:**
```bash
sudo apt install wpscan
```
* **En otros sistemas (Ruby):**
```bash
gem install wpscan
```

## Uso

Ejecuta el script desde tu terminal. No requiere privilegios de administrador por defecto, a menos que tu instalación local de WPScan así lo requiera.

```bash
python3 WordPress_Checkv1.py
```

**Flujo de Ejecución:**
1. **Opción 1:** Introduce la ruta de tu archivo CSV y la letra de la columna que contiene los dominios/IPs.
2. **Opción 2:** Indica el número de hilos simultáneos (se recomiendan 10) e inicia el escaneo.
3. **Opción 3:** Exporta los resultados positivos en el formato deseado.

## Aviso Legal / Disclaimer

Este script ha sido desarrollado con fines estrictamente educativos y para su uso en entornos autorizados de auditoría de seguridad y plataformas CTF. El uso de esta herramienta contra infraestructuras sin el consentimiento explícito de los propietarios es ilegal. El autor no se hace responsable del mal uso de la herramienta.
