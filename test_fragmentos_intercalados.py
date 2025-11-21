#!/usr/bin/env python3
"""
Test para enviar fragmentos manualmente al router.
Prueba enviar fragmentos en orden, en desorden, e intercalados.
"""

import socket
import time
from router import fragment_IP_packet, create_packet


def enviar_fragmento(sock, fragmento, router_ip, router_port):
    """
    Envía un fragmento al router.
    """
    sock.sendto(fragmento.encode(), (router_ip, router_port))


def test_fragmentos_en_orden():
    """
    Test 1: Enviar fragmentos en orden.
    """
    print("=" * 70)
    print("TEST 1: Enviar fragmentos en orden")
    print("=" * 70)
    print()
    
    # Crear socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Router de destino (debe estar corriendo)
    router_ip = '127.0.0.1'
    router_port = 8885  # R5
    
    # Crear paquete con ID=1000
    mensaje = "Fragmentos en orden"
    paquete = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 1000,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Fragmentar con MTU pequeño
    MTU = 60
    fragmentos = fragment_IP_packet(paquete, MTU)
    
    print("Mensaje: '{}'".format(mensaje))
    print("ID: 1000")
    print("Número de fragmentos: {}".format(len(fragmentos)))
    print()
    
    print("Enviando fragmentos en orden:")
    for i, frag in enumerate(fragmentos):
        print("  Enviando fragmento {}...".format(i + 1))
        enviar_fragmento(sock, frag, router_ip, router_port)
        time.sleep(0.1)  # Pequeña pausa
    
    print()
    print("✓ Fragmentos enviados. Revisar salida del router.")
    print()
    
    sock.close()


def test_fragmentos_en_desorden():
    """
    Test 2: Enviar fragmentos en desorden.
    """
    print("=" * 70)
    print("TEST 2: Enviar fragmentos en desorden")
    print("=" * 70)
    print()
    
    # Crear socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Router de destino
    router_ip = '127.0.0.1'
    router_port = 8885  # R5
    
    # Crear paquete con ID=2000
    mensaje = "Fragmentos desordenados"
    paquete = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 2000,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Fragmentar con MTU pequeño
    MTU = 60
    fragmentos = fragment_IP_packet(paquete, MTU)
    
    print("Mensaje: '{}'".format(mensaje))
    print("ID: 2000")
    print("Número de fragmentos: {}".format(len(fragmentos)))
    print()
    
    # Desordenar fragmentos
    import random
    indices = list(range(len(fragmentos)))
    random.shuffle(indices)
    
    print("Enviando fragmentos en desorden:")
    print("  Orden original: {}".format(list(range(len(fragmentos)))))
    print("  Orden de envío: {}".format(indices))
    print()
    
    for idx in indices:
        print("  Enviando fragmento {}...".format(idx))
        enviar_fragmento(sock, fragmentos[idx], router_ip, router_port)
        time.sleep(0.1)
    
    print()
    print("✓ Fragmentos enviados. Revisar salida del router.")
    print()
    
    sock.close()


def test_fragmentos_intercalados():
    """
    Test 3: Enviar fragmentos intercalados de dos paquetes diferentes.
    """
    print("=" * 70)
    print("TEST 3: Enviar fragmentos intercalados (2 IDs diferentes)")
    print("=" * 70)
    print()
    
    # Crear socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Router de destino
    router_ip = '127.0.0.1'
    router_port = 8885  # R5
    
    # Crear paquete 1 con ID=3000
    mensaje1 = "Primer mensaje con ID 3000"
    paquete1 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 3000,
        'offset': 0,
        'size': len(mensaje1.encode()),
        'flag': 0,
        'data': mensaje1
    })
    
    # Crear paquete 2 con ID=4000
    mensaje2 = "Segundo mensaje con ID 4000"
    paquete2 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 4000,
        'offset': 0,
        'size': len(mensaje2.encode()),
        'flag': 0,
        'data': mensaje2
    })
    
    # Fragmentar ambos
    MTU = 60
    fragmentos1 = fragment_IP_packet(paquete1, MTU)
    fragmentos2 = fragment_IP_packet(paquete2, MTU)
    
    print("Paquete 1:")
    print("  Mensaje: '{}'".format(mensaje1))
    print("  ID: 3000")
    print("  Fragmentos: {}".format(len(fragmentos1)))
    print()
    
    print("Paquete 2:")
    print("  Mensaje: '{}'".format(mensaje2))
    print("  ID: 4000")
    print("  Fragmentos: {}".format(len(fragmentos2)))
    print()
    
    # Intercalar fragmentos
    print("Enviando fragmentos intercalados:")
    max_frags = max(len(fragmentos1), len(fragmentos2))
    
    for i in range(max_frags):
        if i < len(fragmentos1):
            print("  Enviando fragmento {} de ID 3000...".format(i))
            enviar_fragmento(sock, fragmentos1[i], router_ip, router_port)
            time.sleep(0.1)
        
        if i < len(fragmentos2):
            print("  Enviando fragmento {} de ID 4000...".format(i))
            enviar_fragmento(sock, fragmentos2[i], router_ip, router_port)
            time.sleep(0.1)
    
    print()
    print("✓ Fragmentos intercalados enviados. Revisar salida del router.")
    print()
    
    sock.close()


def preparar_fragmentos_para_envio_manual():
    """
    Prepara y muestra fragmentos que pueden ser enviados manualmente.
    """
    print()
    print("=" * 70)
    print("PREPARACIÓN: Fragmentos para envío manual")
    print("=" * 70)
    print()
    
    # Router de destino
    router_ip = '127.0.0.1'
    router_port = 8885  # R5
    
    # Crear dos paquetes con IDs diferentes
    mensaje1 = "Mensaje Alpha"
    paquete1 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 5000,
        'offset': 0,
        'size': len(mensaje1.encode()),
        'flag': 0,
        'data': mensaje1
    })
    
    mensaje2 = "Mensaje Beta"
    paquete2 = create_packet({
        'dest_ip': router_ip,
        'dest_port': router_port,
        'ttl': 10,
        'id': 6000,
        'offset': 0,
        'size': len(mensaje2.encode()),
        'flag': 0,
        'data': mensaje2
    })
    
    # Fragmentar ambos
    MTU = 55
    fragmentos1 = fragment_IP_packet(paquete1, MTU)
    fragmentos2 = fragment_IP_packet(paquete2, MTU)
    
    print("LISTA 1: ID=5000, Mensaje='{}', Fragmentos={}".format(mensaje1, len(fragmentos1)))
    for i, frag in enumerate(fragmentos1):
        print("  [{}] {}".format(i, frag))
    print()
    
    print("LISTA 2: ID=6000, Mensaje='{}', Fragmentos={}".format(mensaje2, len(fragmentos2)))
    for i, frag in enumerate(fragmentos2):
        print("  [{}] {}".format(i, frag))
    print()
    
    print("Puede copiar estos fragmentos y enviarlos manualmente usando:")
    print("  python3 -c \"import socket; s=socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.sendto(b'FRAGMENTO', ('127.0.0.1', 8885))\"")
    print()
    
    return fragmentos1, fragmentos2


def main():
    """
    Ejecuta los tests de envío de fragmentos.
    """
    print()
    print("#" * 70)
    print("# TESTS DE ENVÍO DE FRAGMENTOS AL ROUTER")
    print("#" * 70)
    print()
    print("IMPORTANTE: Antes de ejecutar estos tests, debe iniciar el router:")
    print("  python3 router.py 127.0.0.1 8885 rutas_R5_v3_mtu.txt")
    print()
    input("Presione Enter cuando el router esté corriendo...")
    print()
    
    # Preparar fragmentos (para referencia)
    print("Preparando fragmentos de ejemplo...")
    frags1, frags2 = preparar_fragmentos_para_envio_manual()
    
    print()
    input("Presione Enter para comenzar Test 1 (fragmentos en orden)...")
    test_fragmentos_en_orden()
    
    time.sleep(2)
    
    input("Presione Enter para comenzar Test 2 (fragmentos en desorden)...")
    test_fragmentos_en_desorden()
    
    time.sleep(2)
    
    input("Presione Enter para comenzar Test 3 (fragmentos intercalados)...")
    test_fragmentos_intercalados()
    
    print()
    print("=" * 70)
    print("TESTS COMPLETADOS")
    print("=" * 70)
    print()
    print("Verifique la salida del router para confirmar que:")
    print("  ✓ Los mensajes se re-ensamblaron correctamente")
    print("  ✓ Los fragmentos en desorden se ordenaron")
    print("  ✓ Los fragmentos intercalados se separaron por ID")
    print()


if __name__ == "__main__":
    main()

