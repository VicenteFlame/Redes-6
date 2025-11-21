#!/usr/bin/env python3
"""
Test para verificar que los paquetes con el nuevo formato se crean correctamente.
"""

from router import parse_packet, create_packet, format_number


def test_packet_creation_and_parsing():
    """
    Test completo de creación y parseo de paquetes.
    """
    print("=" * 70)
    print("TEST: Creación y parseo de paquetes con nuevo formato")
    print("=" * 70)
    print()
    
    # Test 1: Paquete simple
    print("1. Paquete simple:")
    packet1 = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 1,
        'offset': 0,
        'size': 10,
        'flag': 0,
        'data': 'Hola Mundo'
    }
    
    packet1_str = create_packet(packet1)
    print("   Creado: {}".format(packet1_str))
    
    # Verificar formato
    expected_format = "127.0.0.1;8885;010;00000001;00000000;00000010;0;Hola Mundo"
    if packet1_str == expected_format:
        print("   ✓ Formato correcto")
    else:
        print("   ✗ Formato incorrecto")
        print("   Esperado: {}".format(expected_format))
    
    # Parsear de vuelta
    parsed1 = parse_packet(packet1_str.encode())
    print("   Parseado: {}".format(parsed1))
    
    # Verificar que es el mismo
    if (parsed1['dest_port'] == packet1['dest_port'] and
        parsed1['ttl'] == packet1['ttl'] and
        parsed1['id'] == packet1['id'] and
        parsed1['offset'] == packet1['offset'] and
        parsed1['size'] == packet1['size'] and
        parsed1['flag'] == packet1['flag'] and
        parsed1['data'] == packet1['data']):
        print("   ✓ Parseo correcto\n")
        test1_passed = True
    else:
        print("   ✗ Parseo incorrecto\n")
        test1_passed = False
    
    # Test 2: Paquete fragmentado
    print("2. Paquete fragmentado (fragmento 2 de 3):")
    packet2 = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8883,
        'ttl': 15,
        'id': 42,
        'offset': 100,
        'size': 50,
        'flag': 1,  # Hay más fragmentos
        'data': 'Este es el segundo fragmento'
    }
    
    packet2_str = create_packet(packet2)
    print("   Creado: {}".format(packet2_str))
    
    # Verificar campos importantes
    if (';8883;' in packet2_str and
        ';015;' in packet2_str and
        ';00000042;' in packet2_str and
        ';00000100;' in packet2_str and
        ';00000050;' in packet2_str and
        ';1;' in packet2_str):
        print("   ✓ Todos los campos presentes con formato correcto")
        test2_passed = True
    else:
        print("   ✗ Algún campo tiene formato incorrecto")
        test2_passed = False
    
    # Parsear
    parsed2 = parse_packet(packet2_str.encode())
    if (parsed2['id'] == 42 and
        parsed2['offset'] == 100 and
        parsed2['size'] == 50 and
        parsed2['flag'] == 1):
        print("   ✓ Parseo correcto\n")
    else:
        print("   ✗ Parseo incorrecto\n")
        test2_passed = False
    
    # Test 3: Verificar tamaño del header
    print("3. Verificar tamaño del header:")
    packet3_str = create_packet(packet1)
    # El header es todo antes del último ';'
    parts = packet3_str.rsplit(';', 1)
    header = parts[0] + ';'
    data = parts[1]
    
    print("   Header: {}".format(header))
    print("   Longitud del header: {} bytes".format(len(header.encode())))
    print("   Datos: {}".format(data))
    print("   Longitud de datos: {} bytes".format(len(data.encode())))
    
    # Verificar que el header tiene la estructura correcta
    header_parts = header.rstrip(';').split(';')
    if len(header_parts) == 7:
        print("   ✓ Header tiene 7 campos (correcto)\n")
        test3_passed = True
    else:
        print("   ✗ Header no tiene 7 campos\n")
        test3_passed = False
    
    # Test 4: Verificar formato de números
    print("4. Verificar formato de números con ceros a la izquierda:")
    tests = [
        (1, 8, "00000001"),
        (42, 8, "00000042"),
        (1000, 8, "00001000"),
        (5, 3, "005"),
        (10, 3, "010"),
        (100, 3, "100"),
        (8881, 4, "8881"),
        (123, 4, "0123"),
    ]
    
    all_number_tests_passed = True
    for num, digits, expected in tests:
        result = format_number(num, digits)
        passed = result == expected
        status = "✓" if passed else "✗"
        print("   {} format_number({}, {}) = '{}' (esperado: '{}')".format(
            status, num, digits, result, expected))
        all_number_tests_passed = all_number_tests_passed and passed
    
    if all_number_tests_passed:
        print("   ✓ Todos los formatos numéricos correctos\n")
    else:
        print("   ✗ Algún formato numérico incorrecto\n")
    
    # Resumen
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print("Test 1 (Paquete simple): {}".format("✓ PASADO" if test1_passed else "✗ FALLADO"))
    print("Test 2 (Paquete fragmentado): {}".format("✓ PASADO" if test2_passed else "✗ FALLADO"))
    print("Test 3 (Tamaño header): {}".format("✓ PASADO" if test3_passed else "✗ FALLADO"))
    print("Test 4 (Formato números): {}".format("✓ PASADO" if all_number_tests_passed else "✗ FALLADO"))
    print()
    
    if test1_passed and test2_passed and test3_passed and all_number_tests_passed:
        print("¡TODOS LOS TESTS PASARON! ✓")
        print()
        print("El nuevo formato de paquetes está funcionando correctamente:")
        print("  ✓ Formato: IP;Puerto;TTL;ID;Offset;Tamaño;FLAG;mensaje")
        print("  ✓ Puerto: 4 dígitos")
        print("  ✓ TTL: 3 dígitos")
        print("  ✓ ID: 8 dígitos")
        print("  ✓ Offset: 8 dígitos")
        print("  ✓ Tamaño: 8 dígitos")
        print("  ✓ FLAG: 1 dígito")
        return True
    else:
        print("ALGUNOS TESTS FALLARON ✗")
        return False


if __name__ == "__main__":
    print("\n")
    print("#" * 70)
    print("# VERIFICACIÓN DEL FORMATO DE PAQUETES CON FRAGMENTACIÓN")
    print("#" * 70)
    print("\n")
    
    success = test_packet_creation_and_parsing()
    
    print("\n")

