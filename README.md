# SauceDemo E2E Test Automation Framework 🚀

Este proyecto es una suite de pruebas automatizadas de extremo a extremo (End-to-End) diseñada para la plataforma de e-commerce **SauceDemo**. Construida de forma robusta e inteligente utilizando **Python** y **Selenium WebDriver**.

## 🧠 Características del Framework

- **Diseño Modular / Estructural:** Separación limpia de datos de prueba (`datos.json`), funciones operativas de Selenium (`functions.py`) y el flujo de los casos de prueba (`main.py`).
- **Resiliencia ante Errores Críticos:** Uso estratégico de bloques `try-except` combinados con llamadas fulminantes al sistema operativo (`os._exit(0)`) para detener de manera segura la suite si ocurren fallos de autenticación o elementos bloqueantes en la interfaz.
- **Validación Avanzada de Catálogo:** Mecanismo de normalización de cadenas (`.lower()`) que realiza una auditoría asíncrona comparando los precios de la interfaz versus una base de datos externa en formato JSON, absorbiendo con éxito las trampas tipográficas intencionales del sitio.
- **Auditoría Matemática Financiera:** El script realiza la suma independiente de los productos añadidos, calcula el impuesto proporcional del negocio (Tax 8%) y valida el cuadre perfecto de la factura general en pantalla.
- **Validaciones de Flujo Alternativo:** Pruebas rigurosas que recorren la adición y remoción dinámica de artículos desde diferentes pantallas, validando en tiempo real que el contador del carrito (`badge`) reaccione o desaparezca del DOM en consecuencia.

## 🛠️ Tecnologías y Herramientas
- **Lenguaje:** Python 3.x
- **Framework de Automatización:** Selenium WebDriver
- **Administrador de Drivers:** WebDriver Manager para Chrome
- **Buenas Prácticas:** Estándar de código limpio (PEP 8)

## 💻 Cómo Ejecutar el Proyecto
1. Clona este repositorio: `git clone https://github.com/TU_USUARIO/TU_REPOSITORIO.git`
2. Instala las dependencias necesarias:
   ```bash
   pip install selenium webdriver-manager
