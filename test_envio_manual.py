#!/usr/bin/env python3
"""
Script simple para enviar fragmentos manualmente al router.
Este script genera fragmentos que puedes copiar y enviar.
"""

from router import fragment_IP_packet, create_packet, parse_packet
import socket


def generar_fragmentos():
    """
    Genera dos listas de fragmentos para pruebas manuales.
    """
    print("=" * 70)
    print("GENERACIÓN DE FRAGMENTOS PARA PRUEBAS MANUALES")
    print("=" * 70)
    print()
    
    # Configuración
    router_ip = '127.0.0.1'
    router_port = 8885
    
    # Paquete 1: ID=7777
    mensaje1 = "Hola Mundo desde ID 7777"
    paquete1 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 7777,
        'offset': 0,
        'size': len(mensaje1.encode()),
        'flag': 0,
        'data': mensaje1
    })
    
    # Paquete 2: ID=8888
    mensaje2 = "Mensaje alternativo ID 8888"
    paquete2 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 8888,
        'offset': 0,
        'size': len(mensaje2.encode()),
        'flag': 0,
        'data': mensaje2
    })
    
    # Fragmentar ambos con MTU=55
    MTU = 55
    fragmentos1 = fragment_IP_packet(paquete1, MTU)
    fragmentos2 = fragment_IP_packet(paquete2, MTU)
    
    print("PAQUETE 1:")
    print("  Mensaje: '{}'".format(mensaje1))
    print("  ID: 7777")
    print("  Fragmentos: {}".format(len(fragmentos1)))
    print()
    for i, frag in enumerate(fragmentos1):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}: offset={}, flag={}, size={}".format(
            i, parsed['offset'], parsed['flag'], parsed['size']))
        print("    {}".format(frag))
    
    print()
    print("PAQUETE 2:")
    print("  Mensaje: '{}'".format(mensaje2))
    print("  ID: 8888")
    print("  Fragmentos: {}".format(len(fragmentos2)))
    print()
    for i, frag in enumerate(fragmentos2):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}: offset={}, flag={}, size={}".format(
            i, parsed['offset'], parsed['flag'], parsed['size']))
        print("    {}".format(frag))
    
    print()
    return fragmentos1, fragmentos2


def enviar_en_orden(fragmentos, descripcion):
    """
    Envía fragmentos en orden.
    """
    print("=" * 70)
    print("{}".format(descripcion))
    print("=" * 70)
    print()
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    router_ip = '127.0.0.1'
    router_port = 8885
    
    print("Enviando {} fragmentos en orden...".format(len(fragmentos)))
    for i, frag in enumerate(fragmentos):
        print("  Enviando fragmento {}".format(i))
        sock.sendto(frag.encode(), (router_ip, router_port))
    
    print("✓ Enviados")
    print()
    sock.close()


def enviar_en_desorden(fragmentos, descripcion):
    """
    Envía fragmentos en desorden.
    """
    print("=" * 70)
    print("{}".format(descripcion))
    print("=" * 70)
    print()
    
    import random
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    router_ip = '127.0.0.1'
    router_port = 8885
    
    # Desordenar
    indices = list(range(len(fragmentos)))
    random.shuffle(indices)
    
    print("Orden original: {}".format(list(range(len(fragmentos)))))
    print("Orden de envío: {}".format(indices))
    print()
    
    print("Enviando {} fragmentos en desorden...".format(len(fragmentos)))
    for idx in indices:
        print("  Enviando fragmento {}".format(idx))
        sock.sendto(fragmentos[idx].encode(), (router_ip, router_port))
    
    print("✓ Enviados")
    print()
    sock.close()


def enviar_intercalados(fragmentos1, fragmentos2):
    """
    Envía fragmentos intercalados de dos paquetes diferentes.
    """
    print("=" * 70)
    print("Enviando fragmentos INTERCALADOS (IDs diferentes)")
    print("=" * 70)
    print()
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    router_ip = '127.0.0.1'
    router_port = 8885
    
    print("Paquete 1: {} fragmentos (ID 7777)".format(len(fragmentos1)))
    print("Paquete 2: {} fragmentos (ID 8888)".format(len(fragmentos2)))
    print()
    
    print("Enviando intercalados...")
    max_len = max(len(fragmentos1), len(fragmentos2))
    
    for i in range(max_len):
        if i < len(fragmentos1):
            print("  Enviando fragmento {} de ID 7777".format(i))
            sock.sendto(fragmentos1[i].encode(), (router_ip, router_port))
        
        if i < len(fragmentos2):
            print("  Enviando fragmento {} de ID 8888".format(i))
            sock.sendto(fragmentos2[i].encode(), (router_ip, router_port))
    
    print("✓ Enviados")
    print()
    sock.close()


def main():
    print()
    print("#" * 70)
    print("# TEST DE ENVÍO MANUAL DE FRAGMENTOS")
    print("#" * 70)
    print()
    print("Este script enviará fragmentos a 127.0.0.1:8885")
    print()
    print("ANTES DE CONTINUAR, inicie el router en otra terminal:")
    print("  python3 router.py 127.0.0.1 8885 rutas_R5_v3_mtu.txt")
    print()
    
    respuesta = input("¿El router está corriendo? (s/n): ")
    if respuesta.lower() != 's':
        print("Inicie el router primero.")
        return
    
    print()
    
    # Generar fragmentos
    fragmentos1, fragmentos2 = generar_fragmentos()
    
    import time
    
    # Test 1: En orden
    print()
    input("Presione Enter para Test 1: Fragmentos en ORDEN (ID 7777)...")
    enviar_en_orden(fragmentos1, "TEST 1: Fragmentos en ORDEN")
    time.sleep(1)
    
    # Test 2: En desorden
    print()
    input("Presione Enter para Test 2: Fragmentos en DESORDEN (ID 8888)...")
    enviar_en_desorden(fragmentos2, "TEST 2: Fragmentos en DESORDEN")
    time.sleep(1)
    
    # Test 3: Intercalados
    print()
    input("Presione Enter para Test 3: Fragmentos INTERCALADOS (IDs 7777 y 8888)...")
    
    # Regenerar para tener frescos
    fragmentos1_nuevo, fragmentos2_nuevo = generar_fragmentos()
    enviar_intercalados(fragmentos1_nuevo, fragmentos2_nuevo)
    
    print()
    print("=" * 70)
    print("TESTS COMPLETADOS")
    print("=" * 70)
    print()
    print("Verifique la salida del router. Debería ver:")
    print("  1. 'Hola Mundo desde ID 7777' (fragmentos en orden)")
    print("  2. 'Mensaje alternativo ID 8888' (fragmentos en desorden)")
    print("  3. Ambos mensajes (fragmentos intercalados)")
    print()
    print("Si ve los mensajes correctamente re-ensamblados, ¡el sistema funciona! ✓")
    print()


if __name__ == "__main__":
    main()

