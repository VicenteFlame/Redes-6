#!/usr/bin/env python3
"""
Script de prueba para verificar que check_routes funciona con MTU.
"""

from router import check_routes, format_number
import sys


def test_check_routes_with_mtu():
    """
    Test: Verificar que check_routes retorna correctamente next_hop y MTU.
    """
    print("=" * 70)
    print("TEST 1: check_routes retorna next_hop y MTU correctamente")
    print("=" * 70)
    print()
    
    # Probar con la tabla de rutas de R1
    routes_file = "rutas_R1_v3_mtu.txt"
    destination = (('127.0.0.1', 8885))  # Destino hacia R5
    
    print("Tabla de rutas: {}".format(routes_file))
    print("Destino: {}".format(destination))
    print()
    
    result = check_routes(routes_file, destination)
    next_hop, mtu = result
    
    print("Resultado:")
    print("  next_hop: {}".format(next_hop))
    print("  MTU: {}".format(mtu))
    print()
    
    if next_hop and mtu:
        print("✓ TEST 1 PASADO - check_routes retorna both next_hop y MTU")
        return True
    else:
        print("✗ TEST 1 FALLADO - check_routes no retorna correctamente")
        return False


def test_multiple_routes_with_mtu():
    """
    Test: Verificar round-robin con MTUs en múltiples rutas.
    """
    print("=" * 70)
    print("TEST 2: Round-robin con múltiples rutas y MTUs")
    print("=" * 70)
    print()
    
    # R2 tiene múltiples rutas hacia 8883-8885
    routes_file = "rutas_R2_v3_mtu.txt"
    destination = ('127.0.0.1', 8885)
    
    print("Tabla de rutas: {}".format(routes_file))
    print("Destino: {}".format(destination))
    print()
    
    # Llamar 3 veces para ver el round-robin
    print("Llamadas a check_routes:")
    routes_used = []
    
    for i in range(3):
        next_hop, mtu = check_routes(routes_file, destination)
        if next_hop:
            next_hop_ip, next_hop_port = next_hop
            print("  Llamada {}: next_hop={}:{}, MTU={}".format(i+1, next_hop_ip, next_hop_port, mtu))
            routes_used.append((next_hop_port, mtu))
        else:
            print("  Llamada {}: No hay ruta".format(i+1))
    
    print()
    
    # Verificar que se usaron rutas diferentes (round-robin)
    if len(routes_used) == 3:
        # Verificar que hay al menos 2 rutas diferentes
        unique_routes = set(routes_used)
        if len(unique_routes) >= 2:
            print("✓ TEST 2 PASADO - Round-robin funciona con MTUs")
            return True
        else:
            print("✗ TEST 2 FALLADO - Round-robin no está funcionando")
            return False
    else:
        print("✗ TEST 2 FALLADO - No se obtuvieron rutas")
        return False


def test_backward_compatibility():
    """
    Test: Verificar compatibilidad con tablas de rutas sin MTU.
    """
    print("=" * 70)
    print("TEST 3: Compatibilidad con tablas sin MTU")
    print("=" * 70)
    print()
    
    # Crear una tabla de rutas temporal sin MTU
    temp_routes_file = "temp_routes_no_mtu.txt"
    
    with open(temp_routes_file, 'w') as f:
        f.write("# Tabla de rutas sin MTU (formato viejo)\n")
        f.write("127.0.0.1 8881 8885 127.0.0.1 8882\n")
    
    destination = ('127.0.0.1', 8883)
    
    print("Tabla de rutas: {} (sin MTU)".format(temp_routes_file))
    print("Destino: {}".format(destination))
    print()
    
    next_hop, mtu = check_routes(temp_routes_file, destination)
    
    print("Resultado:")
    print("  next_hop: {}".format(next_hop))
    print("  MTU: {}".format(mtu))
    print()
    
    # Limpiar archivo temporal
    import os
    os.remove(temp_routes_file)
    
    if next_hop and mtu is None:
        print("✓ TEST 3 PASADO - Compatibilidad con formato antiguo mantenida")
        return True
    else:
        print("✗ TEST 3 FALLADO - No hay compatibilidad con formato antiguo")
        return False


def test_all_routers_routes():
    """
    Test: Verificar que todas las tablas de rutas con MTU pueden ser leídas.
    """
    print("=" * 70)
    print("TEST 4: Todas las tablas de rutas con MTU")
    print("=" * 70)
    print()
    
    routers = [
        ("rutas_R1_v3_mtu.txt", "R1", ('127.0.0.1', 8885)),
        ("rutas_R2_v3_mtu.txt", "R2", ('127.0.0.1', 8885)),
        ("rutas_R3_v3_mtu.txt", "R3", ('127.0.0.1', 8881)),
        ("rutas_R4_v3_mtu.txt", "R4", ('127.0.0.1', 8881)),
        ("rutas_R5_v3_mtu.txt", "R5", ('127.0.0.1', 8881)),
    ]
    
    all_passed = True
    
    for routes_file, router_name, destination in routers:
        try:
            next_hop, mtu = check_routes(routes_file, destination)
            
            if next_hop:
                next_hop_ip, next_hop_port = next_hop
                status = "✓"
                print("{} {}: next_hop={}:{}, MTU={}".format(
                    status, router_name, next_hop_ip, next_hop_port, mtu))
            else:
                status = "✗"
                print("{} {}: No hay ruta para {}".format(status, router_name, destination))
                all_passed = False
                
        except Exception as e:
            status = "✗"
            print("{} {}: Error - {}".format(status, router_name, e))
            all_passed = False
    
    print()
    
    if all_passed:
        print("✓ TEST 4 PASADO - Todas las tablas de rutas funcionan")
        return True
    else:
        print("✗ TEST 4 FALLADO - Algunas tablas tienen problemas")
        return False


def main():
    """
    Ejecuta todos los tests.
    """
    print("\n")
    print("#" * 70)
    print("# TESTS DE CHECK_ROUTES CON MTU")
    print("#" * 70)
    print("\n")
    
    results = []
    
    # Ejecutar tests
    results.append(("Test 1: check_routes con MTU", test_check_routes_with_mtu()))
    print()
    
    results.append(("Test 2: Round-robin con MTUs", test_multiple_routes_with_mtu()))
    print()
    
    results.append(("Test 3: Compatibilidad sin MTU", test_backward_compatibility()))
    print()
    
    results.append(("Test 4: Todas las tablas de rutas", test_all_routers_routes()))
    print()
    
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
        return 0
    else:
        print("Algunos tests fallaron. ✗")
        return 1


if __name__ == "__main__":
    sys.exit(main())

