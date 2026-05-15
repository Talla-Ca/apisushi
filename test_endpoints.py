#!/usr/bin/env python3
"""
 SCRIPT DE PRUEBAS RÁPIDAS - API SUSHI POS
Ejecutar DESPUÉS de iniciar el servidor con: python -m uvicorn sushimain:app --reload
"""

import requests
import json
from typing import Dict, Any

BASE_URL = "http://127.0.0.1:8000"

# Colores para terminal
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_test(test_name: str):
    print(f"\n{Colors.BLUE}→ {test_name}{Colors.RESET}")

def print_success(msg: str):
    print(f"  {Colors.GREEN}✅ {msg}{Colors.RESET}")

def print_error(msg: str):
    print(f"  {Colors.RED}❌ {msg}{Colors.RESET}")

def print_info(msg: str):
    print(f"  {Colors.YELLOW}ℹ️  {msg}{Colors.RESET}")

def test_endpoint(method: str, endpoint: str, data: Dict = None) -> Dict[str, Any]:
    """Realiza una petición y retorna la respuesta"""
    url = f"{BASE_URL}{endpoint}"
    try:
        if method.upper() == "GET":
            resp = requests.get(url, timeout=5)
        elif method.upper() == "POST":
            resp = requests.post(url, json=data, timeout=5)
        elif method.upper() == "PUT":
            resp = requests.put(url, json=data, timeout=5)
        elif method.upper() == "DELETE":
            resp = requests.delete(url, json=data, timeout=5)
        
        if resp.status_code < 400:
            print_success(f"{method} {endpoint} - Status: {resp.status_code}")
            return resp.json()
        else:
            print_error(f"{method} {endpoint} - Status: {resp.status_code}")
            print_info(f"Response: {resp.text[:100]}")
            return {"error": resp.status_code}
    except Exception as e:
        print_error(f"Error en {endpoint}: {str(e)}")
        return {"error": str(e)}

# ======================== TESTS ========================

def test_health():
    print_test("1️⃣  HEALTH CHECK")
    result = test_endpoint("GET", "/api/v1/health")
    if "estado" in result:
        print_info(f"Versión: {result.get('version')}")

def test_login():
    print_test("2️⃣  LOGIN")
    
    # Login válido
    resp = test_endpoint("POST", "/api/v1/login", {
        "usuario": "admin",
        "contraseña": "admin123"
    })
    if "id_usuario" in resp:
        print_info(f"Logueado como: {resp.get('nombre_completo')} ({resp.get('rol')})")
    
    # Login inválido
    test_endpoint("POST", "/api/v1/login", {
        "usuario": "invalido",
        "contraseña": "invalido"
    })

def test_usuarios():
    print_test("3️⃣  USUARIOS")
    
    # Listar todos
    resp = test_endpoint("GET", "/api/v1/usuarios")
    if "total_usuarios" in resp:
        print_info(f"Total de usuarios: {resp.get('total_usuarios')}")
    
    # Obtener uno
    if "datos" in resp and len(resp["datos"]) > 0:
        user_id = resp["datos"][0]["id_usuario"]
        test_endpoint("GET", f"/api/v1/usuarios/{user_id}")

def test_menu():
    print_test("4️⃣  MENÚ")
    
    # Listar todos
    resp = test_endpoint("GET", "/api/v1/menu")
    if "total_platillos" in resp:
        print_info(f"Total platillos: {resp.get('total_platillos')}")
        
        if "datos" in resp and len(resp["datos"]) > 0:
            platillo_id = resp["datos"][0]["id_platillo"]
            print_info(f"Primer platillo ID: {platillo_id}")
            
            # Obtener uno específico
            test_endpoint("GET", f"/api/v1/menu/{platillo_id}")

def test_inventario():
    print_test("5️⃣  INVENTARIO")
    
    # Listar todos
    resp = test_endpoint("GET", "/api/v1/inventario")
    if "total_ingredientes" in resp:
        print_info(f"Total ingredientes: {resp.get('total_ingredientes')}")
        
        if "datos" in resp and len(resp["datos"]) > 0:
            ing_id = resp["datos"][0]["id_ingrediente"]
            print_info(f"Primer ingrediente ID: {ing_id}")
            
            # Obtener uno específico
            test_endpoint("GET", f"/api/v1/inventario/{ing_id}")

def test_ordenes():
    print_test("6️⃣  ÓRDENES")
    
    # Crear orden
    orden_data = {
        "id_mesa": 5,
        "mesero": "juan",
        "platillos": [
            {"id_platillo": "PL0", "cantidad": 1, "notas": "Sin picante"},
            {"id_platillo": "PL1", "cantidad": 2}
        ],
        "notas_cliente": "Cliente VIP"
    }
    resp = test_endpoint("POST", "/api/v1/ordenes", orden_data)
    
    if "id_orden" in resp:
        orden_id = resp["id_orden"]
        print_info(f"Orden creada: {orden_id} - Total: ${resp.get('total')}")
        
        # Listar todas
        test_endpoint("GET", "/api/v1/ordenes")
        
        # Obtener una específica
        test_endpoint("GET", f"/api/v1/ordenes/{orden_id}")
        
        # Filtrar por estado
        test_endpoint("GET", f"/api/v1/ordenes/estado/Pendiente")
        
        return orden_id
    return None

def test_cocina(orden_id: str):
    print_test("7️⃣  COCINA (KDS)")
    
    # Ver pendientes
    resp = test_endpoint("GET", "/api/v1/cocina/pendientes")
    if "total_pendientes" in resp:
        print_info(f"Pendientes: {resp.get('total_pendientes')} " + 
                  f"(Fríos: {resp.get('frios')}, Calientes: {resp.get('calientes')})")
        
        # Marcar como listo
        if orden_id and "datos" in resp:
            datos = resp["datos"]
            if datos.get("barra_fria") and len(datos["barra_fria"]) > 0:
                detalle = datos["barra_fria"][0]
                detalle_id = detalle["id_detalle"]
                
                test_endpoint("PUT", f"/api/v1/cocina/{orden_id}/{detalle_id}", {
                    "estado_preparacion": "Listo",
                    "usuario": "chef_luis"
                })

def test_mostrador(orden_id: str):
    print_test("8️⃣  MOSTRADOR/CAJA")
    
    # Ver órdenes listas
    resp = test_endpoint("GET", "/api/v1/mostrador/listos")
    if "total_listos" in resp:
        print_info(f"Órdenes listas: {resp.get('total_listos')}")
    
    # Registrar pago (si hay una orden)
    if orden_id:
        pago_data = {
            "monto_pagado": 200.00,
            "metodo_pago": "Efectivo",
            "usuario": "carlos"
        }
        resp = test_endpoint("PUT", f"/api/v1/mostrador/{orden_id}/pago", pago_data)
        if "cambio" in resp:
            print_info(f"Cambio: ${resp.get('cambio')}")

def test_reportes():
    print_test("9️⃣  REPORTES")
    
    # Ventas del día
    resp = test_endpoint("GET", "/api/v1/reportes/ventas")
    if "fecha" in resp:
        print_info(f"Fecha: {resp.get('fecha')}")
        print_info(f"Órdenes: {resp.get('total_ordenes')}, Pagadas: {resp.get('ordenes_pagadas')}")
        print_info(f"Total ventas: ${resp.get('total_ventas')}")
    
    # Stock bajo
    test_endpoint("GET", "/api/v1/reportes/inventario-bajo")
    
    # Estadísticas
    resp = test_endpoint("GET", "/api/v1/reportes/estadisticas")
    if "ordenes" in resp:
        print_info(f"Dashboard - Órdenes: {resp['ordenes'].get('total')}, " +
                  f"Ventas: ${resp['ventas'].get('dia')}")

# ======================== MAIN ========================

if __name__ == "__main__":
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"🍣 PRUEBAS DE API SUSHI POS - HERMOSILLO")
    print(f"Base URL: {BASE_URL}")
    print(f"{'='*60}{Colors.RESET}")
    
    # Verificar conexión
    print_test("Verificando conexión...")
    try:
        resp = requests.get(f"{BASE_URL}/api/v1/health", timeout=3)
        if resp.status_code == 200:
            print_success("✅ Servidor accesible")
        else:
            print_error("❌ Servidor no responde correctamente")
            exit(1)
    except Exception as e:
        print_error(f"❌ No se puede conectar: {str(e)}")
        print_info("Asegúrate de ejecutar: python -m uvicorn sushimain:app --reload")
        exit(1)
    
    # Ejecutar pruebas
    test_health()
    test_login()
    test_usuarios()
    test_menu()
    test_inventario()
    
    orden_id = test_ordenes()
    
    test_cocina(orden_id)
    test_mostrador(orden_id)
    test_reportes()
    
    print(f"\n{Colors.GREEN}{'='*60}")
    print("✅ PRUEBAS COMPLETADAS")
    print(f"{'='*60}{Colors.RESET}\n")
