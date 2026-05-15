# GUÍA DE INICIO RÁPIDO - API SUSHI POS

## REQUISITOS

- Python 3.8 o superior
- FastAPI
- SQLite3 (incluido en la instalación estándar de Python)
- requests (para script de pruebas)

Para instalar las dependencias necesarias, ejecute:
```bash
pip install fastapi uvicorn requests
```

---

## PASOS PARA INICIAR EL SISTEMA

### PASO 1: Preparar la Base de Datos

En la terminal, diríjase a la carpeta del proyecto y ejecute el script de carga inicial:
```bash
cd c:\Users\luis_\OneDrive\Desktop\sushi\
python cargar_datos.py
```

Esto generará el archivo `sushibd.db` e inicializará el sistema con 5 usuarios, 12 platillos y 10 ingredientes predeterminados. 

Los usuarios por defecto para pruebas y acceso al sistema son:
- admin / admin123 (Rol: Administrador)
- juan / juan123 (Rol: Mesero)
- carlos / carlos123 (Rol: Cocinero)
- luis / luis123 (Rol: Mostrador/Caja)
- sofia / sofia123 (Rol: Mesero)

### PASO 2: Iniciar Servidor de la API

En una terminal dedicada para el backend, ejecute el servidor de desarrollo:
```bash
python -m uvicorn sushimain:app --reload --host 0.0.0.0 --port 8000
```

Se mostrará en la terminal un mensaje indicando que el proceso "Uvicorn running on http://0.0.0.0:8000" ha iniciado correctamente.

### PASO 3: Ejecutar la Interfaz de Usuario y Probar el Sistema

**Opción Primaria: Interfaz Gráfica Web**
El sistema cuenta con un frontend integrado mediante tecnologías web estándar. Para utilizarlo:
1. Abra el archivo `index.html` ubicado en el directorio del proyecto utilizando cualquier navegador web (Chrome, Firefox, Safari).
2. Se presentará una pantalla de autenticación. Ingrese las credenciales de uno de los usuarios de prueba.
3. La interfaz presentará únicamente los paneles correspondientes al rol del usuario autenticado y consumirá la API en tiempo real.

**Opción Secundaria: Pruebas Automatizadas**
En una terminal separada, ejecute el script de validación de endpoints:
```bash
python test_endpoints.py
```

**Opción Terciaria: Documentación Interactiva (Swagger UI)**
Abra la siguiente dirección en su navegador:
http://127.0.0.1:8000/docs
En este panel es posible consultar los contratos técnicos y probar las peticiones directamente.

---

## DOCUMENTACIÓN ADICIONAL

Para consultar los esquemas de entrada y salida de cada endpoint individualmente, consulte el archivo `API_ENDPOINTS.md` adjunto al proyecto. Allí encontrará ejemplos de solicitudes cURL y estructuras JSON.

## SOLUCIÓN DE PROBLEMAS COMUNES

**Error de Conexión Denegada**
Causa: El backend no está ejecutándose.
Solución: Asegúrese de tener activa la terminal del Paso 2.

**Error: Database is locked**
Causa: Un proceso dejó la conexión SQLite bloqueada.
Solución: Elimine el archivo `sushibd.db` y vuelva a ejecutar el script `cargar_datos.py`.

**Error al iniciar sesión en el frontend web**
Causa: Credenciales incorrectas o servidor inactivo.
Solución: Verifique que la terminal del backend registre la petición POST a /api/v1/login. Utilice los usuarios predeterminados enumerados en el Paso 1.

---
Última actualización: 5 de Mayo de 2026.
