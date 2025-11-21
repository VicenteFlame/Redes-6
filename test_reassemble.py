#!/usr/bin/env python3
"""
Tests para la función reassemble_IP_packet y la integración con fragment_IP_packet
"""

from router import fragment_IP_packet, reassemble_IP_packet, parse_packet, create_packet


def test_fragment_and_reassemble():
    """
    Test principal: Fragmentar y re-ensamblar un paquete.
    """
    print("=" * 70)
    print("TEST 1: Fragmentar y Re-ensamblar")
    print("=" * 70)
    print()
    
    # Crear un paquete de prueba
    IP_packet_v1 = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    MTU = 51
    
    print("Paquete original:")
    print("  {}".format(IP_packet_v1.decode()))
    print("  Tamaño: {} bytes".format(len(IP_packet_v1)))
    print()
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("Fragmentación:")
    print("  Número de fragmentos: {}".format(len(fragment_list)))
    for i, frag in enumerate(fragment_list):
        print("  Fragmento {}: {}".format(i + 1, frag))
    print()
    
    # Re-ensamblar
    IP_packet_v2_str = reassemble_IP_packet(fragment_list)
    
    if IP_packet_v2_str is None:
        print("✗ reassemble_IP_packet retornó None")
        return False
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("Paquete re-ensamblado:")
    print("  {}".format(IP_packet_v2.decode()))
    print("  Tamaño: {} bytes".format(len(IP_packet_v2)))
    print()
    
    # Verificar
    resultado = (IP_packet_v1 == IP_packet_v2)
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 1 PASADO")
        return True
    else:
        print("✗ TEST 1 FALLADO")
        print("  Original:     {}".format(IP_packet_v1.decode()))
        print("  Re-ensamblado: {}".format(IP_packet_v2.decode()))
        return False


def test_complete_packet_no_fragmentation():
    """
    Test 2: Paquete completo sin fragmentar (lista de 1 elemento).
    """
    print("=" * 70)
    print("TEST 2: Paquete completo (sin fragmentar)")
    print("=" * 70)
    print()
    
    # Crear un paquete completo
    packet = "127.0.0.1;8885;010;00000001;00000000;00000005;0;hola!".encode()
    MTU = 100  # MTU grande, no necesita fragmentar
    
    print("Paquete: {}".format(packet.decode()))
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar (debería retornar lista de 1 elemento)
    fragment_list = fragment_IP_packet(packet, MTU)
    
    print("Número de fragmentos: {}".format(len(fragment_list)))
    print()
    
    # Re-ensamblar
    reassembled = reassemble_IP_packet(fragment_list)
    
    if reassembled is None:
        print("✗ reassemble_IP_packet retornó None")
        return False
    
    # Verificar
    resultado = (packet.decode() == reassembled)
    print("¿Paquete original == Paquete re-ensamblado? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 2 PASADO - Paquete completo reconocido correctamente")
        return True
    else:
        print("✗ TEST 2 FALLADO")
        return False


def test_incomplete_fragment_list():
    """
    Test 3: Lista incompleta de fragmentos (debería retornar None).
    """
    print("=" * 70)
    print("TEST 3: Lista incompleta de fragmentos")
    print("=" * 70)
    print()
    
    # Crear fragmentos pero solo pasar algunos
    packet = "127.0.0.1;8885;010;00000001;00000000;00000050;0;{}".format("X" * 50).encode()
    MTU = 60
    
    # Fragmentar
    fragment_list = fragment_IP_packet(packet, MTU)
    
    print("Fragmentos totales: {}".format(len(fragment_list)))
    print()
    
    # Pasar solo algunos fragmentos (lista incompleta)
    incomplete_list = fragment_list[:2]  # Solo los primeros 2 fragmentos
    
    print("Lista incompleta: {} fragmentos (falta el último)".format(len(incomplete_list)))
    print()
    
    # Intentar re-ensamblar
    reassembled = reassemble_IP_packet(incomplete_list)
    
    print("Resultado de reassemble_IP_packet: {}".format(reassembled))
    print()
    
    if reassembled is None:
        print("✓ TEST 3 PASADO - Lista incompleta detectada correctamente")
        return True
    else:
        print("✗ TEST 3 FALLADO - Debería retornar None para lista incompleta")
        return False


def test_single_fragment_incomplete():
    """
    Test 4: Un solo fragmento con FLAG=1 (incompleto).
    """
    print("=" * 70)
    print("TEST 4: Fragmento único incompleto (FLAG=1)")
    print("=" * 70)
    print()
    
    # Crear un fragmento con FLAG=1 (indica que hay más fragmentos)
    fragment = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 999,
        'offset': 0,
        'size': 10,
        'flag': 1,  # Hay más fragmentos
        'data': 'Fragmento1'
    })
    
    print("Fragmento: {}".format(fragment))
    parsed = parse_packet(fragment.encode())
    print("  Offset: {}, Flag: {}".format(parsed['offset'], parsed['flag']))
    print()
    
    # Intentar re-ensamblar con solo este fragmento
    reassembled = reassemble_IP_packet([fragment])
    
    print("Resultado de reassemble_IP_packet: {}".format(reassembled))
    print()
    
    if reassembled is None:
        print("✓ TEST 4 PASADO - Fragmento incompleto detectado")
        return True
    else:
        print("✗ TEST 4 FALLADO - Debería retornar None")
        return False


def test_large_packet():
    """
    Test 5: Paquete grande con muchos fragmentos.
    """
    print("=" * 70)
    print("TEST 5: Paquete grande con muchos fragmentos")
    print("=" * 70)
    print()
    
    # Crear un paquete con mensaje largo
    mensaje_largo = "A" * 100
    IP_packet_v1 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 123,
        'offset': 0,
        'size': len(mensaje_largo.encode()),
        'flag': 0,
        'data': mensaje_largo
    }).encode()
    
    MTU = 60
    
    print("Paquete original:")
    print("  Mensaje: {} (100 caracteres 'A')".format(mensaje_largo[:20] + "..."))
    print("  Tamaño: {} bytes".format(len(IP_packet_v1)))
    print()
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("Número de fragmentos: {}".format(len(fragment_list)))
    print()
    
    # Re-ensamblar
    IP_packet_v2_str = reassemble_IP_packet(fragment_list)
    
    if IP_packet_v2_str is None:
        print("✗ reassemble_IP_packet retornó None")
        return False
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    # Verificar
    resultado = (IP_packet_v1 == IP_packet_v2)
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 5 PASADO")
        return True
    else:
        print("✗ TEST 5 FALLADO")
        return False


def test_unordered_fragments():
    """
    Test 6: Fragmentos desordenados (debe ordenarlos por offset).
    """
    print("=" * 70)
    print("TEST 6: Fragmentos desordenados")
    print("=" * 70)
    print()
    
    # Crear un paquete y fragmentarlo
    IP_packet_v1 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 456,
        'offset': 0,
        'size': 50,
        'flag': 0,
        'data': 'X' * 50
    }).encode()
    
    MTU = 60
    
    # Fragmentar
    fragment_list = fragment_IP_packet(IP_packet_v1, MTU)
    
    print("Número de fragmentos: {}".format(len(fragment_list)))
    print()
    
    # Desordenar la lista
    import random
    disordered_list = fragment_list.copy()
    random.shuffle(disordered_list)
    
    print("Orden original de offsets:")
    for i, frag in enumerate(fragment_list):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}: offset={}".format(i + 1, parsed['offset']))
    
    print()
    print("Orden desordenado de offsets:")
    for i, frag in enumerate(disordered_list):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}: offset={}".format(i + 1, parsed['offset']))
    
    print()
    
    # Re-ensamblar con lista desordenada
    IP_packet_v2_str = reassemble_IP_packet(disordered_list)
    
    if IP_packet_v2_str is None:
        print("✗ reassemble_IP_packet retornó None")
        return False
    
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    # Verificar
    resultado = (IP_packet_v1 == IP_packet_v2)
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 6 PASADO - Fragmentos ordenados correctamente")
        return True
    else:
        print("✗ TEST 6 FALLADO")
        return False


def main():
    print("\n")
    print("#" * 70)
    print("# TESTS DE REASSEMBLE_IP_PACKET")
    print("#" * 70)
    print("\n")
    
    results = []
    
    # Ejecutar tests
    results.append(("Test 1: Fragmentar y re-ensamblar", test_fragment_and_reassemble()))
    print("\n")
    
    results.append(("Test 2: Paquete completo", test_complete_packet_no_fragmentation()))
    print("\n")
    
    results.append(("Test 3: Lista incompleta", test_incomplete_fragment_list()))
    print("\n")
    
    results.append(("Test 4: Fragmento único incompleto", test_single_fragment_incomplete()))
    print("\n")
    
    results.append(("Test 5: Paquete grande", test_large_packet()))
    print("\n")
    
    results.append(("Test 6: Fragmentos desordenados", test_unordered_fragments()))
    print("\n")
    
    # Resumen
    print("=" * 70)
    print("RESUMEN DE TESTS")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASADO" if result else "✗ FALLADO"
        print("{}: {}".format(name, status))
    
    print()
    print("Total: {}/{} tests pasados".format(passed, total))
    print("=" * 70)
    print()
    
    if passed == total:
        print("¡TODOS LOS TESTS PASARON! ✓")
    else:
        print("Algunos tests fallaron. ✗")
    print()


if __name__ == "__main__":
    main()

