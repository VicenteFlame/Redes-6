#!/usr/bin/env python3
"""
Test exacto solicitado en el enunciado de la actividad.
"""

from router import fragment_IP_packet, reassemble_IP_packet, create_packet


def test_ejemplo_1():
    """
    Test con el ejemplo del enunciado: MTU=51, paquete de 53 bytes
    """
    print("=" * 70)
    print("TEST 1: Ejemplo del enunciado (MTU=51)")
    print("=" * 70)
    print()
    
    IP_packet_v1 = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    MTU = 51
    
    print("IP_packet_v1 = {}".format(IP_packet_v1.decode()))
    print("MTU = {}".format(MTU))
    print()
    
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("fragment_list = fragment_IP_packet(IP_packet_v1, MTU)")
    print("  Número de fragmentos: {}".format(len(fragment_list)))
    for i, frag in enumerate(fragment_list):
        print("  [{}] {}".format(i, frag))
    print()
    
    IP_packet_v2_str = reassemble_IP_packet(fragment_list)
    
    print("IP_packet_v2_str = reassemble_IP_packet(fragment_list)")
    print("  {}".format(IP_packet_v2_str))
    print()
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("IP_packet_v2 = IP_packet_v2_str.encode()")
    print("  {}".format(IP_packet_v2))
    print()
    
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(IP_packet_v1 == IP_packet_v2))
    print()
    
    return IP_packet_v1 == IP_packet_v2


def test_ejemplo_2():
    """
    Test con MTU más pequeño
    """
    print("=" * 70)
    print("TEST 2: MTU muy restrictivo (MTU=55)")
    print("=" * 70)
    print()
    
    # Crear un paquete con mensaje más largo
    IP_packet_v1 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 15,
        'id': 999,
        'offset': 0,
        'size': 20,
        'flag': 0,
        'data': 'Mensaje de prueba!!!'.encode().decode()
    }).encode()
    
    MTU = 55
    
    print("IP_packet_v1 = {}".format(IP_packet_v1.decode()))
    print("MTU = {}".format(MTU))
    print()
    
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("fragment_list = fragment_IP_packet(IP_packet_v1, MTU)")
    print("  Número de fragmentos: {}".format(len(fragment_list)))
    for i, frag in enumerate(fragment_list):
        print("  [{}] {}".format(i, frag[:60] + "..." if len(frag) > 60 else frag))
    print()
    
    IP_packet_v2_str = reassemble_IP_packet(fragment_list)
    
    print("IP_packet_v2_str = reassemble_IP_packet(fragment_list)")
    print("  {}".format(IP_packet_v2_str))
    print()
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("IP_packet_v2 = IP_packet_v2_str.encode()")
    print()
    
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(IP_packet_v1 == IP_packet_v2))
    print()
    
    return IP_packet_v1 == IP_packet_v2


def test_ejemplo_3():
    """
    Test con paquete grande
    """
    print("=" * 70)
    print("TEST 3: Paquete grande (100 bytes de datos, MTU=70)")
    print("=" * 70)
    print()
    
    mensaje = "A" * 100
    IP_packet_v1 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 12345,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    }).encode()
    
    MTU = 70
    
    print("IP_packet_v1: Mensaje de {} bytes (100 'A's)".format(len(mensaje.encode())))
    print("MTU = {}".format(MTU))
    print()
    
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("fragment_list = fragment_IP_packet(IP_packet_v1, MTU)")
    print("  Número de fragmentos: {}".format(len(fragment_list)))
    print()
    
    IP_packet_v2_str = reassemble_IP_packet(fragment_list)
    
    print("IP_packet_v2_str = reassemble_IP_packet(fragment_list)")
    print()
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("IP_packet_v2 = IP_packet_v2_str.encode()")
    print()
    
    resultado = (IP_packet_v1 == IP_packet_v2)
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    
    if resultado:
        print("✓ Paquete grande fragmentado y re-ensamblado correctamente")
    print()
    
    return resultado


def main():
    """
    Ejecuta los tests en el formato solicitado en el enunciado.
    """
    print()
    print("#" * 70)
    print("# TEST SOLICITADO EN EL ENUNCIADO")
    print("# fragment_IP_packet + reassemble_IP_packet")
    print("#" * 70)
    print()
    print("Formato del test:")
    print("  fragment_list = fragment_IP_packet(IP_packet_v1, MTU)")
    print("  IP_packet_v2_str = reassemble_IP_packet(fragment_list)")
    print("  IP_packet_v2 = IP_packet_v2_str.encode()")
    print("  print('IP_packet_v1 == IP_packet_v2 ? {}'.format(...))")
    print()
    print()
    
    # Ejecutar tests
    results = []
    
    results.append(test_ejemplo_1())
    results.append(test_ejemplo_2())
    results.append(test_ejemplo_3())
    
    # Resumen
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print()
    
    for i, result in enumerate(results):
        status = "✓ PASADO" if result else "✗ FALLADO"
        print("Test {}: {}".format(i + 1, status))
    
    print()
    
    if all(results):
        print("¡TODOS LOS TESTS PASARON! ✓")
        print()
        print("Conclusión:")
        print("  - fragment_IP_packet fragmenta correctamente")
        print("  - reassemble_IP_packet re-ensambla correctamente")
        print("  - IP_packet_v1 == IP_packet_v2 en todos los casos")
    else:
        print("Algunos tests fallaron. ✗")
    
    print()


if __name__ == "__main__":
    main()

