#!/usr/bin/env python3
"""
Script para generar un paquete IP de exactamente 150 bytes.
"""

from router import create_packet


def generar_paquete_150_bytes():
    """
    Genera un paquete IP de 150 bytes totales.
    """
    # El header tiene aproximadamente 48 bytes
    # 127.0.0.1;8885;010;00000347;00000000;SSSSSSSS;0;
    # Para tener 150 bytes totales, necesitamos 150 - 48 = 102 bytes de mensaje
    
    # Header fijo: 48 bytes
    header_size = 48
    target_total_size = 150
    
    # Calcular el tamaño del mensaje necesario
    mensaje_size = target_total_size - header_size
    
    # Crear mensaje de ese tamaño
    mensaje = "A" * mensaje_size
    
    # Crear el paquete
    paquete = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 999,
        'offset': 0,
        'size': len(mensaje.encode()),
        'flag': 0,
        'data': mensaje
    })
    
    # Verificar el tamaño
    tamaño_real = len(paquete.encode())
    
    print("Paquete generado:")
    print("  Tamaño objetivo: {} bytes".format(target_total_size))
    print("  Tamaño real: {} bytes".format(tamaño_real))
    print("  Tamaño del mensaje: {} bytes".format(len(mensaje)))
    print()
    print("Paquete:")
    print(paquete)
    print()
    
    return paquete


if __name__ == "__main__":
    generar_paquete_150_bytes()

