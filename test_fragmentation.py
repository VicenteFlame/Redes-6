#!/usr/bin/env python3
"""
Script de prueba para verificar las funciones parse_packet y create_packet
con soporte para fragmentación IP.
"""

from router import parse_packet, create_packet, format_number


def test_basic_packet():
    """
    Test básico: Verifica que un paquete puede ser parseado y recreado correctamente.
    """
    print("=" * 70)
    print("TEST 1: Paquete básico")
    print("=" * 70)
    
    # Crear un paquete de prueba con el nuevo formato
    # Formato: IP;Puerto;TTL;ID;Offset;Tamaño;FLAG;mensaje
    IP_packet_v1 = "127.0.0.1;8881;010;00000001;00000000;00000004;0;hola".encode()
    
    print("Paquete original (v1):")
    print("  Bytes: {}".format(IP_packet_v1))
    print("  String: {}".format(IP_packet_v1.decode()))
    print()
    
    # Parsear el paquete
    parsed_IP_packet = parse_packet(IP_packet_v1)
    
    print("Paquete parseado:")
    for key, value in parsed_IP_packet.items():
        print("  {}: {}".format(key, value))
    print()
    
    # Recrear el paquete
    IP_packet_v2_str = create_packet(parsed_IP_packet)
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("Paquete recreado (v2):")
    print("  Bytes: {}".format(IP_packet_v2))
    print("  String: {}".format(IP_packet_v2.decode()))
    print()
    
    # Verificar que son iguales
    resultado = IP_packet_v1 == IP_packet_v2
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 1 PASADO")
    else:
        print("✗ TEST 1 FALLADO")
    print()
    
    return resultado


def test_fragment_packet():
    """
    Test con fragmento: Verifica un paquete fragmentado con valores más complejos.
    """
    print("=" * 70)
    print("TEST 2: Paquete fragmentado")
    print("=" * 70)
    
    # Crear un paquete fragmentado de prueba
    # Este sería el segundo fragmento (flag=1, offset > 0)
    IP_packet_v1 = "127.0.0.1;8885;015;00000042;00000100;00000050;1;Este es un fragmento de mensaje".encode()
    
    print("Paquete original (v1):")
    print("  String: {}".format(IP_packet_v1.decode()))
    print()
    
    # Parsear el paquete
    parsed_IP_packet = parse_packet(IP_packet_v1)
    
    print("Paquete parseado:")
    for key, value in parsed_IP_packet.items():
        print("  {}: {}".format(key, value))
    print()
    
    # Verificar valores específicos
    print("Verificaciones:")
    print("  - ID = 42: {}".format(parsed_IP_packet['id'] == 42))
    print("  - Offset = 100: {}".format(parsed_IP_packet['offset'] == 100))
    print("  - Size = 50: {}".format(parsed_IP_packet['size'] == 50))
    print("  - Flag = 1 (más fragmentos): {}".format(parsed_IP_packet['flag'] == 1))
    print("  - TTL = 15: {}".format(parsed_IP_packet['ttl'] == 15))
    print("  - Puerto = 8885: {}".format(parsed_IP_packet['dest_port'] == 8885))
    print()
    
    # Recrear el paquete
    IP_packet_v2_str = create_packet(parsed_IP_packet)
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    print("Paquete recreado (v2):")
    print("  String: {}".format(IP_packet_v2.decode()))
    print()
    
    # Verificar que son iguales
    resultado = IP_packet_v1 == IP_packet_v2
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 2 PASADO")
    else:
        print("✗ TEST 2 FALLADO")
    print()
    
    return resultado


def test_format_number():
    """
    Test de la función auxiliar format_number.
    """
    print("=" * 70)
    print("TEST 3: Función format_number")
    print("=" * 70)
    
    tests = [
        (42, 8, "00000042"),
        (1, 8, "00000001"),
        (300, 8, "00000300"),
        (10, 3, "010"),
        (5, 3, "005"),
        (100, 3, "100"),
        (8881, 4, "8881"),
        (999, 4, "0999"),
    ]
    
    all_passed = True
    
    for num, digits, expected in tests:
        result = format_number(num, digits)
        passed = result == expected
        all_passed = all_passed and passed
        
        status = "✓" if passed else "✗"
        print("{} format_number({}, {}) = '{}' (esperado: '{}')".format(
            status, num, digits, result, expected))
    
    print()
    if all_passed:
        print("✓ TEST 3 PASADO")
    else:
        print("✗ TEST 3 FALLADO")
    print()
    
    return all_passed


def test_large_message():
    """
    Test con mensaje largo: Verifica que los mensajes largos se manejan correctamente.
    """
    print("=" * 70)
    print("TEST 4: Mensaje largo")
    print("=" * 70)
    
    # Crear un mensaje largo (más de 100 caracteres)
    mensaje_largo = "A" * 250
    tamaño_mensaje = len(mensaje_largo.encode())
    
    IP_packet_v1 = "127.0.0.1;9999;100;12345678;00000000;{};0;{}".format(
        format_number(tamaño_mensaje, 8), mensaje_largo).encode()
    
    print("Paquete con mensaje de {} bytes".format(tamaño_mensaje))
    print()
    
    # Parsear el paquete
    parsed_IP_packet = parse_packet(IP_packet_v1)
    
    print("Información del paquete parseado:")
    print("  - Tamaño reportado en header: {}".format(parsed_IP_packet['size']))
    print("  - Tamaño real del mensaje: {}".format(len(parsed_IP_packet['data'].encode())))
    print("  - Longitud del mensaje: {} caracteres".format(len(parsed_IP_packet['data'])))
    print()
    
    # Recrear el paquete
    IP_packet_v2_str = create_packet(parsed_IP_packet)
    IP_packet_v2 = IP_packet_v2_str.encode()
    
    # Verificar que son iguales
    resultado = IP_packet_v1 == IP_packet_v2
    print("IP_packet_v1 == IP_packet_v2 ? {}".format(resultado))
    print()
    
    if resultado:
        print("✓ TEST 4 PASADO")
    else:
        print("✗ TEST 4 FALLADO")
    print()
    
    return resultado


def main():
    """
    Ejecuta todos los tests.
    """
    print("\n")
    print("#" * 70)
    print("# TESTS DE FRAGMENTACIÓN IP")
    print("#" * 70)
    print("\n")
    
    results = []
    
    # Ejecutar tests
    results.append(("Test 1: Paquete básico", test_basic_packet()))
    results.append(("Test 2: Paquete fragmentado", test_fragment_packet()))
    results.append(("Test 3: format_number", test_format_number()))
    results.append(("Test 4: Mensaje largo", test_large_message()))
    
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

