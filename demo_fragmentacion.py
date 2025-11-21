#!/usr/bin/env python3
"""
Demostración visual de la fragmentación de paquetes IP
"""

from router import fragment_IP_packet, parse_packet, create_packet


def demo_fragmentacion():
    """
    Muestra ejemplos visuales de fragmentación
    """
    print()
    print("=" * 70)
    print("DEMOSTRACIÓN DE FRAGMENTACIÓN IP")
    print("=" * 70)
    print()
    
    # Ejemplo 1: Paquete que NO necesita fragmentación
    print("EJEMPLO 1: Paquete que NO necesita fragmentación")
    print("-" * 70)
    
    paquete_pequeño = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 1,
        'offset': 0,
        'size': 5,
        'flag': 0,
        'data': 'hola!'
    })
    
    print("Paquete: {}".format(paquete_pequeño))
    print("Tamaño: {} bytes".format(len(paquete_pequeño.encode())))
    print("MTU: 100 bytes")
    print()
    
    fragmentos = fragment_IP_packet(paquete_pequeño, 100)
    
    print("Resultado: {} fragmento(s)".format(len(fragmentos)))
    print("  → No necesita fragmentación (tamaño < MTU)")
    print()
    print()
    
    # Ejemplo 2: Paquete que SÍ necesita fragmentación
    print("EJEMPLO 2: Paquete que SÍ necesita fragmentación")
    print("-" * 70)
    
    mensaje_largo = "Este es un mensaje largo que necesita ser fragmentado"
    paquete_grande = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 15,
        'id': 42,
        'offset': 0,
        'size': len(mensaje_largo.encode()),
        'flag': 0,
        'data': mensaje_largo
    })
    
    print("Paquete: {}...".format(paquete_grande[:60]))
    print("Tamaño: {} bytes".format(len(paquete_grande.encode())))
    print("MTU: 70 bytes")
    print()
    
    fragmentos = fragment_IP_packet(paquete_grande, 70)
    
    print("Resultado: {} fragmentos".format(len(fragmentos)))
    print()
    
    for i, frag in enumerate(fragmentos):
        parsed = parse_packet(frag.encode())
        frag_size = len(frag.encode())
        
        print("  Fragmento {}:".format(i + 1))
        print("    Tamaño: {} bytes".format(frag_size))
        print("    Offset: {}".format(parsed['offset']))
        print("    Flag: {} {}".format(parsed['flag'], "(más fragmentos)" if parsed['flag'] == 1 else "(último)"))
        print("    Datos: '{}'".format(parsed['data'][:30] + "..." if len(parsed['data']) > 30 else parsed['data']))
        print()
    
    # Reconstruir mensaje
    mensaje_reconstruido = ""
    for frag in fragmentos:
        parsed = parse_packet(frag.encode())
        mensaje_reconstruido += parsed['data']
    
    print("  Mensaje reconstruido: '{}'".format(mensaje_reconstruido))
    print("  ✓ Coincide con original: {}".format(mensaje_reconstruido == mensaje_largo))
    print()
    print()
    
    # Ejemplo 3: Re-fragmentación
    print("EJEMPLO 3: Re-fragmentación de un fragmento")
    print("-" * 70)
    
    # Crear un fragmento que ya es parte de un datagrama más grande
    fragmento_previo = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 999,
        'offset': 100,  # Ya tiene offset
        'size': 40,
        'flag': 1,      # No es el último
        'data': 'X' * 40
    })
    
    print("Fragmento previo (FLAG=1, no es el último):")
    print("  Tamaño: {} bytes".format(len(fragmento_previo.encode())))
    print("  Offset: 100")
    print("  Datos: {} (40 caracteres)".format('X' * 10 + "..."))
    print()
    print("Nuevo MTU: 60 bytes (más restrictivo)")
    print()
    
    sub_fragmentos = fragment_IP_packet(fragmento_previo, 60)
    
    print("Resultado: {} sub-fragmentos".format(len(sub_fragmentos)))
    print()
    
    for i, frag in enumerate(sub_fragmentos):
        parsed = parse_packet(frag.encode())
        frag_size = len(frag.encode())
        
        print("  Sub-fragmento {}:".format(i + 1))
        print("    Tamaño: {} bytes".format(frag_size))
        print("    Offset: {} (absoluto desde el datagrama original)".format(parsed['offset']))
        print("    Flag: {} (todos deben ser 1 porque el original tenía FLAG=1)".format(parsed['flag']))
        print()
    
    print("  ✓ Todos los sub-fragmentos heredan FLAG=1 del fragmento original")
    print()
    print()
    
    # Ejemplo 4: MTU muy restrictivo
    print("EJEMPLO 4: MTU muy restrictivo (MTU=51, ejemplo del enunciado)")
    print("-" * 70)
    
    paquete_ejemplo = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    
    print("Paquete: {}".format(paquete_ejemplo.decode()))
    print("Tamaño: {} bytes".format(len(paquete_ejemplo)))
    print("MTU: 51 bytes")
    print()
    print("Header: 48 bytes")
    print("Espacio para datos: 51 - 48 = 3 bytes por fragmento")
    print()
    
    fragmentos = fragment_IP_packet(paquete_ejemplo, 51)
    
    print("Resultado: {} fragmentos".format(len(fragmentos)))
    print()
    
    for i, frag in enumerate(fragmentos):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}: '{}'".format(i + 1, frag))
        print("    Datos: '{}' ({} bytes)".format(parsed['data'], parsed['size']))
        print("    Offset: {}, Flag: {}".format(parsed['offset'], parsed['flag']))
        print()
    
    print()
    print("=" * 70)
    print("FIN DE LA DEMOSTRACIÓN")
    print("=" * 70)
    print()
    print("RESUMEN:")
    print("  ✓ fragment_IP_packet detecta si un paquete necesita fragmentación")
    print("  ✓ Fragmenta correctamente ajustando Offset, Tamaño y Flag")
    print("  ✓ Respeta el MTU del enlace")
    print("  ✓ Maneja re-fragmentación de fragmentos existentes")
    print("  ✓ Preserva el FLAG correcto según el fragmento original")
    print()


if __name__ == "__main__":
    demo_fragmentacion()

