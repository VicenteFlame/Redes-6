#!/usr/bin/env python3
"""
Script de ejemplo que muestra cómo crear paquetes con el nuevo formato
que incluye soporte para fragmentación IP.
"""

from router import parse_packet, create_packet, format_number


def ejemplo_1_paquete_simple():
    """
    Ejemplo 1: Crear un paquete simple (no fragmentado).
    """
    print("=" * 70)
    print("EJEMPLO 1: Paquete simple (no fragmentado)")
    print("=" * 70)
    print()
    
    # Crear un paquete simple manualmente
    paquete = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8881,
        'ttl': 10,
        'id': 1,              # ID del paquete
        'offset': 0,          # Offset 0 (primer fragmento)
        'size': 4,            # Tamaño del mensaje "hola" en bytes
        'flag': 0,            # Flag 0 (último fragmento, no hay más)
        'data': 'hola'
    }
    
    print("Estructura del paquete:")
    for key, value in paquete.items():
        print("  {}: {}".format(key, value))
    print()
    
    # Crear el string del paquete
    paquete_str = create_packet(paquete)
    print("Paquete como string:")
    print("  {}".format(paquete_str))
    print()
    
    print("Formato desglosado:")
    print("  [IP Address]  = 127.0.0.1")
    print("  [Puerto]      = 8881 (4 dígitos)")
    print("  [TTL]         = 010 (3 dígitos)")
    print("  [ID]          = 00000001 (8 dígitos)")
    print("  [Offset]      = 00000000 (8 dígitos)")
    print("  [Tamaño]      = 00000004 (8 dígitos)")
    print("  [FLAG]        = 0 (1 dígito)")
    print("  [mensaje]     = hola")
    print()


def ejemplo_2_mensaje_fragmentado():
    """
    Ejemplo 2: Simular un mensaje fragmentado en 3 partes.
    """
    print("=" * 70)
    print("EJEMPLO 2: Mensaje fragmentado en 3 partes")
    print("=" * 70)
    print()
    
    mensaje_completo = "Este es un mensaje largo que debe ser fragmentado en partes"
    print("Mensaje completo: '{}'".format(mensaje_completo))
    print("Tamaño total: {} bytes".format(len(mensaje_completo.encode())))
    print()
    
    # Supongamos que fragmentamos en 3 partes
    # Fragmento 1: bytes 0-19 (20 bytes)
    fragmento_1 = mensaje_completo[0:20]
    # Fragmento 2: bytes 20-39 (20 bytes)
    fragmento_2 = mensaje_completo[20:40]
    # Fragmento 3: bytes 40-end (resto)
    fragmento_3 = mensaje_completo[40:]
    
    # Todos los fragmentos comparten el mismo ID
    id_paquete = 42
    
    # Crear fragmento 1
    paquete_frag1 = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 15,
        'id': id_paquete,
        'offset': 0,                                      # Comienza en byte 0
        'size': len(fragmento_1.encode()),                # 20 bytes
        'flag': 1,                                        # Hay más fragmentos
        'data': fragmento_1
    }
    
    # Crear fragmento 2
    paquete_frag2 = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 15,
        'id': id_paquete,
        'offset': 20,                                     # Comienza en byte 20
        'size': len(fragmento_2.encode()),                # 20 bytes
        'flag': 1,                                        # Hay más fragmentos
        'data': fragmento_2
    }
    
    # Crear fragmento 3
    paquete_frag3 = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 15,
        'id': id_paquete,
        'offset': 40,                                     # Comienza en byte 40
        'size': len(fragmento_3.encode()),                # resto de bytes
        'flag': 0,                                        # Último fragmento
        'data': fragmento_3
    }
    
    print("FRAGMENTO 1:")
    print("  ID: {}".format(paquete_frag1['id']))
    print("  Offset: {}".format(paquete_frag1['offset']))
    print("  Size: {}".format(paquete_frag1['size']))
    print("  Flag: {} (más fragmentos)".format(paquete_frag1['flag']))
    print("  Datos: '{}'".format(paquete_frag1['data']))
    print("  Paquete: {}".format(create_packet(paquete_frag1)))
    print()
    
    print("FRAGMENTO 2:")
    print("  ID: {}".format(paquete_frag2['id']))
    print("  Offset: {}".format(paquete_frag2['offset']))
    print("  Size: {}".format(paquete_frag2['size']))
    print("  Flag: {} (más fragmentos)".format(paquete_frag2['flag']))
    print("  Datos: '{}'".format(paquete_frag2['data']))
    print("  Paquete: {}".format(create_packet(paquete_frag2)))
    print()
    
    print("FRAGMENTO 3:")
    print("  ID: {}".format(paquete_frag3['id']))
    print("  Offset: {}".format(paquete_frag3['offset']))
    print("  Size: {}".format(paquete_frag3['size']))
    print("  Flag: {} (último fragmento)".format(paquete_frag3['flag']))
    print("  Datos: '{}'".format(paquete_frag3['data']))
    print("  Paquete: {}".format(create_packet(paquete_frag3)))
    print()


def ejemplo_3_verificar_tamaño_header():
    """
    Ejemplo 3: Verificar el tamaño del header.
    """
    print("=" * 70)
    print("EJEMPLO 3: Tamaño del header")
    print("=" * 70)
    print()
    
    # Crear un paquete de ejemplo
    paquete = {
        'dest_ip': '127.0.0.1',      # 9 caracteres
        'dest_port': 8881,            # 4 dígitos en formato
        'ttl': 10,                    # 3 dígitos en formato
        'id': 1,                      # 8 dígitos en formato
        'offset': 0,                  # 8 dígitos en formato
        'size': 100,                  # 8 dígitos en formato
        'flag': 0,                    # 1 dígito
        'data': 'X' * 100             # 100 bytes de datos
    }
    
    paquete_str = create_packet(paquete)
    paquete_bytes = paquete_str.encode()
    
    # El header incluye todo excepto los datos
    # 127.0.0.1;8881;010;00000001;00000000;00000100;0;
    # Calcular tamaño del header (hasta el último ';' antes de los datos)
    header_str = paquete_str.split(';', 7)
    header_sin_datos = ';'.join(header_str[:-1]) + ';'
    tamaño_header = len(header_sin_datos.encode())
    
    print("Paquete completo:")
    print("  String: {}...".format(paquete_str[:60]))
    print("  Tamaño total: {} bytes".format(len(paquete_bytes)))
    print()
    
    print("Header:")
    print("  String: {}".format(header_sin_datos))
    print("  Tamaño: {} bytes".format(tamaño_header))
    print()
    
    print("Datos:")
    print("  Tamaño: {} bytes".format(len(paquete['data'].encode())))
    print()
    
    print("Nota: El enunciado menciona que el header siempre tiene 8 dígitos.")
    print("      Esto se refiere a que ciertos campos (ID, Offset, Size) tienen 8 dígitos.")
    print("      El tamaño total del header varía según la IP.")
    print()


def main():
    """
    Ejecuta todos los ejemplos.
    """
    print("\n")
    print("#" * 70)
    print("# EJEMPLOS DE USO DEL NUEVO FORMATO CON FRAGMENTACIÓN")
    print("#" * 70)
    print("\n")
    
    ejemplo_1_paquete_simple()
    print("\n")
    
    ejemplo_2_mensaje_fragmentado()
    print("\n")
    
    ejemplo_3_verificar_tamaño_header()
    print("\n")
    
    print("=" * 70)
    print("Fin de los ejemplos")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()

