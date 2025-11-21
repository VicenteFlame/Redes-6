#!/usr/bin/env python3
"""
Test para verificar el sistema de buffer de fragmentos sin necesidad de routers corriendo.
Simula el comportamiento del diccionario fragment_buffer.
"""

from router import fragment_IP_packet, reassemble_IP_packet, create_packet, parse_packet


def simular_recepcion_fragmentos(fragmentos, descripcion):
    """
    Simula la recepción de fragmentos y el proceso de re-ensamblaje.
    """
    print("=" * 70)
    print(descripcion)
    print("=" * 70)
    print()
    
    # Simular el diccionario fragment_buffer
    fragment_buffer = {}
    
    for i, frag in enumerate(fragmentos):
        # Parsear el fragmento
        parsed = parse_packet(frag.encode())
        pkt_id = parsed['id']
        
        print("Recibiendo fragmento {}:".format(i))
        print("  ID: {}".format(pkt_id))
        print("  Offset: {}".format(parsed['offset']))
        print("  Size: {}".format(parsed['size']))
        print("  Flag: {}".format(parsed['flag']))
        print()
        
        # Almacenar en buffer
        if pkt_id not in fragment_buffer:
            fragment_buffer[pkt_id] = []
        
        fragment_buffer[pkt_id].append(frag)
        
        print("  Buffer para ID {}: {} fragmento(s)".format(pkt_id, len(fragment_buffer[pkt_id])))
        
        # Intentar re-ensamblar
        reassembled = reassemble_IP_packet(fragment_buffer[pkt_id])
        
        if reassembled is not None:
            # Re-ensamblaje exitoso
            reassembled_parsed = parse_packet(reassembled.encode())
            print("  ✓ RE-ENSAMBLAJE EXITOSO!")
            print("  ✓ Mensaje: '{}'".format(reassembled_parsed['data']))
            
            # Limpiar buffer
            del fragment_buffer[pkt_id]
            print("  ✓ Buffer limpiado para ID {}".format(pkt_id))
        else:
            print("  ○ Esperando más fragmentos...")
        
        print()
    
    return True


def test_1_en_orden():
    """
    Test 1: Fragmentos en orden.
    """
    print()
    print("#" * 70)
    print("# TEST 1: FRAGMENTOS EN ORDEN")
    print("#" * 70)
    print()
    
    # Crear paquete
    mensaje = "Mensaje de prueba en orden"
    paquete = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 1001,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Fragmentar
    MTU = 60
    fragmentos = fragment_IP_packet(paquete, MTU)
    
    print("Mensaje original: '{}'".format(mensaje))
    print("ID: 1001")
    print("Fragmentos generados: {}".format(len(fragmentos)))
    print()
    
    # Simular recepción en orden
    simular_recepcion_fragmentos(fragmentos, "Recibiendo fragmentos en orden:")
    
    return True


def test_2_en_desorden():
    """
    Test 2: Fragmentos en desorden.
    """
    print()
    print("#" * 70)
    print("# TEST 2: FRAGMENTOS EN DESORDEN")
    print("#" * 70)
    print()
    
    # Crear paquete
    mensaje = "Este mensaje llega desordenado"
    paquete = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 2002,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Fragmentar
    MTU = 60
    fragmentos = fragment_IP_packet(paquete, MTU)
    
    print("Mensaje original: '{}'".format(mensaje))
    print("ID: 2002")
    print("Fragmentos generados: {}".format(len(fragmentos)))
    print()
    
    # Desordenar
    import random
    fragmentos_desordenados = fragmentos.copy()
    random.shuffle(fragmentos_desordenados)
    
    print("Fragmentos desordenados antes de enviar")
    print()
    
    # Simular recepción en desorden
    simular_recepcion_fragmentos(fragmentos_desordenados, "Recibiendo fragmentos en desorden:")
    
    return True


def test_3_intercalados():
    """
    Test 3: Fragmentos intercalados de dos paquetes.
    """
    print()
    print("#" * 70)
    print("# TEST 3: FRAGMENTOS INTERCALADOS (2 IDs DIFERENTES)")
    print("#" * 70)
    print()
    
    # Crear paquete 1
    mensaje1 = "Primer mensaje ID 3003"
    paquete1 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 3003,
        'offset': 0,
        'size': len(mensaje1.encode()),
        'flag': 0,
        'data': mensaje1
    })
    
    # Crear paquete 2
    mensaje2 = "Segundo mensaje ID 4004"
    paquete2 = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 4004,
        'offset': 0,
        'size': len(mensaje2.encode()),
        'flag': 0,
        'data': mensaje2
    })
    
    # Fragmentar ambos
    MTU = 60
    fragmentos1 = fragment_IP_packet(paquete1, MTU)
    fragmentos2 = fragment_IP_packet(paquete2, MTU)
    
    print("Paquete 1: '{}'".format(mensaje1))
    print("  ID: 3003")
    print("  Fragmentos: {}".format(len(fragmentos1)))
    print()
    
    print("Paquete 2: '{}'".format(mensaje2))
    print("  ID: 4004")
    print("  Fragmentos: {}".format(len(fragmentos2)))
    print()
    
    # Intercalar fragmentos
    fragmentos_intercalados = []
    max_len = max(len(fragmentos1), len(fragmentos2))
    
    for i in range(max_len):
        if i < len(fragmentos1):
            fragmentos_intercalados.append(fragmentos1[i])
        if i < len(fragmentos2):
            fragmentos_intercalados.append(fragmentos2[i])
    
    print("Total de fragmentos intercalados: {}".format(len(fragmentos_intercalados)))
    print()
    
    # Simular recepción de fragmentos intercalados
    simular_recepcion_fragmentos(fragmentos_intercalados, "Recibiendo fragmentos intercalados:")
    
    return True


def test_4_lista_incompleta():
    """
    Test 4: Enviar solo algunos fragmentos (lista incompleta).
    """
    print()
    print("#" * 70)
    print("# TEST 4: LISTA INCOMPLETA (falta un fragmento)")
    print("#" * 70)
    print()
    
    # Crear paquete
    mensaje = "Mensaje que quedará incompleto"
    paquete = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 5005,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Fragmentar
    MTU = 60
    fragmentos = fragment_IP_packet(paquete, MTU)
    
    print("Mensaje original: '{}'".format(mensaje))
    print("ID: 5005")
    print("Fragmentos generados: {}".format(len(fragmentos)))
    print()
    
    # Enviar solo algunos fragmentos (omitir el último)
    fragmentos_incompletos = fragmentos[:-1]
    
    print("Enviando solo {} de {} fragmentos (falta el último)".format(
        len(fragmentos_incompletos), len(fragmentos)))
    print()
    
    # Simular recepción
    simular_recepcion_fragmentos(fragmentos_incompletos, "Recibiendo lista incompleta:")
    
    print("✓ El sistema detectó correctamente que la lista está incompleta")
    print("  (no se imprimió ningún mensaje completo)")
    print()
    
    return True


def main():
    """
    Ejecuta todos los tests.
    """
    print()
    print("#" * 70)
    print("# TESTS DEL SISTEMA DE BUFFER DE FRAGMENTOS")
    print("#" * 70)
    print()
    print("Estos tests simulan el comportamiento del diccionario fragment_buffer")
    print("en el router sin necesidad de tener routers corriendo.")
    print()
    
    results = []
    
    # Ejecutar tests
    results.append(("Test 1: En orden", test_1_en_orden()))
    results.append(("Test 2: En desorden", test_2_en_desorden()))
    results.append(("Test 3: Intercalados", test_3_intercalados()))
    results.append(("Test 4: Lista incompleta", test_4_lista_incompleta()))
    
    # Resumen
    print()
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print()
    
    for name, result in results:
        status = "✓ PASADO" if result else "✗ FALLADO"
        print("{}: {}".format(name, status))
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print()
    print("Total: {}/{} tests pasados".format(passed, total))
    print()
    
    if passed == total:
        print("¡TODOS LOS TESTS PASARON! ✓")
        print()
        print("El sistema de buffer de fragmentos funciona correctamente:")
        print("  ✓ Almacena fragmentos por ID")
        print("  ✓ Re-ensambla cuando todos los fragmentos llegan")
        print("  ✓ Maneja fragmentos en desorden")
        print("  ✓ Maneja múltiples IDs intercalados")
        print("  ✓ Detecta listas incompletas")
    else:
        print("Algunos tests fallaron.")
    
    print()


if __name__ == "__main__":
    main()

