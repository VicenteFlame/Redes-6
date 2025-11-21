#!/usr/bin/env python3
"""
Test específico del ejemplo dado en el enunciado
"""

from router import fragment_IP_packet, parse_packet


def test_ejemplo_exacto():
    """
    Verifica el ejemplo exacto del enunciado:
    MTU = 51 bytes
    packet_IP = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    packet_IP_size = 53 bytes
    """
    print("=" * 70)
    print("VERIFICACIÓN DEL EJEMPLO DEL ENUNCIADO")
    print("=" * 70)
    print()
    
    # Datos del ejemplo
    packet_IP = "127.0.0.1;8885;010;00000347;00000000;00000005;0;hola!".encode()
    packet_IP_size = len(packet_IP)
    MTU = 51
    
    print("DATOS DE ENTRADA:")
    print("-" * 70)
    print("packet_IP = '{}'".format(packet_IP.decode()))
    print("packet_IP_size = {} bytes".format(packet_IP_size))
    print("MTU = {} bytes".format(MTU))
    print()
    
    # Fragmentar
    fragments = fragment_IP_packet(packet_IP, MTU)
    
    print("RESULTADO:")
    print("-" * 70)
    print("Número de fragmentos: {}".format(len(fragments)))
    print()
    
    # FRAGMENTO 1 - Análisis según el enunciado
    print("FRAGMENTO 1:")
    print("-" * 70)
    frag1 = fragments[0]
    parsed1 = parse_packet(frag1.encode())
    
    print("String: {}".format(frag1))
    print()
    print("Headers heredados:")
    print("  [Dirección IP] = {}".format(parsed1['dest_ip']))
    print("  [Puerto]       = {}".format(parsed1['dest_port']))
    print("  [TTL]          = {}".format(parsed1['ttl']))
    print("  [ID]           = {}".format(parsed1['id']))
    print()
    print("Headers del fragmento:")
    print("  [Offset] = {} (00000000 - primer fragmento)".format(parsed1['offset']))
    print("  [FLAG]   = {} (hay más fragmentos)".format(parsed1['flag']))
    print()
    
    # Calcular tamaño del header
    header_parts = frag1.split(';')
    header = ';'.join(header_parts[:-1]) + ';'
    header_size = len(header.encode())
    
    print("Tamaño del header: {} bytes".format(header_size))
    print("Espacio para datos: MTU - header = {} - {} = {} bytes".format(MTU, header_size, MTU - header_size))
    print()
    
    mensaje_frag1 = parsed1['data']
    mensaje_frag1_size = len(mensaje_frag1.encode())
    
    print("Mensaje del fragmento:")
    print("  [mensaje] = '{}' (bytes 0:3 de 'hola!')".format(mensaje_frag1))
    print("  [Tamaño]  = {} (00000003)".format(mensaje_frag1_size))
    print()
    
    frag1_total_size = len(frag1.encode())
    print("Tamaño total del fragmento: {} bytes".format(frag1_total_size))
    
    if frag1_total_size <= MTU:
        print("✓ Fragmento 1 cabe en el MTU ({} <= {})".format(frag1_total_size, MTU))
    else:
        print("✗ Fragmento 1 excede el MTU")
    print()
    
    # FRAGMENTO 2 - Análisis según el enunciado
    print("FRAGMENTO 2:")
    print("-" * 70)
    frag2 = fragments[1]
    parsed2 = parse_packet(frag2.encode())
    
    print("String: {}".format(frag2))
    print()
    print("Headers del fragmento:")
    print("  [Offset] = {} (comienza en byte 3)".format(parsed2['offset']))
    print("  [FLAG]   = {} (último fragmento)".format(parsed2['flag']))
    print()
    
    mensaje_frag2 = parsed2['data']
    mensaje_frag2_size = len(mensaje_frag2.encode())
    
    print("Mensaje del fragmento:")
    print("  [mensaje] = '{}' (bytes 3:5 de 'hola!')".format(mensaje_frag2))
    print("  [Tamaño]  = {} (00000002)".format(mensaje_frag2_size))
    print()
    
    frag2_total_size = len(frag2.encode())
    print("Tamaño total del fragmento: {} bytes".format(frag2_total_size))
    
    if frag2_total_size <= MTU:
        print("✓ Fragmento 2 cabe en el MTU ({} <= {})".format(frag2_total_size, MTU))
    else:
        print("✗ Fragmento 2 excede el MTU")
    print()
    
    # VERIFICACIONES FINALES
    print("VERIFICACIONES:")
    print("-" * 70)
    
    checks = []
    
    # Check 1: Número de fragmentos
    if len(fragments) == 2:
        print("✓ Se crearon exactamente 2 fragmentos")
        checks.append(True)
    else:
        print("✗ Se esperaban 2 fragmentos, se crearon {}".format(len(fragments)))
        checks.append(False)
    
    # Check 2: Fragmento 1 - datos
    if mensaje_frag1 == "hol":
        print("✓ Fragmento 1 contiene 'hol'")
        checks.append(True)
    else:
        print("✗ Fragmento 1 debería contener 'hol', contiene '{}'".format(mensaje_frag1))
        checks.append(False)
    
    # Check 3: Fragmento 1 - flag
    if parsed1['flag'] == 1:
        print("✓ Fragmento 1 tiene FLAG=1")
        checks.append(True)
    else:
        print("✗ Fragmento 1 debería tener FLAG=1")
        checks.append(False)
    
    # Check 4: Fragmento 2 - datos
    if mensaje_frag2 == "a!":
        print("✓ Fragmento 2 contiene 'a!'")
        checks.append(True)
    else:
        print("✗ Fragmento 2 debería contener 'a!', contiene '{}'".format(mensaje_frag2))
        checks.append(False)
    
    # Check 5: Fragmento 2 - flag
    if parsed2['flag'] == 0:
        print("✓ Fragmento 2 tiene FLAG=0")
        checks.append(True)
    else:
        print("✗ Fragmento 2 debería tener FLAG=0")
        checks.append(False)
    
    # Check 6: Fragmento 2 - offset
    if parsed2['offset'] == 3:
        print("✓ Fragmento 2 tiene Offset=3")
        checks.append(True)
    else:
        print("✗ Fragmento 2 debería tener Offset=3")
        checks.append(False)
    
    # Check 7: Reconstrucción del mensaje
    reconstructed = mensaje_frag1 + mensaje_frag2
    if reconstructed == "hola!":
        print("✓ Mensaje reconstruido: '{}'".format(reconstructed))
        checks.append(True)
    else:
        print("✗ Mensaje reconstruido incorrecto: '{}'".format(reconstructed))
        checks.append(False)
    
    # Check 8: Tamaños dentro del MTU
    if frag1_total_size <= MTU and frag2_total_size <= MTU:
        print("✓ Ambos fragmentos caben en el MTU")
        checks.append(True)
    else:
        print("✗ Algún fragmento excede el MTU")
        checks.append(False)
    
    print()
    print("=" * 70)
    
    if all(checks):
        print("✓✓✓ EJEMPLO DEL ENUNCIADO VERIFICADO EXITOSAMENTE ✓✓✓")
        print()
        print("La función fragment_IP_packet produce exactamente el resultado")
        print("esperado según el ejemplo del enunciado.")
        return True
    else:
        print("✗✗✗ VERIFICACIÓN FALLIDA ✗✗✗")
        print()
        print("Hay diferencias con el ejemplo del enunciado.")
        return False


if __name__ == "__main__":
    print()
    success = test_ejemplo_exacto()
    print()
    
    if success:
        exit(0)
    else:
        exit(1)

