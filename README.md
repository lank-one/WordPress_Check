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

