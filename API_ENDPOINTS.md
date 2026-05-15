# API POS SUSHI - DOCUMENTACION COMPLETA

Base URL: http://127.0.0.1:8000
Version: 1.0.0
Documentacion Interactiva: http://127.0.0.1:8000/docs

---

## TABLA DE CONTENIDOS

1. Health Check
2. Autenticacion
3. Usuarios
4. Menu
5. Inventario
6. Ordenes
7. Cocina (KDS)
8. Mostrador/Caja
9. Reportes

---

## 1. HEALTH CHECK

### GET /api/v1/health
Descripcion: Verifica que el servidor esta funcionando y la API esta disponible.
Parametros: Ninguno.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "activo",
  "timestamp": "2026-05-05T14:30:00",
  "version": "1.0.0",
  "mensaje": "Servidor funcionando correctamente"
}
```

---

## 2. AUTENTICACION

### POST /api/v1/login
Descripcion: Autentica un usuario en el sistema y retorna su rol.
Ejemplo de Peticion (Body):
```json
{
  "usuario": "admin",
  "contraseña": "admin123"
}
```
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "id_usuario": 1,
  "nombre_usuario": "admin",
  "nombre_completo": "Administrador",
  "rol": "admin",
  "mensaje": "Bienvenido Administrador"
}
```
Errores Posibles:
- 401 Unauthorized: Usuario o contraseña incorrectos.

---

## 3. USUARIOS

### POST /api/v1/usuarios
Descripcion: Crea un nuevo usuario en el sistema.
Ejemplo de Peticion (Body):
```json
{
  "nombre_usuario": "carlos",
  "contraseña": "pass123",
  "rol": "mesero",
  "nombre_completo": "Carlos Lopez"
}
```
Parametros de rol validos: admin, mesero, cocina, mostrador.
Ejemplo de Respuesta (201 Created):
```json
{
  "estado": "exito",
  "rol": "mesero",
  "mensaje": "Usuario creado"
}
```

### GET /api/v1/usuarios
Descripcion: Lista todos los usuarios del sistema.
Parametros: Ninguno.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_usuarios": 1,
  "datos": [
    {
      "id_usuario": 1,
      "nombre_usuario": "carlos",
      "nombre_completo": "Carlos Lopez",
      "rol": "mesero",
      "activo": 1,
      "fecha_creacion": "2026-05-01T10:00:00"
    }
  ]
}
```

### GET /api/v1/usuarios/{id_usuario}
Descripcion: Obtiene los datos detallados de un usuario especifico.
Parametros de URL: 
- id_usuario: El ID numerico del usuario.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "datos": {
    "id_usuario": 1,
    "nombre_usuario": "carlos",
    "nombre_completo": "Carlos Lopez",
    "rol": "mesero",
    "activo": 1,
    "fecha_creacion": "2026-05-01T10:00:00"
  }
}
```

### PUT /api/v1/usuarios/{id_usuario}
Descripcion: Actualiza los datos de un usuario. Todos los campos son opcionales.
Ejemplo de Peticion (Body):
```json
{
  "nombre_completo": "Carlos Lopez Actualizado",
  "rol": "cocina"
}
```
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "id_usuario": 1,
  "mensaje": "Usuario actualizado"
}
```

---

## 4. MENU

### GET /api/v1/menu
Descripcion: Obtiene el catalogo completo de platillos disponibles.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_platillos": 1,
  "datos": [
    {
      "id_platillo": "PL1",
      "nombre": "Roll California",
      "categoria": "Rolls",
      "precio": 85.00,
      "estacion_destino": "barra_fria",
      "disponible": 1,
      "descripcion": "Arroz, aguacate, pepino, zanahoria"
    }
  ]
}
```

### POST /api/v1/menu
Descripcion: Registra un nuevo platillo en el catalogo.
Ejemplo de Peticion (Body):
```json
{
  "nombre": "Roll Especial",
  "categoria": "Rolls",
  "precio": 99.99,
  "estacion_destino": "barra_fria",
  "disponible": true,
  "descripcion": "Rollo con ingredientes premium"
}
```
Parametros de estacion_destino validos: barra_fria, cocina_caliente.
Ejemplo de Respuesta (201 Created):
```json
{
  "estado": "exito",
  "id_platillo": "PL2",
  "mensaje": "Platillo creado"
}
```

---

## 5. INVENTARIO

### GET /api/v1/inventario
Descripcion: Obtiene la lista completa de ingredientes y su stock actual.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_ingredientes": 1,
  "datos": [
    {
      "id_ingrediente": "ING1",
      "nombre": "Arroz",
      "stock": 50,
      "unidad": "kg",
      "precio_unitario": 15.50,
      "stock_minimo": 10
    }
  ]
}
```

### PUT /api/v1/inventario/{id_ingrediente}
Descripcion: Actualiza el nivel de stock de un ingrediente.
Ejemplo de Peticion (Body):
```json
{
  "operacion": "agregar",
  "cantidad": 10,
  "motivo": "Compra a proveedor",
  "usuario": "admin"
}
```
Parametros de operacion validos: agregar, restar.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "id_ingrediente": "ING1",
  "nombre": "Arroz",
  "stock_anterior": 50,
  "stock_nuevo": 60
}
```

---

## 6. ORDENES

### POST /api/v1/ordenes
Descripcion: Genera una nueva orden de consumo con sus respectivos platillos.
Ejemplo de Peticion (Body):
```json
{
  "id_mesa": 5,
  "mesero": "juan",
  "platillos": [
    {
      "id_platillo": "PL1",
      "cantidad": 2,
      "notas": "Sin picante"
    }
  ],
  "notas_cliente": "Alergia a mariscos"
}
```
Ejemplo de Respuesta (201 Created):
```json
{
  "estado": "exito",
  "id_orden": "O1",
  "id_mesa": 5,
  "mesero": "juan",
  "subtotal": 170.00,
  "impuesto": 27.20,
  "total": 197.20,
  "mensaje": "Orden creada exitosamente"
}
```

### GET /api/v1/ordenes
Descripcion: Obtiene el listado de todas las ordenes.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_ordenes": 1,
  "datos": [
    {
      "id_orden": "O1",
      "id_mesa": 5,
      "mesero": "juan",
      "estado_general": "Pendiente",
      "subtotal": 170.00,
      "impuesto": 27.20,
      "total": 197.20,
      "estado_pago": "No Pagado",
      "platillos": [
        {
          "id_detalle": "D1",
          "id_platillo": "PL1",
          "nombre_platillo": "Roll California",
          "cantidad": 2,
          "estacion_destino": "barra_fria",
          "estado_preparacion": "Pendiente"
        }
      ]
    }
  ]
}
```

### GET /api/v1/ordenes/estado/{estado}
Descripcion: Obtiene ordenes filtradas por su estado general.
Parametros de URL:
- estado: Pendiente, Completado.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "estado_filtro": "Pendiente",
  "total": 1,
  "datos": [...]
}
```

---

## 7. COCINA (KDS)

### GET /api/v1/cocina/pendientes
Descripcion: Obtiene los platillos que estan pendientes de preparacion, agrupados por estacion.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_pendientes": 1,
  "frios": 1,
  "calientes": 0,
  "datos": {
    "barra_fria": [
      {
        "id_orden": "O1",
        "id_detalle": "D1",
        "nombre_platillo": "Roll California",
        "cantidad": 2,
        "notas": "Sin picante",
        "estado_preparacion": "Pendiente",
        "mesero": "juan",
        "id_mesa": 5
      }
    ],
    "cocina_caliente": []
  }
}
```

### PUT /api/v1/cocina/{id_orden}/{id_detalle}
Descripcion: Actualiza el estado de preparacion de un platillo especifico.
Ejemplo de Peticion (Body):
```json
{
  "estado_preparacion": "Listo",
  "usuario": "carlos"
}
```
Parametros de estado_preparacion validos: Listo, En Preparacion.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "id_orden": "O1",
  "id_detalle": "D1",
  "estado": "Listo"
}
```

---

## 8. MOSTRADOR/CAJA

### GET /api/v1/mostrador/listos
Descripcion: Obtiene las ordenes cuyos platillos ya fueron terminados por cocina y estan pendientes de cobro.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "total_listos": 1,
  "datos": [
    {
      "id_orden": "O1",
      "id_mesa": 5,
      "mesero": "juan",
      "estado_general": "Completado",
      "total": 197.20,
      "estado_pago": "No Pagado"
    }
  ]
}
```

### PUT /api/v1/mostrador/{id_orden}/pago
Descripcion: Registra el pago monetario de una orden especifica y calcula el cambio.
Ejemplo de Peticion (Body):
```json
{
  "monto_pagado": 200.00,
  "metodo_pago": "Efectivo",
  "usuario": "luis"
}
```
Parametros de metodo_pago validos: Efectivo, Tarjeta, Transferencia.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "id_orden": "O1",
  "total_orden": 197.20,
  "monto_pagado": 200.00,
  "cambio": 2.80,
  "estado_pago": "Pagado",
  "metodo_pago": "Efectivo"
}
```

---

## 9. REPORTES

### GET /api/v1/reportes/estadisticas
Descripcion: Genera un resumen estadistico global para el dashboard de administracion.
Ejemplo de Respuesta (200 OK):
```json
{
  "estado": "exito",
  "timestamp": "2026-05-05T14:35:00",
  "ordenes": {
    "total": 1,
    "pagadas": 0,
    "pendientes": 1
  },
  "ventas": {
    "dia": 0.00
  },
  "cocina": {
    "frios_pendientes": 1,
    "calientes_pendientes": 0,
    "total_pendientes": 1
  },
  "inventario": {
    "bajo_stock": 0
  },
  "usuarios": {
    "activos": 5
  }
}
```

---

## CODIGOS DE RESPUESTA HTTP ESTANDAR

- 200 OK: La peticion se realizo con exito.
- 201 Created: El recurso (Orden, Usuario, etc.) fue creado exitosamente.
- 400 Bad Request: La peticion carece de datos obligatorios o estan en un formato incorrecto.
- 401 Unauthorized: Autenticacion fallida.
- 404 Not Found: El ID solicitado (Platillo, Orden, Usuario) no existe en la base de datos.
- 500 Internal Server Error: Problema no manejado del lado del servidor.

## EJEMPLO COMPLETO CON cURL (Crear Orden)

```bash
curl -X POST http://127.0.0.1:8000/api/v1/ordenes \
  -H "Content-Type: application/json" \
  -d '{
    "id_mesa": 5,
    "mesero": "juan",
    "platillos": [{"id_platillo": "PL1", "cantidad": 2}],
    "notas_cliente": ""
  }'
```

---
Documento elaborado para ingenieros de integracion y frontend.
Ultima actualizacion: 5 Mayo 2026.
