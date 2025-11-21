#!/usr/bin/env python3
"""
Tests para la función fragment_IP_packet
"""

from router import fragment_IP_packet, parse_packet, create_packet


def test_no_fragmentation_needed():
    """
    Test 1: Paquete más pequeño que MTU, no necesita fragmentación.
    """
    print("=" * 70)
    print("TEST 1: Paquete menor que MTU - No necesita fragmentación")
    print("=" * 70)
    
    # Crear un paquete pequeño
    packet = "127.0.0.1;8885;010;00000001;00000000;00000005;0;hola!".encode()
    packet_size = len(packet)
    MTU = 100  # MTU grande
    
    print("Paquete: {}".format(packet.decode()))
    print("Tamaño del paquete: {} bytes".format(packet_size))
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragments = fragment_IP_packet(packet, MTU)
    
    print("Número de fragmentos: {}".format(len(fragments)))
    print()
    
    # Verificar que retorna una lista de 1 elemento
    if len(fragments) == 1:
        print("✓ TEST 1 PASADO - Retorna lista de 1 elemento")
        print("  Fragmento: {}".format(fragments[0]))
        return True
    else:
        print("✗ TEST 1 FALLADO - Debería retornar lista de 1 elemento")
        return False


def test_fragmentation_needed_example():
    """
    Test 2: Ejemplo del enunciado - MTU=51, packet_size=53
    """
    print("=" * 70)
    print("TEST 2: Ejemplo del enunciado (MTU=51, packet_size=53)")
    print("=" * 70)
    
    # Ejemplo del enunciado
    packet = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    packet_size = len(packet)
    MTU = 51
    
    print("Paquete: {}".format(packet.decode()))
    print("Tamaño del paquete: {} bytes".format(packet_size))
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragments = fragment_IP_packet(packet, MTU)
    
    print("Número de fragmentos: {}".format(len(fragments)))
    print()
    
    # Mostrar cada fragmento
    for i, frag in enumerate(fragments):
        frag_size = len(frag.encode())
        parsed = parse_packet(frag.encode())
        print("Fragmento {}:".format(i + 1))
        print("  String: {}".format(frag))
        print("  Tamaño: {} bytes".format(frag_size))
        print("  Offset: {}".format(parsed['offset']))
        print("  Size (datos): {}".format(parsed['size']))
        print("  Flag: {}".format(parsed['flag']))
        print("  Data: {}".format(parsed['data']))
        
        # Verificar que el tamaño <= MTU
        if frag_size <= MTU:
            print("  ✓ Tamaño <= MTU")
        else:
            print("  ✗ Tamaño > MTU")
        print()
    
    # Verificaciones
    all_passed = True
    
    # Verificar que hay más de 1 fragmento
    if len(fragments) > 1:
        print("✓ Se crearon múltiples fragmentos ({})".format(len(fragments)))
    else:
        print("✗ Debería haber más de 1 fragmento")
        all_passed = False
    
    # Verificar que todos los fragmentos tienen tamaño <= MTU
    for i, frag in enumerate(fragments):
        if len(frag.encode()) <= MTU:
            continue
        else:
            print("✗ Fragmento {} excede el MTU".format(i + 1))
            all_passed = False
    
    if all([len(f.encode()) <= MTU for f in fragments]):
        print("✓ Todos los fragmentos tienen tamaño <= MTU")
    
    # Verificar flags
    parsed_frags = [parse_packet(f.encode()) for f in fragments]
    if all(parsed_frags[i]['flag'] == 1 for i in range(len(parsed_frags) - 1)):
        print("✓ Todos los fragmentos excepto el último tienen FLAG=1")
    else:
        print("✗ FLAGS incorrectos en fragmentos intermedios")
        all_passed = False
    
    if parsed_frags[-1]['flag'] == 0:
        print("✓ Último fragmento tiene FLAG=0")
    else:
        print("✗ Último fragmento debería tener FLAG=0")
        all_passed = False
    
    # Verificar que se puede reconstruir el mensaje
    reconstructed_data = b""
    for pf in sorted(parsed_frags, key=lambda x: x['offset']):
        reconstructed_data += pf['data'].encode()
    
    original_data = "hola!"
    if reconstructed_data.decode() == original_data:
        print("✓ El mensaje se puede reconstruir correctamente: '{}'".format(reconstructed_data.decode()))
    else:
        print("✗ El mensaje reconstruido no coincide")
        print("  Esperado: '{}'".format(original_data))
        print("  Obtenido: '{}'".format(reconstructed_data.decode()))
        all_passed = False
    
    print()
    if all_passed:
        print("✓ TEST 2 PASADO")
        return True
    else:
        print("✗ TEST 2 FALLADO")
        return False


def test_fragmentation_large_packet():
    """
    Test 3: Paquete grande con MTU pequeño
    """
    print("=" * 70)
    print("TEST 3: Paquete grande con MTU pequeño")
    print("=" * 70)
    
    # Crear un paquete con mensaje largo
    mensaje_largo = "A" * 100  # 100 caracteres
    packet_dict = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 123,
        'offset': 0,
        'size': len(mensaje_largo.encode()),
        'flag': 0,
        'data': mensaje_largo
    }
    
    packet_str = create_packet(packet_dict)
    packet_bytes = packet_str.encode()
    packet_size = len(packet_bytes)
    MTU = 60
    
    print("Mensaje: {} (100 caracteres 'A')".format(mensaje_largo[:20] + "..."))
    print("Tamaño del paquete: {} bytes".format(packet_size))
    print("MTU: {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragments = fragment_IP_packet(packet_bytes, MTU)
    
    print("Número de fragmentos: {}".format(len(fragments)))
    print()
    
    # Verificar cada fragmento
    all_passed = True
    total_data_size = 0
    
    for i, frag in enumerate(fragments):
        frag_size = len(frag.encode())
        parsed = parse_packet(frag.encode())
        total_data_size += parsed['size']
        
        print("Fragmento {}: tamaño={} bytes, offset={}, size={}, flag={}".format(
            i + 1, frag_size, parsed['offset'], parsed['size'], parsed['flag']))
        
        if frag_size > MTU:
            print("  ✗ Excede el MTU")
            all_passed = False
    
    print()
    
    # Verificaciones
    if len(fragments) > 1:
        print("✓ Se crearon múltiples fragmentos ({})".format(len(fragments)))
    else:
        print("✗ Debería haber más de 1 fragmento")
        all_passed = False
    
    if total_data_size == 100:
        print("✓ Tamaño total de datos = 100 bytes (correcto)")
    else:
        print("✗ Tamaño total de datos = {} bytes (esperado: 100)".format(total_data_size))
        all_passed = False
    
    # Reconstruir mensaje
    parsed_frags = [parse_packet(f.encode()) for f in fragments]
    reconstructed_data = b""
    for pf in sorted(parsed_frags, key=lambda x: x['offset']):
        reconstructed_data += pf['data'].encode()
    
    if reconstructed_data.decode() == mensaje_largo:
        print("✓ Mensaje reconstruido correctamente")
    else:
        print("✗ Mensaje reconstruido incorrectamente")
        all_passed = False
    
    print()
    if all_passed:
        print("✓ TEST 3 PASADO")
        return True
    else:
        print("✗ TEST 3 FALLADO")
        return False


def test_refragmentation_with_flag_1():
    """
    Test 4: Re-fragmentar un fragmento que tiene FLAG=1
    Todos los nuevos fragmentos deben tener FLAG=1
    """
    print("=" * 70)
    print("TEST 4: Re-fragmentación de fragmento con FLAG=1")
    print("=" * 70)
    
    # Crear un fragmento con FLAG=1 (no es el último)
    fragment_dict = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 999,
        'offset': 0,
        'size': 50,
        'flag': 1,  # Hay más fragmentos después
        'data': 'X' * 50
    }
    
    fragment_str = create_packet(fragment_dict)
    fragment_bytes = fragment_str.encode()
    fragment_size = len(fragment_bytes)
    MTU = 60
    
    print("Fragmento original (FLAG=1):")
    print("  Tamaño: {} bytes".format(fragment_size))
    print("  Datos: {} (50 caracteres 'X')".format('X' * 10 + "..."))
    print("  MTU para re-fragmentar: {} bytes".format(MTU))
    print()
    
    # Re-fragmentar
    new_fragments = fragment_IP_packet(fragment_bytes, MTU)
    
    print("Número de sub-fragmentos: {}".format(len(new_fragments)))
    print()
    
    # Verificar que todos tienen FLAG=1
    all_passed = True
    
    for i, frag in enumerate(new_fragments):
        parsed = parse_packet(frag.encode())
        print("Sub-fragmento {}: offset={}, size={}, flag={}".format(
            i + 1, parsed['offset'], parsed['size'], parsed['flag']))
        
        if parsed['flag'] != 1:
            print("  ✗ Debería tener FLAG=1")
            all_passed = False
        else:
            print("  ✓ FLAG=1 (correcto)")
    
    print()
    
    if all([parse_packet(f.encode())['flag'] == 1 for f in new_fragments]):
        print("✓ Todos los sub-fragmentos tienen FLAG=1")
    else:
        print("✗ Algún sub-fragmento no tiene FLAG=1")
        all_passed = False
    
    print()
    if all_passed:
        print("✓ TEST 4 PASADO")
        return True
    else:
        print("✗ TEST 4 FALLADO")
        return False


def test_refragmentation_with_flag_0():
    """
    Test 5: Re-fragmentar un fragmento que tiene FLAG=0
    Solo el último nuevo fragmento debe tener FLAG=0, el resto FLAG=1
    """
    print("=" * 70)
    print("TEST 5: Re-fragmentación de fragmento con FLAG=0")
    print("=" * 70)
    
    # Crear un fragmento con FLAG=0 (es el último)
    fragment_dict = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 888,
        'offset': 100,
        'size': 50,
        'flag': 0,  # Este es el último fragmento
        'data': 'Y' * 50
    }
    
    fragment_str = create_packet(fragment_dict)
    fragment_bytes = fragment_str.encode()
    fragment_size = len(fragment_bytes)
    MTU = 60
    
    print("Fragmento original (FLAG=0):")
    print("  Tamaño: {} bytes".format(fragment_size))
    print("  Offset: 100")
    print("  Datos: {} (50 caracteres 'Y')".format('Y' * 10 + "..."))
    print("  MTU para re-fragmentar: {} bytes".format(MTU))
    print()
    
    # Re-fragmentar
    new_fragments = fragment_IP_packet(fragment_bytes, MTU)
    
    print("Número de sub-fragmentos: {}".format(len(new_fragments)))
    print()
    
    # Verificar flags
    all_passed = True
    
    for i, frag in enumerate(new_fragments):
        parsed = parse_packet(frag.encode())
        is_last = (i == len(new_fragments) - 1)
        expected_flag = 0 if is_last else 1
        
        print("Sub-fragmento {}: offset={}, size={}, flag={} (esperado: {})".format(
            i + 1, parsed['offset'], parsed['size'], parsed['flag'], expected_flag))
        
        if parsed['flag'] != expected_flag:
            print("  ✗ FLAG incorrecto")
            all_passed = False
        else:
            print("  ✓ FLAG correcto")
    
    print()
    
    parsed_frags = [parse_packet(f.encode()) for f in new_fragments]
    
    # Verificar que todos excepto el último tienen FLAG=1
    if all(parsed_frags[i]['flag'] == 1 for i in range(len(parsed_frags) - 1)):
        print("✓ Todos los sub-fragmentos excepto el último tienen FLAG=1")
    else:
        print("✗ FLAGS incorrectos en sub-fragmentos intermedios")
        all_passed = False
    
    # Verificar que el último tiene FLAG=0
    if parsed_frags[-1]['flag'] == 0:
        print("✓ Último sub-fragmento tiene FLAG=0")
    else:
        print("✗ Último sub-fragmento debería tener FLAG=0")
        all_passed = False
    
    print()
    if all_passed:
        print("✓ TEST 5 PASADO")
        return True
    else:
        print("✗ TEST 5 FALLADO")
        return False


def main():
    print("\n")
    print("#" * 70)
    print("# TESTS DE LA FUNCIÓN fragment_IP_packet")
    print("#" * 70)
    print("\n")
    
    results = []
    
    # Ejecutar tests
    results.append(("Test 1: No fragmentación", test_no_fragmentation_needed()))
    print("\n")
    
    results.append(("Test 2: Ejemplo del enunciado", test_fragmentation_needed_example()))
    print("\n")
    
    results.append(("Test 3: Paquete grande", test_fragmentation_large_packet()))
    print("\n")
    
    results.append(("Test 4: Re-frag FLAG=1", test_refragmentation_with_flag_1()))
    print("\n")
    
    results.append(("Test 5: Re-frag FLAG=0", test_refragmentation_with_flag_0()))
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

