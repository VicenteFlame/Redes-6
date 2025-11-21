#!/usr/bin/env python3
"""
Test simple para verificar que el router puede manejar paquetes con el nuevo formato.
"""

import socket
import time
import threading
import sys

# Importar funciones del router
from router import parse_packet, create_packet, check_routes


def simple_router_test(port, routes_file):
    """
    Simula un router simple que escucha en un puerto.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(3)  # Timeout de 3 segundos
    
    try:
        sock.bind(('127.0.0.1', port))
        print("[Router {}] Escuchando en puerto {}".format(port, port))
        
        # Esperar un paquete
        data, addr = sock.recvfrom(4096)
        print("[Router {}] Paquete recibido de {}".format(port, addr))
        
        # Parsear el paquete
        parsed = parse_packet(data)
        print("[Router {}] Paquete parseado exitosamente:".format(port))
        print("[Router {}]   - Destino: {}:{}".format(port, parsed['dest_ip'], parsed['dest_port']))
        print("[Router {}]   - TTL: {}".format(port, parsed['ttl']))
        print("[Router {}]   - ID: {}".format(port, parsed['id']))
        print("[Router {}]   - Offset: {}".format(port, parsed['offset']))
        print("[Router {}]   - Size: {}".format(port, parsed['size']))
        print("[Router {}]   - Flag: {}".format(port, parsed['flag']))
        print("[Router {}]   - Data: {}".format(port, parsed['data']))
        
        # Buscar ruta
        next_hop, mtu = check_routes(routes_file, (parsed['dest_ip'], parsed['dest_port']))
        
        if next_hop:
            print("[Router {}] Ruta encontrada: next_hop={}, MTU={}".format(port, next_hop, mtu))
        else:
            print("[Router {}] No hay ruta disponible".format(port))
        
        # Si el destino es este router, imprimir el mensaje
        if parsed['dest_port'] == port:
            print("[Router {}] ¡Mensaje para este router!: {}".format(port, parsed['data']))
        
        return True
        
    except socket.timeout:
        print("[Router {}] Timeout - no se recibió paquete".format(port))
        return False
    except Exception as e:
        print("[Router {}] Error: {}".format(port, e))
        import traceback
        traceback.print_exc()
        return False
    finally:
        sock.close()


def test_send_packet():
    """
    Test: Enviar un paquete al router R1 y verificar que lo procesa.
    """
    print("=" * 70)
    print("TEST: Enviar paquete con nuevo formato a R1")
    print("=" * 70)
    print()
    
    # Iniciar router R1 en un thread
    router_thread = threading.Thread(
        target=simple_router_test,
        args=(8881, "rutas_R1_v3_mtu.txt")
    )
    router_thread.start()
    
    # Esperar un poco para que el router inicie
    time.sleep(0.5)
    
    # Crear y enviar un paquete
    print("[Sender] Creando paquete...")
    packet_dict = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,  # Destino: R5
        'ttl': 10,
        'id': 1,
        'offset': 0,
        'size': len("Hola Mundo".encode()),
        'flag': 0,
        'data': 'Hola Mundo'
    }
    
    packet_str = create_packet(packet_dict)
    print("[Sender] Paquete creado: {}".format(packet_str))
    print()
    
    # Enviar el paquete
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(packet_str.encode(), ('127.0.0.1', 8881))
    print("[Sender] Paquete enviado a R1 (puerto 8881)")
    print()
    
    # Esperar a que el router procese
    router_thread.join(timeout=5)
    
    sock.close()
    
    print()
    print("=" * 70)
    print("Test completado")
    print("=" * 70)


def test_direct_router():
    """
    Test: Enviar un paquete directamente al router de destino.
    """
    print()
    print("=" * 70)
    print("TEST: Enviar paquete directamente al destino (R5)")
    print("=" * 70)
    print()
    
    # Iniciar router R5
    router_thread = threading.Thread(
        target=simple_router_test,
        args=(8885, "rutas_R5_v3_mtu.txt")
    )
    router_thread.start()
    
    # Esperar un poco
    time.sleep(0.5)
    
    # Crear paquete para R5
    packet_dict = {
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,  # Destino: R5 (el mismo)
        'ttl': 10,
        'id': 2,
        'offset': 0,
        'size': len("Mensaje directo".encode()),
        'flag': 0,
        'data': 'Mensaje directo'
    }
    
    packet_str = create_packet(packet_dict)
    print("[Sender] Paquete: {}".format(packet_str))
    print()
    
    # Enviar
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.sendto(packet_str.encode(), ('127.0.0.1', 8885))
    print("[Sender] Paquete enviado a R5 (puerto 8885)")
    print()
    
    # Esperar
    router_thread.join(timeout=5)
    
    sock.close()
    
    print()
    print("=" * 70)
    print("Test completado")
    print("=" * 70)


def main():
    print("\n")
    print("#" * 70)
    print("# TEST SIMPLE DE ROUTER CON MTU Y NUEVO FORMATO")
    print("#" * 70)
    print("\n")
    
    # Test 1: Enviar a R1 que debe redirigir
    test_send_packet()
    
    # Test 2: Enviar directamente al destino
    test_direct_router()
    
    print("\n")
    print("#" * 70)
    print("# TESTS COMPLETADOS")
    print("#" * 70)
    print("\n")
    print("Si no hubo errores, el sistema está funcionando correctamente con:")
    print("  ✓ Nuevo formato de paquetes (8 campos)")
    print("  ✓ Soporte para MTU en tablas de rutas")
    print("  ✓ Parseo y recreación de paquetes")
    print("  ✓ Búsqueda de rutas con MTU")
    print("\n")


if __name__ == "__main__":
    main()

