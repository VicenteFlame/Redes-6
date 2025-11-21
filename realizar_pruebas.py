#!/usr/bin/env python3
"""
Script para realizar las pruebas de fragmentación con los 5 routers.
"""

import socket
import time


def enviar_paquete(paquete_str, router_ip, router_port, descripcion=""):
    """
    Envía un paquete usando UDP (equivalente a netcat).
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    print("Enviando paquete:")
    print("  {}".format(descripcion))
    print("  Destino: {}:{}".format(router_ip, router_port))
    print("  Paquete: {}...".format(paquete_str[:80]))
    print("  Tamaño: {} bytes".format(len(paquete_str.encode())))
    print()
    
    sock.sendto(paquete_str.encode(), (router_ip, router_port))
    sock.close()


def prueba_1():
    """
    Prueba 1: Paquete pequeño sin fragmentación.
    Verificar TTL y round-robin.
    """
    print("=" * 70)
    print("PRUEBA 1: Paquete pequeño (sin fragmentación)")
    print("=" * 70)
    print()
    print("Objetivo: Verificar TTL y round-robin funcionan correctamente")
    print()
    
    # Paquete del enunciado
    paquete = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!"
    
    print("Paquete de prueba:")
    print("  [Dirección IP] = 127.0.0.1")
    print("  [Puerto] = 8885")
    print("  [TTL] = 010")
    print("  [ID] = 00000347")
    print("  [Offset] = 00000000")
    print("  [Tamaño] = 00000005")
    print("  [FLAG] = 0")
    print("  [mensaje] = 'hola!'")
    print()
    print("Tamaño total: {} bytes (menor que todos los MTUs)".format(len(paquete.encode())))
    print()
    
    # Enviar desde R1 a R5
    print("Enviando desde R1 (127.0.0.1:8881) hacia R5 (127.0.0.1:8885)...")
    print()
    
    enviar_paquete(paquete, '127.0.0.1', 8881, "Prueba 1 - Paquete pequeño")
    
    print("Esperando 1 segundo...")
    time.sleep(1)
    
    print()
    print("Verifique en los logs:")
    print("  - R1 debe redirigir hacia R2 con TTL decrementado")
    print("  - R2 debe redirigir hacia R3 o R4 (round-robin)")
    print("  - El paquete debe llegar a R5 con el mensaje 'hola!'")
    print()
    
    # Enviar varias veces para probar round-robin
    print("Enviando 3 veces más para probar round-robin...")
    print()
    
    for i in range(3):
        print("  Envío {}...".format(i + 2))
        enviar_paquete(paquete, '127.0.0.1', 8881, "Prueba 1 - Envío {}".format(i + 2))
        time.sleep(0.5)
    
    print()
    print("✓ Prueba 1 completada")
    print()


def prueba_2():
    """
    Prueba 2: Paquete de 150 bytes con fragmentación.
    """
    print("=" * 70)
    print("PRUEBA 2: Paquete grande (150 bytes con fragmentación)")
    print("=" * 70)
    print()
    print("Objetivo: Verificar fragmentación y re-ensamblaje")
    print()
    
    # Paquete de 150 bytes (102 bytes de datos + 48 de header)
    mensaje = "A" * 102
    paquete = "127.0.0.1;8885;010;00000999;00000000;00000102;0;{}".format(mensaje)
    
    tamaño = len(paquete.encode())
    
    print("Paquete de prueba:")
    print("  Tamaño total: {} bytes".format(tamaño))
    print("  Mensaje: {} caracteres 'A'".format(len(mensaje)))
    print()
    
    print("MTUs de los enlaces:")
    print("  R1 ↔ R2: MTU = 100 bytes → Necesita fragmentación")
    print("  R2 ↔ R3: MTU = 50 bytes  → Re-fragmentación!")
    print("  R2 ↔ R4: MTU = 80 bytes  → Re-fragmentación!")
    print()
    
    # Test 2a: Desde R1 a R5
    print("-" * 70)
    print("Test 2a: Enviando desde R1 hacia R5")
    print("-" * 70)
    print()
    
    enviar_paquete(paquete, '127.0.0.1', 8881, "Prueba 2a - Desde R1")
    
    print("Esperando 2 segundos...")
    time.sleep(2)
    
    print()
    print("Verifique en los logs:")
    print("  - R1→R2: Fragmentación (MTU 100)")
    print("  - R2→R3/R4: Re-fragmentación (MTU 50 o 80)")
    print("  - R5: Re-ensamblaje y mensaje completo")
    print()
    
    # Test 2b: Desde R2 a R5
    print("-" * 70)
    print("Test 2b: Enviando desde R2 hacia R5")
    print("-" * 70)
    print()
    
    # Cambiar ID para distinguir
    paquete2 = "127.0.0.1;8885;010;00001111;00000000;00000102;0;{}".format(mensaje)
    
    enviar_paquete(paquete2, '127.0.0.1', 8882, "Prueba 2b - Desde R2")
    
    print("Esperando 2 segundos...")
    time.sleep(2)
    
    print()
    print("Verifique en los logs:")
    print("  - R2→R3/R4: Fragmentación directa")
    print("  - Comportamiento diferente al envío desde R1")
    print()
    
    # Test 2c: Desde R3 a R5
    print("-" * 70)
    print("Test 2c: Enviando desde R3 hacia R5")
    print("-" * 70)
    print()
    
    paquete3 = "127.0.0.1;8885;010;00002222;00000000;00000102;0;{}".format(mensaje)
    
    enviar_paquete(paquete3, '127.0.0.1', 8883, "Prueba 2c - Desde R3")
    
    print("Esperando 2 segundos...")
    time.sleep(2)
    
    print()
    print("Verifique en los logs:")
    print("  - R3→R5: MTU 55 → Fragmentación necesaria")
    print()
    
    print("✓ Prueba 2 completada")
    print()


def main():
    print()
    print("#" * 70)
    print("# PRUEBAS DE FRAGMENTACIÓN IP")
    print("# Sistema de 5 Routers con MTU")
    print("#" * 70)
    print()
    print("IMPORTANTE: Los routers deben estar corriendo antes de ejecutar esto.")
    print("Use: ./iniciar_routers.sh")
    print()
    
    respuesta = input("¿Los routers están corriendo? (s/n): ")
    if respuesta.lower() != 's':
        print("Inicie los routers primero con: ./iniciar_routers.sh")
        return
    
    print()
    
    # Ejecutar pruebas
    prueba_1()
    
    time.sleep(2)
    
    prueba_2()
    
    print()
    print("=" * 70)
    print("PRUEBAS COMPLETADAS")
    print("=" * 70)
    print()
    print("Para ver los resultados:")
    print("  - Logs de routers: tail -f logs/RX.log")
    print("  - Verificar que R5 recibió los mensajes completos")
    print()
    print("Los resultados se documentarán en: respuestas/Pruebas.txt")
    print()


if __name__ == "__main__":
    main()

