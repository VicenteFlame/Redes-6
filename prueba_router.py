#!/usr/bin/env python3
"""
Script para enviar archivos línea por línea a través del mini-Internet.
Encapsula cada línea en headers IP y envía vía UDP.

Uso: python3 prueba_router.py headers IP_router_inicial puerto_router_inicial archivo_entrada

Ejemplo:
  python3 prueba_router.py 127.0.0.1;8885;10 127.0.0.1 8881 mensaje.txt
"""

import socket
import sys
import time


def format_number(num, digits):
    """
    Formatea un número como string con cantidad fija de dígitos, rellenando con ceros a la izquierda.
    
    Args:
        num: Número a formatear (int)
        digits: Cantidad de dígitos deseados (int)
    
    Returns:
        String del número con ceros a la izquierda
    """
    return str(num).zfill(digits)


def parse_headers(headers_str):
    """
    Parsea el string de headers en formato: IP;Puerto;TTL
    
    Args:
        headers_str: String con formato "IP;Puerto;TTL"
    
    Returns:
        Tupla (dest_ip, dest_port, ttl)
    """
    parts = headers_str.split(';')
    if len(parts) != 3:
        raise ValueError("Headers deben tener formato: IP;Puerto;TTL")
    
    dest_ip = parts[0]
    dest_port = int(parts[1])
    ttl = int(parts[2])
    
    return (dest_ip, dest_port, ttl)


def create_packet(dest_ip, dest_port, ttl, message, packet_id=1, offset=0, flag=0):
    """
    Crea un paquete IP con el formato: IP;Puerto;TTL;ID;Offset;Tamaño;FLAG;mensaje
    
    Args:
        dest_ip: IP de destino
        dest_port: Puerto de destino
        ttl: Time To Live
        message: Mensaje a enviar
        packet_id: ID del paquete (default: 1)
        offset: Offset en bytes (default: 0)
        flag: More fragments flag (default: 0)
    
    Returns:
        String con el paquete formateado
    """
    message_size = len(message.encode())
    packet = "{};{};{};{};{};{};{};{}".format(
        dest_ip,
        format_number(dest_port, 4),
        format_number(ttl, 3),
        format_number(packet_id, 8),
        format_number(offset, 8),
        format_number(message_size, 8),
        flag,
        message
    )
    return packet


def send_packet(sock, packet, router_ip, router_port):
    """
    Envía un paquete al router especificado.
    
    Args:
        sock: Socket UDP
        packet: Paquete en formato string
        router_ip: IP del router inicial
        router_port: Puerto del router inicial
    """
    sock.sendto(packet.encode(), (router_ip, router_port))


def main():
    # Verificar argumentos
    if len(sys.argv) < 4:
        print("Uso: python3 prueba_router.py headers IP_router_inicial puerto_router_inicial [archivo_entrada]")
        print()
        print("Argumentos:")
        print("  headers: IP;Puerto;TTL del destino final (ej: 127.0.0.1;8885;10)")
        print("  IP_router_inicial: IP del router de entrada")
        print("  puerto_router_inicial: Puerto del router de entrada")
        print("  archivo_entrada: Archivo a enviar (opcional, si no se provee lee stdin)")
        print()
        print("Ejemplo:")
        print("  python3 prueba_router.py 127.0.0.1;8885;10 127.0.0.1 8881 mensaje.txt")
        print()
        print("Sin archivo (lee desde stdin):")
        print("  python3 prueba_router.py 127.0.0.1;8885;10 127.0.0.1 8881")
        sys.exit(1)
    
    # Obtener parámetros
    headers_str = sys.argv[1]
    router_ip = sys.argv[2]
    router_port = int(sys.argv[3])
    
    # Archivo de entrada (opcional)
    if len(sys.argv) > 4:
        input_file = sys.argv[4]
        use_file = True
    else:
        use_file = False
    
    # Parsear headers
    try:
        dest_ip, dest_port, ttl = parse_headers(headers_str)
    except ValueError as e:
        print("Error en headers: {}".format(e))
        sys.exit(1)
    
    # Mostrar información
    print("=" * 70)
    print("ENVIANDO ARCHIVO A TRAVÉS DEL MINI-INTERNET")
    print("=" * 70)
    print("Destino final: {}:{}".format(dest_ip, dest_port))
    print("TTL inicial: {}".format(ttl))
    print("Router inicial: {}:{}".format(router_ip, router_port))
    if use_file:
        print("Archivo de entrada: {}".format(input_file))
    else:
        print("Leyendo desde stdin (Ctrl+D para terminar)")
    print("-" * 70)
    print()
    
    # Crear socket UDP
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Contadores
    line_count = 0
    packet_id = 1  # ID único para cada línea/paquete
    
    try:
        # Abrir archivo o usar stdin
        if use_file:
            try:
                f = open(input_file, 'r')
            except FileNotFoundError:
                print("Error: No se encontró el archivo '{}'".format(input_file))
                sys.exit(1)
        else:
            f = sys.stdin
        
        # Leer y enviar línea por línea
        for line in f:
            # Remover salto de línea al final
            line = line.rstrip('\n\r')
            
            # Ignorar líneas vacías
            if not line:
                continue
            
            # Crear paquete (sin fragmentación por ahora: offset=0, flag=0)
            packet = create_packet(dest_ip, dest_port, ttl, line, packet_id=packet_id, offset=0, flag=0)
            
            # Enviar paquete
            send_packet(sock, packet, router_ip, router_port)
            
            line_count += 1
            packet_id += 1  # Incrementar ID para el siguiente paquete
            print("Línea {}: {}".format(line_count, line[:50] + '...' if len(line) > 50 else line))
            
        
        
        # Cerrar archivo si se usó
        if use_file:
            f.close()
    
    except KeyboardInterrupt:
        print("\n\nInterrumpido por usuario")
    
    finally:
        sock.close()
    
    print()
    print("-" * 70)
    print("Envío completado: {} líneas enviadas".format(line_count))
    print("=" * 70)


if __name__ == "__main__":
    main()

