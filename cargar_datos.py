import sqlite3

RUTA_BD = "sushibd.db"

def cargar_datos():
    conn = sqlite3.connect(RUTA_BD)
    cursor = conn.cursor()
    
    # Cargar usuarios de prueba
    usuarios = [
        ("admin", "admin123", "admin", "Administrador"),
        ("juan", "juan123", "mesero", "Juan García"),
        ("carlos", "carlos123", "cocina", "Carlos Rodríguez"),
        ("luis", "luis123", "mostrador", "Luis Martinez"),
        ("sofia", "sofia123", "mesero", "Sofía López"),
    ]
    
    for usuario in usuarios:
        try:
            cursor.execute("""
                INSERT INTO usuarios 
                (nombre_usuario, contraseña, rol, nombre_completo)
                VALUES (?, ?, ?, ?)
            """, usuario)
        except sqlite3.IntegrityError:
            pass  # Ya existe
    
    # Cargar ingredientes
    ingredientes = [
        ("ING0", "Arroz", 50, "kg", 15.50, 10),
        ("ING1", "Salmón", 30, "kg", 250.00, 5),
        ("ING2", "Atún", 25, "kg", 180.00, 5),
        ("ING3", "Camarón", 20, "kg", 200.00, 5),
        ("ING4", "Alga Nori", 100, "hojas", 5.00, 20),
        ("ING5", "Aguacate", 40, "pz", 2.50, 10),
        ("ING6", "Pepino", 30, "pz", 1.50, 10),
        ("ING7", "Zanahoria", 25, "kg", 8.00, 5),
        ("ING8", "Vinagre de Arroz", 10, "litros", 25.00, 2),
        ("ING9", "Wasabi", 5, "kg", 45.00, 1),
    ]
    
    for ing in ingredientes:
        try:
            cursor.execute("""
                INSERT INTO ingredientes 
                (id_ingrediente, nombre, stock, unidad, precio_unitario, stock_minimo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ing)
        except sqlite3.IntegrityError:
            pass  # Ya existe
    
    # Cargar platillos
    platillos = [
        ("PL0", "Roll California", "Rolls", 85.00, "barra_fria", 1, "Arroz, aguacate, pepino, zanahoria"),
        ("PL1", "Roll Salmón Philadelphia", "Rolls", 95.00, "barra_fria", 1, "Salmón, queso crema, aguacate"),
        ("PL2", "Roll Atún Picante", "Rolls", 90.00, "barra_fria", 1, "Atún, wasabi, jalapeño"),
        ("PL3", "Roll Camarón", "Rolls", 100.00, "barra_fria", 1, "Camarón tempura, aguacate"),
        ("PL4", "Nigiri Salmón (6 pz)", "Nigiri", 75.00, "barra_fria", 1, "Salmón fresco sobre arroz"),
        ("PL5", "Nigiri Atún (6 pz)", "Nigiri", 70.00, "barra_fria", 1, "Atún rojo sobre arroz"),
        ("PL6", "Nigiri Camarón (6 pz)", "Nigiri", 80.00, "barra_fria", 1, "Camarón cocido sobre arroz"),
        ("PL7", "Sashimi Surtido (8 pz)", "Sashimi", 120.00, "barra_fria", 1, "Salmón, atún y camarón"),
        ("PL8", "Tempura Camarones", "Tempura", 85.00, "cocina_caliente", 1, "Camarones en tempura"),
        ("PL9", "Gyoza (6 pz)", "Entrada", 45.00, "cocina_caliente", 1, "Dumplings rellenos de carne"),
        ("PL10", "Edamame", "Entrada", 35.00, "cocina_caliente", 1, "Habas de soya hervidas"),
        ("PL11", "Sopa Miso", "Sopa", 40.00, "cocina_caliente", 1, "Sopa tradicional de miso"),
    ]
    
    for pl in platillos:
        try:
            cursor.execute("""
                INSERT INTO menu 
                (id_platillo, nombre, categoria, precio, estacion_destino, disponible, descripcion)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, pl)
        except sqlite3.IntegrityError:
            pass  # Ya existe
    
    conn.commit()
    conn.close()
    print("✅ Datos cargados exitosamente")

if __name__ == "__main__":
    cargar_datos()