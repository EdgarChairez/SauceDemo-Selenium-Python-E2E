from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
# Agregamos 'validar_catalogo_completo' a las importaciones
from functions import login_saucedemo, validar_catalogo_completo, agregar, quitar, desde_descripcion, ver_carrito, quitar_en_carrito, salir_del_carrito, ir_checkout, registrar_checkout, overview, cancelar_compra, comprar, volver, salir

# Variables
user='standard_user'
password='secret_sauce'
first_name = 'Edgar'
last_name = 'Chairez'
codigo_postal = '80400'

# Configuración de Options
options = Options()
options.add_experimental_option("detach", True)
prefs = {
    "credentials_enable_service": False,
    "profile.password_manager_enabled": False,
    "profile.password_manager_leak_detection": False
}
options.add_experimental_option("prefs", prefs)

# Inicio del Driver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
driver.get("https://www.saucedemo.com/")
driver.maximize_window()

# 1. Login
login_saucedemo(driver, user, password)

# 2. VALIDAR TODOS LOS PRODUCTOS PRIMERO
print('\n--- PASO 1: VALIDACION DE PRODUCTOS ---')
validar_catalogo_completo(driver)

# 3. AGREGAR AL CARRITO
print('--- PASO 2: AGREGAR AL CARRITO ---')
agregar(driver)

# 4. QUITAR DEL CARRITO
print('\n--- PASO 3: QUITAR DEL CARRITO ---')
quitar(driver)

# 5. AGREGAR DESDE LA DESCRIPCIÓN
print('\n--- PASO 4: AGREGAR DESDE LA DESCRIPCIÓN ---')
desde_descripcion(driver)

# 6. Abrir carrito
print('\n--- PASO 5: VER CARRITO ---')
ver_carrito(driver)

# 7. QUITAR DEL CARRITO
print('\n--- PASO 6: SALIR DEL CARRITO ---')
salir_del_carrito(driver)

# 8. Abrir carrito
print('\n--- PASO 7: VER CARRITO ---')
ver_carrito(driver)

# 9. Checkout
print('\n--- PASO 8: IR A CHECKOUT ---')
ir_checkout(driver)

# 10. Insertar datos
print('\n--- PASO 9: AGREGAR INFORMACIÓN ---')
registrar_checkout(driver, first_name, last_name, codigo_postal)

# 11. Overview
print('\n--- PASO 10: IR A OVERVIEW ---')
overview(driver)

# 12. Cancelar compra
print('\n--- PASO 11: CANCELAR ---')
cancelar_compra(driver)

# 13. Cancelar compra
print('\n--- PASO 12: REALIZAR COMPRA ---')
comprar(driver, first_name, last_name, codigo_postal)

# 14. Cancelar compra
print('\n--- PASO 13: VOLVER AL INICIO ---')
volver(driver)

# 15. Cancelar compra
print('\n--- PASO 14: LOGOUT ---')
salir(driver)