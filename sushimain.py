#python -m uvicorn sushimain:app --reload --host 0.0.0.0 --port 8000
#py sushiclient.py

#Docker en Linux para contener la api 
#Web, APP, APPmobile. El host 130/m
#Contener en el de la caza y usar Cloudfare para el dominio publico 
#y para la mobile app averiguar.
import sqlite3
import json
import uuid
import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

app = FastAPI(
    title="API POS Sushi - Hermosillo v1.0.0",
    description="Backend transaccional para restaurante sushi.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

@app.get("/", tags=["Raíz"])
def root():
    """Ruta raíz para comprobación de estado de Render y Clientes"""
    return {"estado": "activo", "mensaje": "API POS Sushi funcionando correctamente"}

# ===== CORS PARA WEB/MOBILE =====
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RUTA_BD = "sushibd.db"

def conectar_bd():
    conn = sqlite3.connect(RUTA_BD)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def inicializar_bd():
    conn = conectar_bd()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_usuario TEXT UNIQUE NOT NULL,
            contraseña TEXT NOT NULL,
            rol TEXT NOT NULL,
            nombre_completo TEXT,
            activo BOOLEAN DEFAULT 1,
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredientes (
            id_ingrediente TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            stock INTEGER NOT NULL,
            unidad TEXT NOT NULL,
            precio_unitario REAL NOT NULL,
            stock_minimo INTEGER NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id_platillo TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            estacion_destino TEXT NOT NULL,
            disponible BOOLEAN DEFAULT 1,
            descripcion TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ingredientes_platillo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_platillo TEXT NOT NULL,
            id_ingrediente TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            unidad TEXT NOT NULL,
            FOREIGN KEY(id_platillo) REFERENCES menu(id_platillo),
            FOREIGN KEY(id_ingrediente) REFERENCES ingredientes(id_ingrediente)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ordenes (
            id_orden TEXT PRIMARY KEY,
            id_mesa INTEGER NOT NULL,
            mesero TEXT NOT NULL,
            estado_general TEXT DEFAULT 'Pendiente',
            subtotal REAL NOT NULL,
            impuesto REAL NOT NULL,
            total REAL NOT NULL,
            estado_pago TEXT DEFAULT 'No Pagado',
            metodo_pago TEXT,
            monto_pagado REAL DEFAULT 0,
            cambio REAL DEFAULT 0,
            usuario_pago TEXT,
            hora_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            hora_entrega TIMESTAMP,
            notas_cliente TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS detalles_orden (
            id_detalle TEXT PRIMARY KEY,
            id_orden TEXT NOT NULL,
            id_platillo TEXT NOT NULL,
            nombre_platillo TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            estacion_destino TEXT NOT NULL,
            estado_preparacion TEXT DEFAULT 'Pendiente',
            hora_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            hora_inicio TIMESTAMP,
            hora_finalizacion TIMESTAMP,
            notas TEXT,
            FOREIGN KEY(id_orden) REFERENCES ordenes(id_orden),
            FOREIGN KEY(id_platillo) REFERENCES menu(id_platillo)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial_transacciones (
            id_historial INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_operacion TEXT NOT NULL,
            tabla_afectada TEXT,
            registro_id TEXT,
            motivo TEXT,
            usuario TEXT,
            monto_afectado REAL,
            fecha_operacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            detalles JSON
        )
    """)
    
    conn.commit()
    conn.close()

inicializar_bd()

# ===== ENUMERACIONES =====
class Rol(str, Enum):
    ADMIN = "admin"
    MESERO = "mesero"
    COCINA = "cocina"
    MOSTRADOR = "mostrador"

# ===== MODELOS =====
class Login(BaseModel):
    usuario: str
    contraseña: str

class CrearUsuario(BaseModel):
    nombre_usuario: str
    contraseña: str
    rol: Rol
    nombre_completo: str

class Ingrediente(BaseModel):
    nombre: str
    stock: int
    unidad: str
    precio_unitario: float
    stock_minimo: int

class Platillo(BaseModel):
    nombre: str
    categoria: str
    precio: float
    estacion_destino: str
    disponible: bool = True
    descripcion: Optional[str] = None
    ingredientes: List[Dict] = []

class Orden(BaseModel):
    id_mesa: int
    mesero: str
    platillos: List[Dict]
    notas_cliente: Optional[str] = None

class ActualizacionInventario(BaseModel):
    operacion: str
    cantidad: int
    motivo: str
    usuario: str

class ActualizacionEstadoPlatillo(BaseModel):
    estado_preparacion: str
    usuario: str

class Pago(BaseModel):
    monto_pagado: float
    metodo_pago: str
    usuario: str

class EliminarRegistro(BaseModel):
    motivo: str
    usuario: str

class ActualizarPlatillo(BaseModel):
    nombre: Optional[str] = None
    categoria: Optional[str] = None
    precio: Optional[float] = None
    estacion_destino: Optional[str] = None
    disponible: Optional[bool] = None
    descripcion: Optional[str] = None

class ActualizarUsuario(BaseModel):
    nombre_completo: Optional[str] = None
    contraseña: Optional[str] = None
    rol: Optional[Rol] = None
    activo: Optional[bool] = None

# ===== FUNCIONES AUXILIARES =====
def obtener_siguiente_orden_id(cursor):
    """Genera ID secuencial para orden: O1, O2..."""
    cursor.execute("SELECT MAX(CAST(SUBSTR(id_orden, 2) AS INTEGER)) FROM ordenes WHERE id_orden LIKE 'O%' AND LENGTH(id_orden) < 10")
    row = cursor.fetchone()
    last_id = row[0] if row and row[0] else 0
    return f"O{last_id + 1}"

def obtener_siguiente_detalle_id(cursor):
    """Genera ID secuencial para detalle: D1, D2..."""
    cursor.execute("SELECT MAX(CAST(SUBSTR(id_detalle, 2) AS INTEGER)) FROM detalles_orden WHERE id_detalle LIKE 'D%' AND LENGTH(id_detalle) < 10")
    row = cursor.fetchone()
    last_id = row[0] if row and row[0] else 0
    return f"D{last_id + 1}"

# ===== AUTENTICACIÓN =====
@app.get("/api/v1/health", tags=["Health"], summary="Health check")
def health_check():
    """Verifica que el servidor está funcionando"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        conn.close()
        return {
            "estado": "activo",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0",
            "mensaje": "Servidor funcionando correctamente"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/api/v1/login", tags=["Auth"], summary="Login de usuario")
def login(datos: Login):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id_usuario, nombre_completo, rol, activo 
            FROM usuarios 
            WHERE nombre_usuario = ? AND contraseña = ?
        """, (datos.usuario, datos.contraseña))
        
        usuario = cursor.fetchone()
        conn.close()
        
        if not usuario or not usuario["activo"]:
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")
        
        return {
            "estado": "exito",
            "id_usuario": usuario["id_usuario"],
            "nombre_usuario": datos.usuario,
            "nombre_completo": usuario["nombre_completo"],
            "rol": usuario["rol"],
            "mensaje": f"Bienvenido {usuario['nombre_completo']}"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/api/v1/usuarios", tags=["Admin"], summary="Crear usuario")
def crear_usuario(usuario: CrearUsuario):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO usuarios (nombre_usuario, contraseña, rol, nombre_completo)
            VALUES (?, ?, ?, ?)
        """, (usuario.nombre_usuario, usuario.contraseña, usuario.rol.value, usuario.nombre_completo))
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "rol": usuario.rol.value, "mensaje": "Usuario creado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/usuarios", tags=["Admin"], summary="Listar usuarios")
def obtener_usuarios():
    """Obtiene lista de todos los usuarios"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id_usuario, nombre_usuario, nombre_completo, rol, activo, fecha_creacion 
            FROM usuarios 
            ORDER BY fecha_creacion DESC
        """)
        usuarios = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_usuarios": len(usuarios), "datos": usuarios}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/usuarios/{id_usuario}", tags=["Admin"], summary="Obtener usuario")
def obtener_usuario(id_usuario: int):
    """Obtiene datos de un usuario específico"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id_usuario, nombre_usuario, nombre_completo, rol, activo, fecha_creacion 
            FROM usuarios 
            WHERE id_usuario = ?
        """, (id_usuario,))
        usuario = cursor.fetchone()
        
        conn.close()
        
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        
        return {"estado": "exito", "datos": dict(usuario)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.put("/api/v1/usuarios/{id_usuario}", tags=["Admin"], summary="Actualizar usuario")
def actualizar_usuario(id_usuario: int, datos: ActualizarUsuario):
    """Actualiza datos de un usuario"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM usuarios WHERE id_usuario = ?", (id_usuario,))
        usuario = cursor.fetchone()
        
        if not usuario:
            conn.close()
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        
        # Construir actualización dinámicamente
        campos_actualizar = []
        valores = []
        
        if datos.nombre_completo is not None:
            campos_actualizar.append("nombre_completo = ?")
            valores.append(datos.nombre_completo)
        if datos.contraseña is not None:
            campos_actualizar.append("contraseña = ?")
            valores.append(datos.contraseña)
        if datos.rol is not None:
            campos_actualizar.append("rol = ?")
            valores.append(datos.rol.value)
        if datos.activo is not None:
            campos_actualizar.append("activo = ?")
            valores.append(datos.activo)
        
        if not campos_actualizar:
            conn.close()
            raise HTTPException(status_code=400, detail="No hay campos para actualizar")
        
        valores.append(id_usuario)
        query = f"UPDATE usuarios SET {', '.join(campos_actualizar)} WHERE id_usuario = ?"
        cursor.execute(query, valores)
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_usuario": id_usuario, "mensaje": "Usuario actualizado"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== MENU =====
@app.get("/api/v1/menu", tags=["Menu"], summary="Obtener menu")
def obtener_menu():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM menu WHERE disponible = 1 ORDER BY categoria, nombre")
        platillos = [dict(row) for row in cursor.fetchall()]
        
        for platillo in platillos:
            cursor.execute("""
                SELECT id_ingrediente, cantidad, unidad 
                FROM ingredientes_platillo 
                WHERE id_platillo = ?
            """, (platillo["id_platillo"],))
            platillo["ingredientes_requeridos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_platillos": len(platillos), "datos": platillos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/menu/{id_platillo}", tags=["Menu"], summary="Obtener platillo específico")
def obtener_platillo(id_platillo: str):
    """Obtiene datos de un platillo en particular"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM menu WHERE id_platillo = ?", (id_platillo,))
        platillo = cursor.fetchone()
        
        if not platillo:
            conn.close()
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        platillo = dict(platillo)
        
        cursor.execute("""
            SELECT id_ingrediente, cantidad, unidad 
            FROM ingredientes_platillo 
            WHERE id_platillo = ?
        """, (id_platillo,))
        platillo["ingredientes_requeridos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "datos": platillo}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/api/v1/menu", tags=["Admin"], summary="Crear platillo")
def crear_platillo(platillo: Platillo):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(CAST(SUBSTR(id_platillo, 3) AS INTEGER)) FROM menu WHERE id_platillo LIKE 'PL%' AND LENGTH(id_platillo) < 10")
        row = cursor.fetchone()
        last_id = row[0] if row and row[0] else 0
        id_platillo = f"PL{last_id + 1}"
        
        cursor.execute("""
            INSERT INTO menu 
            (id_platillo, nombre, categoria, precio, estacion_destino, disponible, descripcion)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (id_platillo, platillo.nombre, platillo.categoria, platillo.precio, 
              platillo.estacion_destino, platillo.disponible, platillo.descripcion))
        
        for ing in platillo.ingredientes:
            cursor.execute("""
                INSERT INTO ingredientes_platillo
                (id_platillo, id_ingrediente, cantidad, unidad)
                VALUES (?, ?, ?, ?)
            """, (id_platillo, ing["id_ingrediente"], ing["cantidad"], ing["unidad"]))
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_platillo": id_platillo, "mensaje": "Platillo creado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.put("/api/v1/menu/{id_platillo}", tags=["Admin"], summary="Actualizar platillo")
def actualizar_platillo(id_platillo: str, datos: ActualizarPlatillo):
    """Actualiza datos de un platillo"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM menu WHERE id_platillo = ?", (id_platillo,))
        platillo = cursor.fetchone()
        
        if not platillo:
            conn.close()
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        # Construir actualización dinámicamente
        campos_actualizar = []
        valores = []
        
        if datos.nombre is not None:
            campos_actualizar.append("nombre = ?")
            valores.append(datos.nombre)
        if datos.categoria is not None:
            campos_actualizar.append("categoria = ?")
            valores.append(datos.categoria)
        if datos.precio is not None:
            campos_actualizar.append("precio = ?")
            valores.append(datos.precio)
        if datos.estacion_destino is not None:
            campos_actualizar.append("estacion_destino = ?")
            valores.append(datos.estacion_destino)
        if datos.disponible is not None:
            campos_actualizar.append("disponible = ?")
            valores.append(datos.disponible)
        if datos.descripcion is not None:
            campos_actualizar.append("descripcion = ?")
            valores.append(datos.descripcion)
        
        if not campos_actualizar:
            conn.close()
            raise HTTPException(status_code=400, detail="No hay campos para actualizar")
        
        valores.append(id_platillo)
        query = f"UPDATE menu SET {', '.join(campos_actualizar)} WHERE id_platillo = ?"
        cursor.execute(query, valores)
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_platillo": id_platillo, "mensaje": "Platillo actualizado"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.delete("/api/v1/menu/{id_platillo}", tags=["Admin"], summary="Eliminar platillo")
def eliminar_platillo(id_platillo: str, data: EliminarRegistro):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("UPDATE menu SET disponible = 0 WHERE id_platillo = ?", (id_platillo,))
        
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_platillo": id_platillo, "mensaje": "Platillo deshabilitado"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== INVENTARIO =====
@app.get("/api/v1/inventario", tags=["Inventario"], summary="Obtener inventario")
def obtener_inventario():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ingredientes ORDER BY nombre")
        ingredientes = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_ingredientes": len(ingredientes), "datos": ingredientes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/inventario/{id_ingrediente}", tags=["Inventario"], summary="Obtener ingrediente específico")
def obtener_ingrediente(id_ingrediente: str):
    """Obtiene datos de un ingrediente en particular"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ingredientes WHERE id_ingrediente = ?", (id_ingrediente,))
        ingrediente = cursor.fetchone()
        
        conn.close()
        
        if not ingrediente:
            raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
        
        return {"estado": "exito", "datos": dict(ingrediente)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/api/v1/inventario", tags=["Admin"], summary="Crear ingrediente")
def crear_ingrediente(ingrediente: Ingrediente):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT MAX(CAST(SUBSTR(id_ingrediente, 4) AS INTEGER)) FROM ingredientes WHERE id_ingrediente LIKE 'ING%' AND LENGTH(id_ingrediente) < 10")
        row = cursor.fetchone()
        last_id = row[0] if row and row[0] else 0
        id_ingrediente = f"ING{last_id + 1}"
        
        cursor.execute("""
            INSERT INTO ingredientes
            (id_ingrediente, nombre, stock, unidad, precio_unitario, stock_minimo)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (id_ingrediente, ingrediente.nombre, ingrediente.stock, ingrediente.unidad,
              ingrediente.precio_unitario, ingrediente.stock_minimo))
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_ingrediente": id_ingrediente, "mensaje": "Ingrediente creado"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.put("/api/v1/inventario/{id_ingrediente}", tags=["Inventario"], summary="Actualizar stock")
def actualizar_inventario(id_ingrediente: str, data: ActualizacionInventario):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT stock, nombre FROM ingredientes WHERE id_ingrediente = ?", (id_ingrediente,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
        
        stock_anterior = row["stock"]
        nombre_ing = row["nombre"]
        
        if data.operacion == "agregar":
            nuevo_stock = stock_anterior + data.cantidad
        elif data.operacion == "restar":
            nuevo_stock = stock_anterior - data.cantidad
            if nuevo_stock < 0:
                conn.close()
                raise HTTPException(status_code=400, detail="Stock insuficiente")
        else:
            conn.close()
            raise HTTPException(status_code=400, detail="Operacion invalida")
        
        cursor.execute("UPDATE ingredientes SET stock = ? WHERE id_ingrediente = ?", (nuevo_stock, id_ingrediente))
        conn.commit()
        conn.close()
        
        return {
            "estado": "exito",
            "id_ingrediente": id_ingrediente,
            "nombre": nombre_ing,
            "stock_anterior": stock_anterior,
            "stock_nuevo": nuevo_stock
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.delete("/api/v1/inventario/{id_ingrediente}", tags=["Admin"], summary="Eliminar ingrediente")
def eliminar_ingrediente(id_ingrediente: str, data: EliminarRegistro):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM ingredientes WHERE id_ingrediente = ?", (id_ingrediente,))
        
        if cursor.rowcount == 0:
            conn.close()
            raise HTTPException(status_code=404, detail="Ingrediente no encontrado")
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_ingrediente": id_ingrediente, "mensaje": "Ingrediente eliminado"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== ORDENES =====
@app.post("/api/v1/ordenes", status_code=201, tags=["Ordenes"], summary="Crear orden")
def crear_orden(orden: Orden):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        id_orden = obtener_siguiente_orden_id(cursor)
        subtotal = 0.0
        
        for platillo_req in orden.platillos:
            id_platillo = platillo_req.get("id_platillo")
            cantidad = platillo_req.get("cantidad", 1)
            
            cursor.execute("SELECT precio FROM menu WHERE id_platillo = ?", (id_platillo,))
            row = cursor.fetchone()
            
            if not row:
                conn.close()
                raise HTTPException(status_code=404, detail=f"Platillo {id_platillo} no existe")
            
            subtotal += row["precio"] * cantidad
        
        impuesto = subtotal * 0.16
        total = subtotal + impuesto
        
        cursor.execute("""
            INSERT INTO ordenes
            (id_orden, id_mesa, mesero, subtotal, impuesto, total, notas_cliente)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (id_orden, orden.id_mesa, orden.mesero, round(subtotal, 2), 
              round(impuesto, 2), round(total, 2), orden.notas_cliente))
        
        for platillo_req in orden.platillos:
            id_platillo = platillo_req.get("id_platillo")
            cantidad = platillo_req.get("cantidad", 1)
            
            cursor.execute("SELECT nombre, estacion_destino FROM menu WHERE id_platillo = ?", (id_platillo,))
            row = cursor.fetchone()
            
            id_detalle = obtener_siguiente_detalle_id(cursor)
            
            cursor.execute("""
                INSERT INTO detalles_orden
                (id_detalle, id_orden, id_platillo, nombre_platillo, cantidad, estacion_destino, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (id_detalle, id_orden, id_platillo, row["nombre"], cantidad, 
                  row["estacion_destino"], platillo_req.get("notas")))
        
        conn.commit()
        conn.close()
        
        return {
            "estado": "exito",
            "id_orden": id_orden,
            "id_mesa": orden.id_mesa,
            "mesero": orden.mesero,
            "subtotal": round(subtotal, 2),
            "impuesto": round(impuesto, 2),
            "total": round(total, 2),
            "mensaje": "Orden creada exitosamente"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/ordenes", tags=["Ordenes"], summary="Obtener ordenes")
def obtener_ordenes():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ordenes ORDER BY hora_creacion DESC")
        ordenes = [dict(row) for row in cursor.fetchall()]
        
        for orden in ordenes:
            cursor.execute("SELECT * FROM detalles_orden WHERE id_orden = ? ORDER BY hora_pedido", (orden["id_orden"],))
            orden["platillos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_ordenes": len(ordenes), "datos": ordenes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/ordenes/{id_orden}", tags=["Ordenes"], summary="Obtener orden")
def obtener_orden(id_orden: str):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ordenes WHERE id_orden = ?", (id_orden,))
        orden = cursor.fetchone()
        
        if not orden:
            conn.close()
            raise HTTPException(status_code=404, detail="Orden no encontrada")
        
        orden = dict(orden)
        
        cursor.execute("SELECT * FROM detalles_orden WHERE id_orden = ? ORDER BY hora_pedido", (id_orden,))
        orden["platillos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "datos": orden}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.delete("/api/v1/ordenes/{id_orden}", tags=["Ordenes"], summary="Cancelar orden")
def cancelar_orden(id_orden: str, data: EliminarRegistro):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ordenes WHERE id_orden = ?", (id_orden,))
        orden = cursor.fetchone()
        
        if not orden:
            conn.close()
            raise HTTPException(status_code=404, detail="Orden no encontrada")
        
        if orden["estado_pago"] == "Pagado":
            conn.close()
            raise HTTPException(status_code=400, detail="No se puede cancelar orden pagada")
        
        cursor.execute("DELETE FROM detalles_orden WHERE id_orden = ?", (id_orden,))
        cursor.execute("DELETE FROM ordenes WHERE id_orden = ?", (id_orden,))
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_orden": id_orden, "mensaje": "Orden cancelada"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/ordenes/estado/{estado}", tags=["Ordenes"], summary="Filtrar órdenes por estado")
def obtener_ordenes_por_estado(estado: str):
    """Obtiene órdenes filtradas por estado (Pendiente, Completado, etc)"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ordenes WHERE estado_general = ? ORDER BY hora_creacion DESC", (estado,))
        ordenes = [dict(row) for row in cursor.fetchall()]
        
        for orden in ordenes:
            cursor.execute("SELECT * FROM detalles_orden WHERE id_orden = ? ORDER BY hora_pedido", (orden["id_orden"],))
            orden["platillos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "estado_filtro": estado, "total": len(ordenes), "datos": ordenes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== COCINA =====
@app.get("/api/v1/cocina/pendientes", tags=["Cocina"], summary="Pendientes (KDS)")
def obtener_pendientes_cocina():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                d.id_orden, d.id_detalle, d.nombre_platillo, d.cantidad,
                d.hora_pedido, d.notas, d.estado_preparacion, d.estacion_destino,
                o.mesero, o.id_mesa
            FROM detalles_orden d
            JOIN ordenes o ON d.id_orden = o.id_orden
            WHERE d.estado_preparacion IN ('Pendiente', 'En Preparacion')
            ORDER BY d.hora_pedido ASC
        """)
        
        pendientes = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        frios = [p for p in pendientes if p["estacion_destino"] == "barra_fria"]
        calientes = [p for p in pendientes if p["estacion_destino"] == "cocina_caliente"]
        
        return {
            "estado": "exito",
            "total_pendientes": len(pendientes),
            "frios": len(frios),
            "calientes": len(calientes),
            "datos": {
                "barra_fria": frios,
                "cocina_caliente": calientes
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.put("/api/v1/cocina/{id_orden}/{id_detalle}", tags=["Cocina"], summary="Marcar listo")
def marcar_platillo_listo(id_orden: str, id_detalle: str, data: ActualizacionEstadoPlatillo):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM detalles_orden WHERE id_detalle = ? AND id_orden = ?", 
                      (id_detalle, id_orden))
        detalle = cursor.fetchone()
        
        if not detalle:
            conn.close()
            raise HTTPException(status_code=404, detail="Platillo no encontrado")
        
        if data.estado_preparacion == "Listo":
            cursor.execute("""
                UPDATE detalles_orden 
                SET estado_preparacion = ?, hora_finalizacion = CURRENT_TIMESTAMP
                WHERE id_detalle = ?
            """, (data.estado_preparacion, id_detalle))
        else:
            cursor.execute("""
                UPDATE detalles_orden 
                SET estado_preparacion = ?, hora_inicio = CURRENT_TIMESTAMP
                WHERE id_detalle = ?
            """, (data.estado_preparacion, id_detalle))
        
        conn.commit()
        conn.close()
        
        return {"estado": "exito", "id_orden": id_orden, "id_detalle": id_detalle, "estado": data.estado_preparacion}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== MOSTRADOR =====
@app.get("/api/v1/mostrador/listos", tags=["Mostrador"], summary="Listos para entregar")
def obtener_ordenes_listos():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT DISTINCT o.* 
            FROM ordenes o
            WHERE o.estado_pago = 'No Pagado' 
            AND NOT EXISTS (
                SELECT 1 FROM detalles_orden d 
                WHERE d.id_orden = o.id_orden 
                AND d.estado_preparacion != 'Listo'
            )
            ORDER BY o.hora_creacion ASC
        """)
        
        ordenes = [dict(row) for row in cursor.fetchall()]
        
        for orden in ordenes:
            cursor.execute("SELECT * FROM detalles_orden WHERE id_orden = ?", (orden["id_orden"],))
            orden["platillos"] = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_listos": len(ordenes), "datos": ordenes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.put("/api/v1/mostrador/{id_orden}/pago", tags=["Mostrador"], summary="Registrar pago")
def registrar_pago(id_orden: str, pago: Pago):
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ordenes WHERE id_orden = ?", (id_orden,))
        orden = cursor.fetchone()
        
        if not orden:
            conn.close()
            raise HTTPException(status_code=404, detail="Orden no encontrada")
        
        total_orden = orden["total"]
        cambio = pago.monto_pagado - total_orden
        
        if pago.monto_pagado <= 0:
            conn.close()
            raise HTTPException(status_code=400, detail="Monto debe ser mayor a 0")
        
        if pago.monto_pagado >= total_orden:
            estado_pago = "Pagado"
            estado_general = "Completado"
        else:
            estado_pago = "Parcialmente Pagado"
            estado_general = "Pendiente"
        
        cursor.execute("""
            UPDATE ordenes 
            SET estado_pago = ?, estado_general = ?, metodo_pago = ?,
                monto_pagado = ?, cambio = ?, usuario_pago = ?, hora_entrega = CURRENT_TIMESTAMP
            WHERE id_orden = ?
        """, (estado_pago, estado_general, pago.metodo_pago, pago.monto_pagado, 
              cambio, pago.usuario, id_orden))
        
        conn.commit()
        conn.close()
        
        return {
            "estado": "exito",
            "id_orden": id_orden,
            "total_orden": round(total_orden, 2),
            "monto_pagado": round(pago.monto_pagado, 2),
            "cambio": round(cambio, 2),
            "estado_pago": estado_pago,
            "metodo_pago": pago.metodo_pago
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ===== REPORTES =====
@app.get("/api/v1/reportes/ventas", tags=["Reportes"], summary="Ventas del día")
def reporte_ventas_dia():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) as total, 
                   SUM(CASE WHEN estado_pago = 'Pagado' THEN 1 ELSE 0 END) as pagadas,
                   SUM(CASE WHEN estado_pago = 'Pagado' THEN total ELSE 0 END) as total_ventas
            FROM ordenes
            WHERE DATE(hora_creacion) = DATE('now')
        """)
        
        resultado = cursor.fetchone()
        conn.close()
        
        return {
            "estado": "exito",
            "fecha": datetime.now().isoformat().split("T")[0],
            "total_ordenes": resultado["total"] or 0,
            "ordenes_pagadas": resultado["pagadas"] or 0,
            "total_ventas": round(resultado["total_ventas"] or 0, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/reportes/inventario-bajo", tags=["Reportes"], summary="Stock bajo")
def reporte_inventario_bajo():
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ingredientes WHERE stock <= stock_minimo ORDER BY stock ASC")
        ingredientes = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return {"estado": "exito", "total_bajo_stock": len(ingredientes), "datos": ingredientes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/v1/reportes/estadisticas", tags=["Reportes"], summary="Dashboard estadísticas")
def reporte_estadisticas():
    """Obtiene estadísticas completas del sistema para dashboard"""
    try:
        conn = conectar_bd()
        cursor = conn.cursor()
        
        # Órdenes
        cursor.execute("SELECT COUNT(*) as total, COUNT(CASE WHEN estado_pago = 'Pagado' THEN 1 END) as pagadas FROM ordenes")
        ordenes_stats = cursor.fetchone()
        
        # Ventas del día
        cursor.execute("""
            SELECT SUM(CASE WHEN estado_pago = 'Pagado' THEN total ELSE 0 END) as ventas_dia
            FROM ordenes
            WHERE DATE(hora_creacion) = DATE('now')
        """)
        ventas_stats = cursor.fetchone()
        
        # Platillos pendientes
        cursor.execute("""
            SELECT COUNT(*) as frios, 
                   COUNT(CASE WHEN estacion_destino = 'cocina_caliente' THEN 1 END) as calientes
            FROM detalles_orden
            WHERE estado_preparacion IN ('Pendiente', 'En Preparacion')
        """)
        pendientes_stats = cursor.fetchone()
        
        # Ingredientes bajo stock
        cursor.execute("SELECT COUNT(*) as bajo_stock FROM ingredientes WHERE stock <= stock_minimo")
        inventario_stats = cursor.fetchone()
        
        # Usuarios activos
        cursor.execute("SELECT COUNT(*) as usuarios_activos FROM usuarios WHERE activo = 1")
        usuarios_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            "estado": "exito",
            "timestamp": datetime.now().isoformat(),
            "ordenes": {
                "total": ordenes_stats["total"] or 0,
                "pagadas": ordenes_stats["pagadas"] or 0,
                "pendientes": (ordenes_stats["total"] or 0) - (ordenes_stats["pagadas"] or 0)
            },
            "ventas": {
                "dia": round(ventas_stats["ventas_dia"] or 0, 2)
            },
            "cocina": {
                "frios_pendientes": pendientes_stats["frios"] or 0,
                "calientes_pendientes": pendientes_stats["calientes"] or 0,
                "total_pendientes": (pendientes_stats["frios"] or 0) + (pendientes_stats["calientes"] or 0)
            },
            "inventario": {
                "bajo_stock": inventario_stats["bajo_stock"] or 0
            },
            "usuarios": {
                "activos": usuarios_stats["usuarios_activos"] or 0
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")