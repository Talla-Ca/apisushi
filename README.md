# API POS SUSHI - HERMOSILLO v2.0.0

Sistema integral para gestion de punto de venta en restaurante de sushi, compuesto por un backend robusto en FastAPI, base de datos SQLite relacional y una interfaz web dinamica para multiples roles.

---

## CARACTERISTICAS DEL SISTEMA

- Gestion completa de ordenes (creacion interactiva con menu visual, cancelaciones).
- Modulo de autenticacion y control de acceso basado en roles (Administrador, Mesero, Cocinero, Mostrador/Caja).
- Base de datos relacional (SQLite) con IDs secuenciales auto-generados.
- Control de inventario en tiempo real (agregar, restar, validar stock minimo).
- Sistema KDS (Kitchen Display System) para cocina y barra fria.
- Modulo de mostrador para recepcion de pagos monetarios y calculo de cambios.
- Interfaz grafica de usuario responsiva (Web) interactiva y con restricciones de navegacion por rol.
- Reportes estadisticos integrados y alertas de inventario bajo.
- Endpoints documentados en Swagger UI y ReDoc.

---

## REQUISITOS DEL ENTORNO

- Python 3.8 o superior
- pip (Administrador de paquetes de Python)
- Navegador Web moderno (Chrome, Firefox, Edge, Safari)

---

## INSTALACION Y CONFIGURACION

Siga los pasos a continuacion para preparar el entorno y ejecutar la aplicacion.

### Paso 1: Clonar e instalar dependencias

Abra una terminal, dirijase a la carpeta del proyecto e instale las bibliotecas necesarias:
```bash
pip install fastapi uvicorn requests
```

### Paso 2: Inicializar la Base de Datos

El sistema ya no utiliza JSON. Toda la informacion se almacena en SQLite, lo que previene perdida de datos y corrupcion de archivos.
Para generar la base de datos inicial (`sushibd.db`) con el catalogo predeterminado, ejecute:
```bash
python cargar_datos.py
```
Esto creara los siguientes usuarios predeterminados en el sistema:
- admin / admin123 (Administrador)
- juan / juan123 (Mesero)
- carlos / carlos123 (Cocina)
- luis / luis123 (Mostrador)
- sofia / sofia123 (Mesero)

### Paso 3: Iniciar el Servidor Backend

En la terminal, levante el servidor de FastAPI:
```bash
python -m uvicorn sushimain:app --reload --host 0.0.0.0 --port 8000
```
La terminal indicara que el servidor esta escuchando en http://0.0.0.0:8000. Debe mantener esta terminal abierta.

### Paso 4: Acceder a la Interfaz de Usuario (Frontend)

Para utilizar el sistema de forma grafica:
1. Abra el archivo `index.html` en su navegador web.
2. Inicie sesion con las credenciales de uno de los usuarios del Paso 2.
3. El sistema ajustara los paneles visibles dependiendo de su rol.

---

## ROLES Y FLUJO DE TRABAJO

El flujo operativo se divide estrictamente por roles para evitar manipulacion de datos indebida.

Administrador (admin):
- Tiene acceso total a todas las vistas.
- Consulta de reportes, estadisticas, inventario y ordenes activas.

Mesero (juan, sofia):
- Acceso exclusivo al panel "Mesero".
- Selecciona platillos utilizando el nuevo menu de tarjetas tactiles.
- Genera ordenes que se envian directamente a cocina.

Cocinero (carlos):
- Acceso al sistema KDS de Cocina.
- Monitorea platillos de la barra fria y caliente.
- Marca los platillos como "Listos" para que el mostrador pueda entregarlos.

Mostrador / Caja (luis):
- Ve las ordenes que ya han sido terminadas por cocina.
- Procesa el cobro ingresando el monto recibido (efectivo, tarjeta, etc).
- El sistema le informa el cambio que debe devolver al cliente.

---

## ESTRUCTURA DE ARCHIVOS PRINCIPALES

- sushimain.py : Archivo principal del servidor Backend (FastAPI). Contiene todos los Endpoints, conexion a BD y consultas SQL.
- index.html : Archivo principal del Frontend web. Contiene las vistas HTML.
- app.js : (IMPORTANTE) Es el motor del Frontend. Reemplaza por completo al antiguo cliente de terminal. Se encarga del login, proteger la sesion, pintar el menu visual y mandar las peticiones al backend.
- styles.css : Hoja de estilos.
- sushiclient.py : (Legado/Obsoleto) Antiguo cliente de terminal. Ya no es necesario usarlo gracias a la nueva interfaz web en index.html.
- cargar_datos.py : Script de migracion inicial de datos.
- sushibd.db : Base de datos SQLite (se genera automaticamente).
- test_endpoints.py : Script de pruebas integrales para validar que la API funcione correctamente.
- README.md : Resumen general del proyecto.
- README_API.md : Guia rapida orientada especificamente a interactuar con la API.
- API_ENDPOINTS.md : Documento tecnico detallado con todos los modelos de peticion y respuesta JSON de cada ruta.

---

## PRUEBAS AUTOMATIZADAS

Para verificar que todos los flujos funcionen correctamente, puede ejecutar el script de pruebas unitarias/integracion. En una terminal independiente, ejecute:
```bash
python test_endpoints.py
```
Este script evaluara la conexion, creacion de ordenes, KDS de cocina, modulo de pagos y modulo de reportes devolviendo marcas de exito o mensajes de fallo puntuales.

---

## TECNOLOGIAS UTILIZADAS

- Backend: Python 3, FastAPI, Uvicorn
- Base de datos: SQLite3 (modulo nativo sqlite3)
- Frontend: HTML5, Vanilla JavaScript (ES6+), CSS3
- Arquitectura: REST API
- Seguridad: Roles basados en tabla, enrutamiento condicional.

---


Desarrollado para el Restaurante TorreRoll POS.
By: Luis Adrian Talla Casillas
