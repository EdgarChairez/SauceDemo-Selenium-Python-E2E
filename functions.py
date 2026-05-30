from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json 
import logging
from datetime import datetime

# Imprimir con print y fecha
def print_con_fecha(mensaje):
    """Imprime un mensaje en consola anteponiendo la fecha y hora actuales"""
    ahora = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"{ahora} - {mensaje}")
    
# Configuración de registros básica 
logging.basicConfig(level=logging.INFO, format='%(asctime)s - [%(levelname)s] - %(message)s')

def login_saucedemo(driver, user, password):
    """Realiza el login en la página"""
    driver.find_element(By.ID, "user-name").send_keys(user)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()
    
    wait = WebDriverWait(driver, 5)
    try:
        # Intentamos buscar el elemento en el HTML
        elemento = driver.find_element(By.XPATH, '//*[@id="login_button_container"]/div/form/div[3]')
        aux = driver.find_element(By.XPATH, '//*[@id="login_button_container"]/div/form/div[3]/h3')
        mensaje = aux.text
        
        # SI LO ENCUENTRA: Entra aquí, mandamos un error en log y detenemos el script
        logging.error(f"❌ ERRROR AL INICAR SESIÓN")
        print_con_fecha(mensaje)
        
        # Cerramos el navegador para detener todo de inmediato
        driver.quit()
        
        # Lanzamos un SystemExit para detener la ejecución de Python por completo
        import os
        os._exit(0)
        
    except:
        # SI NO LO ENCUENTRA: Selenium salta directamente aquí.
        # Esto significa que la pantalla está limpia y el flujo puede continuar.
        logging.info("✅ INICIA SESIÓN")
        return True

def cargar_productos_esperados(nombre_archivo="datos.json"):
    """Lee el archivo JSON de los productos y lo convierte en un diccionario {Nombre: Precio}"""
    try:
        with open(nombre_archivo, 'r', encoding='utf-8') as archivo:
            lista_productos = json.load(archivo)
        
        # Lo transformamos a un diccionario plano para buscar precios fácilmente
        return {item["producto"]: item["precio"] for item in lista_productos}
    except FileNotFoundError:
        logging.error(f"❌ No se encontró el archivo {nombre_archivo}. Las validaciones detalladas se omitirán.")
        return {}

def validar_catalogo_completo(driver):
    """Escanea la pantalla principal y valida el 100% de los productos contra el JSON sin agregarlos"""
    logging.info("--- INICIANDO VALIDACIÓN MASIVA DEL CATÁLOGO ---")
    
    # Cargamos el JSON de referencia
    productos_json = cargar_productos_esperados("datos.json")

    # Mapeamos los XPATHs de los nombres y precios de los 6 productos
    productos_a_validar = [
        {"xpath": '//*[@id="item_4_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[1]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_0_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[2]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_1_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[3]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_5_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[4]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_2_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[5]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_3_title_link"]/div', "precio_xpath": '//*[@id="inventory_container"]/div/div[6]/div[2]/div[2]/div'}
    ]

    for prod in productos_a_validar:
        nombre = driver.find_element(By.XPATH, prod["xpath"]).text
        precio_texto = driver.find_element(By.XPATH, prod["precio_xpath"]).text
        
        # Ejecutamos la doble validación que creamos antes
        validar_precio_producto(nombre, precio_texto, productos_json)
        
    logging.info("--- FINALIZÓ LA VALIDACIÓN MASIVA DEL CATÁLOGO ---\n")

def validar_precio_producto(nombre_web, precio_web_texto, productos_esperados):
    """Realiza la doble validación blindada contra desajustes de mayúsculas/minúsculas de la web"""
    # -----------------------------------------------------------------
    # VALIDACIÓN 1: Estructural (Asegurar que el precio sea un número válido)
    # -----------------------------------------------------------------
    try:
        # Quitamos el '$' e intentamos la conversión a decimal (float)
        precio_ui = float(precio_web_texto.replace("$", ""))
    except ValueError:
        logging.error(f"❌ FALLA ESTRUCTURAL: El precio de '{nombre_web}' es '{precio_web_texto}' y no es un número válido.")
        return False 

    # -----------------------------------------------------------------
    # VALIDACIÓN 2: Negocio (Normalización a minúsculas con .lower())
    # -----------------------------------------------------------------
    nombre_web_minuscula = nombre_web.lower()
    productos_json_minuscula = {prod.lower(): precio for prod, precio in productos_esperados.items()}

    if nombre_web_minuscula in productos_json_minuscula:
        precio_json = productos_json_minuscula[nombre_web_minuscula]
        if precio_ui == precio_json:
            logging.info(f"✅ VALIDACIÓN EXITOSA: '{nombre_web}' tiene el precio correcto de ${precio_ui}")
            return True
        else:
            logging.error(f"❌ FALLA DE PRECIO: Para '{nombre_web}', la web muestra ${precio_ui} pero el JSON dice ${precio_json}")
            return False
    else:
        logging.warning(f"⚠️ FALLA DE NOMBRE: El producto '{nombre_web}' tiene un nombre incorrecto o no está en el JSON.")
        return False

def obtener_valor_carrito(driver, accion, nombre):
    """Captura el número del badge del carrito y lo devuelve como int"""
    try:
        badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge")
        cantidad = int(badge.text)
        
        if cantidad == 1:
            print_con_fecha(f"Se {accion} el producto {nombre} al carrito, tienes {cantidad} producto en el carrito.")
        else:
            print_con_fecha(f"Se {accion} el producto {nombre} al carrito, tienes {cantidad} productos en el carrito.")
        return cantidad
    except:
        print_con_fecha("El carrito está vacío.")
        return 0

def agregar(driver):
    """Busca, valida y agrega productos al carrito reduciendo la duplicidad de código"""
    accion = 'agrego'
    
    # Mapeamos los XPATHs de los títulos y los IDs de los botones para procesarlos en un bucle
    productos_a_procesar = [
        {"xpath": '//*[@id="item_4_title_link"]/div', "btn_id": 'add-to-cart-sauce-labs-backpack', "precio_xpath": '//*[@id="inventory_container"]/div/div[1]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_0_title_link"]/div', "btn_id": 'add-to-cart-sauce-labs-bike-light', "precio_xpath": '//*[@id="inventory_container"]/div/div[2]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_1_title_link"]/div', "btn_id": 'add-to-cart-sauce-labs-bolt-t-shirt', "precio_xpath": '//*[@id="inventory_container"]/div/div[3]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_5_title_link"]/div', "btn_id": 'add-to-cart-sauce-labs-fleece-jacket', "precio_xpath": '//*[@id="inventory_container"]/div/div[4]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_2_title_link"]/div', "btn_id": 'add-to-cart-sauce-labs-onesie', "precio_xpath": '//*[@id="inventory_container"]/div/div[5]/div[2]/div[2]/div'},
        {"xpath": '//*[@id="item_3_title_link"]/div', "btn_id": 'add-to-cart-test.allthethings()-t-shirt-(red)', "precio_xpath": '//*[@id="inventory_container"]/div/div[6]/div[2]/div[2]/div'}
    ]

    for prod in productos_a_procesar:
        nombre = driver.find_element(By.XPATH, prod["xpath"]).text
        
        # Da clic en agregar al carrito
        driver.find_element(By.ID, prod["btn_id"]).click()
        
        # Imprime la cantidad actual en el carrito
        obtener_valor_carrito(driver, accion, nombre)

def quitar(driver):
    """Quita productos del carrito"""
    accion = 'quito'
    # Obtener nombre
    aux = driver.find_element(By.XPATH, '//*[@id="item_4_title_link"]/div')
    nombre = aux.text
    # Quitar
    driver.find_element(By.ID, 'remove-sauce-labs-backpack').click()
    # Se imprime la cantidad en el carrito
    obtener_valor_carrito(driver, accion, nombre)

def ir_a_pagina(driver, titulo, url):
    wait = WebDriverWait(driver, 5)
    try:
        # Esperamos a que el elemento del título de la tienda esté visible en pantalla
        titulo_pagina_principal = wait.until(
            EC.visibility_of_element_located((By.CLASS_NAME, "title"))
        )
        
        # Validamos que el texto sea el correcto
        assert titulo_pagina_principal.text == titulo
        
        # Validamos también la URL por doble seguridad
        assert url in driver.current_url
        
        logging.info(f"✅ Confirmación de navegación: Ingreso con éxito al '{titulo_pagina_principal.text}'.")

    except AssertionError:
        logging.error(f"❌ ERROR DE NAVEGACIÓN: El título '{titulo}' o la URL no corresponden a la página esperada.")
        raise
    except Exception as e:
        logging.error(f"❌ La página tardó demasiado en cargar al intentar ir a {titulo}: {e}")
        raise

def ir_a_products(driver):
    ir_a_pagina(driver, 'Products', 'inventory.html')
    
def desde_descripcion(driver):
    """Agregar desde la descripcion del producto"""
    
    logging.info('✅ INGRESA A LA DESCRIPCION DEL PRODUCTO')
    # Dar clic sobre el nombre del producto
    driver.find_element(By.XPATH, '//*[@id="item_4_title_link"]/div').click()
    
    # Obtener nombre
    aux = driver.find_element(By.XPATH, '//*[@id="inventory_item_container"]/div/div/div[2]/div[1]')
    nombre = aux.text
    
    # Dar clic en agregar al carrito
    driver.find_element(By.ID, 'add-to-cart').click()
    # Imprimir cantidad en el carrito
    accion = 'agrego'
    obtener_valor_carrito(driver, accion, nombre)
    
    # Dar clic en quitar del carrito
    driver.find_element(By.ID, 'remove').click()
    # Imprimir cantidad en el carrito
    accion = 'quito'
    obtener_valor_carrito(driver, accion, nombre)
    
    logging.info('✅ SALE DE LA DESCRIPCION DEL PRODUCTO')
    # Salir de la descripcion
    driver.find_element(By.ID, 'back-to-products').click()

def quitar_en_carrito(driver):
    """Busca el primer artículo listado en el carrito y lo elimina de forma dinámica"""
    try:
        # Captura el nombre del primer producto en la lista del carrito
        nombre_producto = driver.find_element(By.CLASS_NAME, 'inventory_item_name').text
        
        # Al usar find_element, Selenium siempre le dará clic al primero que encuentre
        driver.find_element(By.CLASS_NAME, 'cart_button').click()
        
        print_con_fecha(f'Se quito el producto: {nombre_producto}')
    except Exception as e:
        print_con_fecha(f'No se pudo quitar el producto del carrito: {e}')

def comparar_productos(driver):
    # 1. Buscamos TODOS los productos mostrados en la lista del carrito
    elementos_carrito = driver.find_elements(By.CLASS_NAME, "cart_item")
    # Contamos cuántos elementos HTML hay en la lista
    cantidad_productos = len(elementos_carrito)

    # 2. Obtenemos el elemento span del carrito de forma segura por si está vacío
    try:
        carrito_span = driver.find_element(By.XPATH, '//*[@id="shopping_cart_container"]/a/span')
        cantidad_carrito = int(carrito_span.text)
    except:
        cantidad_carrito = 0

    # 3. Validamos si las dos cantidades coinciden
    if cantidad_productos == cantidad_carrito:
        logging.info("✅ La cantidad de productos coincide entre los divs listados y el número del carrito.")
    else:
        logging.error(f"❌ FALLA: La cantidad no coincide. Divs en HTML: {cantidad_productos} | Badge del carrito: {cantidad_carrito}")
    
    
def ver_carrito(driver):
    """Ingresar al carrito y validar la cantidad de productos"""
    # Se hace click en el contenedor del carrito (venga con span numérico o sin él)
    driver.find_element(By.ID, 'shopping_cart_container').click()
    # Ir a la pagina
    ir_a_pagina(driver, "Your Cart", "cart.html")
    # Comparar los productos en la lista con los del carrito
    comparar_productos(driver)
    # Quitar producto del carrito
    quitar_en_carrito(driver)
    
def salir_del_carrito(driver):
    """Salir del carrito"""
    
    # Click para salir del carrito
    driver.find_element(By.XPATH, '//*[@id="continue-shopping"]').click()
    
    ir_a_products(driver)

def ir_checkout(driver):
    """Ir a Checkout"""
    driver.find_element(By.XPATH, '//*[@id="checkout"]').click()
    
    ir_a_pagina(driver, 'Checkout: Your Information', 'checkout-step-one.html')

def registrar_checkout(driver, first_name, last_name, zip):
    """Agregar los datos al Checkout"""
    
    driver.find_element(By.ID, "first-name").send_keys(first_name)
    print_con_fecha(f"Se agrego el First Name: {first_name}")
    driver.find_element(By.ID, "last-name").send_keys(last_name)
    print_con_fecha(f"Se agrego el Last Name: {last_name}")
    driver.find_element(By.ID, "postal-code").send_keys(zip)
    print_con_fecha(f"Se agrego el Codigo Postal: {zip}")
 
    
def overview(driver):
    """Continuar compra"""
    # Continuar
    driver.find_element(By.ID, 'continue').click()
    # Ir a la pagina
    ir_a_pagina(driver, 'Checkout: Overview', 'checkout-step-two.html')
    # Obtener el total
    sumar_precios_del_carrito(driver)

def sumar_precios_del_carrito(driver):
    """Captura todos los precios del carrito en pantalla, los convierte a float y valida Subtotal y Tax"""
    print_con_fecha("--- INICIANDO CÁLCULO DE TOTAL DESDE LA INTERFAZ ---")
    
    # Buscamos TODOS los elementos de precio individuales
    elementos_precios = driver.find_elements(By.CLASS_NAME, "inventory_item_price")
    
    # Buscamos la etiqueta del subtotal de la web
    item = driver.find_element(By.CLASS_NAME, "summary_subtotal_label")
    item_texto = item.text  
    
    # Buscamos la etiqueta del Tax en la web
    elemento_tax = driver.find_element(By.CLASS_NAME, "summary_tax_label")
    tax_web_texto = elemento_tax.text  
    
    # Buscamos la etiqueta del total de la web
    total = driver.find_element(By.CLASS_NAME, "summary_total_label")
    total_texto = total.text  
    
    suma_total = 0.0
    
    # Recorremos la lista de elementos encontrados para sumar los productos uno a uno
    for elemento in elementos_precios:
        texto_precio = elemento.text
        try:
            precio_limpio = float(texto_precio.replace("$", ""))
            suma_total += precio_limpio
        except ValueError:
            print_con_fecha(f"❌ No se pudo convertir el texto '{texto_precio}' a número.")
    
    # Limpiamos los textos de la web para dejarlos como floats
    precio_item = float(item_texto.replace("Item total: $", ""))
    tax_web = float(tax_web_texto.replace("Tax: $", ""))
    precio_total = float(total_texto.replace("Total: $", ""))
    
    # Calculamos cuánto DEBERÍA ser el Tax (8% del subtotal)
    tax_calculado = round(suma_total * 0.08, 2)
    
    # Creamos un contador de errores para validar al final
    errores = 0
        
    # --- VALIDACIÓN 1: SUBTOTAL ---
    if precio_item == suma_total:
        logging.info(f"✅ La suma de los productos corresponde al subtotal")
    else:
        logging.error(f"❌ Nuestra suma dio ${suma_total:.2f} pero la web dice ${precio_item}")
        errores += 1
        
    # --- VALIDACIÓN 2: TAX ---
    if tax_web == tax_calculado:
        logging.info(f"✅ El impuesto de la web corresponde exactamente al 8% del subtotal.")
    else:
        logging.error(f"❌ El sistema calculó ${tax_calculado} pero la web muestra ${tax_web}")
        errores += 1

    # --- VALIDACIÓN 3: TOTAL ---
    if precio_total == round(precio_item + tax_calculado, 2):
        logging.info(f"✅ El Total de la compra corresponde exactamente al Total.")
    else:
        logging.error(f"❌ El sistema calculó ${precio_item + tax_calculado} pero la web muestra ${precio_total}")
        errores += 1
    
    print(f"\nSubtotal: ${precio_item}")
    print(f"Tax: ${tax_web}")
    print(f"Total: ${precio_total}")    
    
    # EL RETURN VA AL FINAL: Si no hubo errores, devuelve True, si hubo fallas devuelve False
    return errores == 0

def cancelar_compra(driver):
    """Cancelar compra"""
    
    driver.find_element(By.ID, 'cancel').click()
    
    logging.info("✅ Se cancelo la compra")

def comprar(driver, first_name, last_name, zip):
    driver.find_element(By.XPATH, '//*[@id="shopping_cart_container"]/a').click()
    logging.info('✅ Ingreso al carrito')
    driver.find_element(By.XPATH, '//*[@id="checkout"]').click()
    logging.info('✅ Ingreso al Checkout')
    
    driver.find_element(By.ID, "first-name").send_keys(first_name)
    print_con_fecha(f"Se agrego el First Name: {first_name}")
    driver.find_element(By.ID, "last-name").send_keys(last_name)
    print_con_fecha(f"Se agrego el Last Name: {last_name}")
    driver.find_element(By.ID, "postal-code").send_keys(zip)
    print_con_fecha(f"Se agrego el Codigo Postal: {zip}")
    
    driver.find_element(By.ID, 'continue').click()
    logging.info('✅ Continua el Checkout')
    driver.find_element(By.ID, 'finish').click()
    logging.info('✅ Finalizar compra')
    
    wait = WebDriverWait(driver, 5)
    try:
        # Esperamos a que el elemento del título de la tienda esté visible en pantalla
        titulo_pagina_principal = wait.until(
            EC.visibility_of_element_located((By.CLASS_NAME, "title"))
        )
        
        # Validamos que el texto sea el correcto
        assert titulo_pagina_principal.text == 'Checkout: Complete!'
        
        # Validamos también la URL por doble seguridad
        assert 'checkout-complete.html' in driver.current_url
        
        logging.info(f"✅ SE REALIZO LA COMPRA DE MANERA CORRECTA\n")

    except AssertionError:
        logging.error(f"❌ ERROR DE NAVEGACIÓN: El título 'Checkout: Complete' o la URL no corresponden a la página esperada.\n")
        raise
    except Exception as e:
        logging.error(f"❌ La página tardó demasiado en cargar al intentar ir a 'Checkout: Complete': {e}\n")
        raise
    
def volver(driver):
    """Regresa a la pantalla principal y valida si el carrito quedó vacío"""
    # 1. Regresar a la pantalla principal
    driver.find_element(By.ID, 'back-to-products').click()
    logging.info('✅ Regresa a la pantalla principal')
    
    # 2. Lógica segura para verificar si el carrito está vacío
    try:
        # Intentamos buscar el número del carrito
        badge = driver.find_element(By.XPATH, '//*[@id="shopping_cart_container"]/a/span')
        cantidad = badge.text
        
        # Si llegó aquí, el elemento SÍ existe, por lo tanto NO está vacío
        logging.error(f'❌ El carrito NO está vacío, contiene: {cantidad} producto(s).')
        return False

    except:
        # Si saltó al except, significa que el 'span' no existe en el HTML, 
        # lo cual en SauceDemo confirma que el carrito está en 0 (vacío).
        logging.info('✅ El carrito está vacío despues de realizar la compra.')
        return True

def salir(driver):
    """Abre el menú lateral, espera a que sea interactuable y cierra sesión de forma segura"""
    print_con_fecha("--- CERRANDO SESIÓN DEL SISTEMA ---")
    
    try:
        # Clic en el botón del menú hamburguesa
        driver.find_element(By.XPATH, '//*[@id="react-burger-menu-btn"]').click()
        
        # Espera explícita 
        wait = WebDriverWait(driver, 4)
        
        # Esperar a que el botón de Logout sea completamente cliqueable en la pantalla
        logout_btn = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="logout_sidebar_link"]')))
        
        # Dar clic en Logout
        logout_btn.click()
        
        # Si el input de username vuelve a estar visible, confirmamos la salida
        wait.until(EC.presence_of_element_located((By.ID, "user-name")))
        
        logging.info('✅ CERRÓ SESIÓN: El usuario salió del sistema y regresó al Login correctamente.')
        return True

    except Exception as e:
        logging.error(f'❌ ERROR AL CERRAR SESIÓN: El menú no interactuó correctamente. Detalle: {e}')
        return False
