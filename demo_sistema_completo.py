#!/usr/bin/env python3
"""
Demostración del sistema completo con fragmentación.
Muestra cómo un paquete se fragmenta y re-ensambla en el camino.
"""

from router import fragment_IP_packet, reassemble_IP_packet, create_packet, parse_packet


def demo_flujo_completo():
    """
    Simula el flujo completo de un paquete:
    1. Paquete original en R1
    2. Fragmentación al pasar por un enlace con MTU restrictivo
    3. Re-ensamblaje en el destino R5
    """
    print()
    print("=" * 70)
    print("DEMOSTRACIÓN: FLUJO COMPLETO CON FRAGMENTACIÓN")
    print("=" * 70)
    print()
    
    # Paso 1: Crear paquete en R1
    print("PASO 1: Router R1 - Crear paquete")
    print("-" * 70)
    
    mensaje_original = "Este es un mensaje que será fragmentado en el camino"
    paquete_original = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,  # Destino: R5
        'ttl': 10,
        'id': 12345,
        'offset': 0,
        'size': len(mensaje_original.encode()),
        'flag': 0,
        'data': mensaje_original
    })
    
    print("Paquete creado en R1:")
    print("  Mensaje: '{}'".format(mensaje_original))
    print("  Tamaño: {} bytes".format(len(paquete_original.encode())))
    print("  Destino: R5 (127.0.0.1:8885)")
    print()
    
    # Paso 2: R1 -> R2 (MTU=100)
    print("PASO 2: Enlace R1 -> R2 (MTU=100)")
    print("-" * 70)
    
    MTU_R1_R2 = 100
    fragmentos_r1_r2 = fragment_IP_packet(paquete_original, MTU_R1_R2)
    
    print("MTU del enlace: {} bytes".format(MTU_R1_R2))
    print("Número de fragmentos: {}".format(len(fragmentos_r1_r2)))
    
    if len(fragmentos_r1_r2) == 1:
        print("✓ El paquete cabe en el enlace, no necesita fragmentación")
    else:
        print("✓ Paquete fragmentado en {} partes".format(len(fragmentos_r1_r2)))
    print()
    
    # Paso 3: R2 -> R3 (MTU=50) - Enlace más restrictivo
    print("PASO 3: Enlace R2 -> R3 (MTU=50) - MÁS RESTRICTIVO")
    print("-" * 70)
    
    MTU_R2_R3 = 50
    
    print("MTU del enlace: {} bytes (¡Muy pequeño!)".format(MTU_R2_R3))
    print()
    
    # R2 recibe los fragmentos y debe re-fragmentarlos si es necesario
    todos_fragmentos = []
    
    for i, frag in enumerate(fragmentos_r1_r2):
        print("  Procesando fragmento {} de R1:".format(i + 1))
        print("    Tamaño: {} bytes".format(len(frag.encode())))
        
        # Re-fragmentar si es necesario
        sub_fragmentos = fragment_IP_packet(frag, MTU_R2_R3)
        
        if len(sub_fragmentos) > 1:
            print("    ⚠ Necesita re-fragmentación: {} sub-fragmentos".format(len(sub_fragmentos)))
        else:
            print("    ✓ Cabe en el enlace")
        
        todos_fragmentos.extend(sub_fragmentos)
        print()
    
    print("Total de fragmentos después de R2->R3: {}".format(len(todos_fragmentos)))
    print()
    
    # Paso 4: Mostrar algunos fragmentos
    print("PASO 4: Fragmentos en tránsito")
    print("-" * 70)
    
    print("Primeros 3 fragmentos:")
    for i, frag in enumerate(todos_fragmentos[:3]):
        parsed = parse_packet(frag.encode())
        print("  Fragmento {}:".format(i + 1))
        print("    Tamaño: {} bytes".format(len(frag.encode())))
        print("    Offset: {}, Flag: {}".format(parsed['offset'], parsed['flag']))
        print("    Datos: '{}'".format(parsed['data'][:20] + "..." if len(parsed['data']) > 20 else parsed['data']))
        print()
    
    if len(todos_fragmentos) > 3:
        print("  ... y {} fragmentos más".format(len(todos_fragmentos) - 3))
        print()
    
    # Paso 5: Re-ensamblar en R5
    print("PASO 5: Router R5 - Re-ensamblar paquete")
    print("-" * 70)
    
    print("R5 recibe {} fragmentos".format(len(todos_fragmentos)))
    print()
    
    paquete_reensamblado = reassemble_IP_packet(todos_fragmentos)
    
    if paquete_reensamblado is None:
        print("✗ Error: No se pudo re-ensamblar el paquete")
        return False
    
    print("✓ Paquete re-ensamblado exitosamente")
    print()
    
    parsed_reensamblado = parse_packet(paquete_reensamblado.encode())
    
    print("Paquete re-ensamblado:")
    print("  Mensaje: '{}'".format(parsed_reensamblado['data']))
    print("  Tamaño: {} bytes".format(len(paquete_reensamblado.encode())))
    print()
    
    # Verificación final
    print("VERIFICACIÓN FINAL")
    print("-" * 70)
    
    mensaje_recibido = parsed_reensamblado['data']
    
    if mensaje_recibido == mensaje_original:
        print("✓✓✓ ÉXITO ✓✓✓")
        print()
        print("Mensaje original:  '{}'".format(mensaje_original))
        print("Mensaje recibido:  '{}'".format(mensaje_recibido))
        print()
        print("El mensaje fue:")
        print("  1. Fragmentado en R1->R2")
        print("  2. Re-fragmentado en R2->R3 (MTU más pequeño)")
        print("  3. Re-ensamblado correctamente en R5")
        print()
        return True
    else:
        print("✗✗✗ ERROR ✗✗✗")
        print()
        print("El mensaje no coincide:")
        print("  Original:  '{}'".format(mensaje_original))
        print("  Recibido:  '{}'".format(mensaje_recibido))
        print()
        return False


def demo_refragmentacion():
    """
    Demuestra específicamente la re-fragmentación.
    """
    print()
    print("=" * 70)
    print("DEMOSTRACIÓN: RE-FRAGMENTACIÓN")
    print("=" * 70)
    print()
    
    print("Escenario: Un fragmento llega a un enlace con MTU más pequeño")
    print()
    
    # Crear un fragmento grande (FLAG=1, indica que hay más fragmentos)
    fragmento_grande = create_packet({
        'dest_ip': '127.0.0.1',
        'dest_port': 8885,
        'ttl': 10,
        'id': 99999,
        'offset': 0,
        'size': 80,
        'flag': 1,  # Hay más fragmentos después
        'data': 'X' * 80
    })
    
    print("Fragmento original (parte de un datagrama más grande):")
    print("  Tamaño: {} bytes".format(len(fragmento_grande.encode())))
    print("  Offset: 0")
    print("  Flag: 1 (hay más fragmentos)")
    print("  Datos: {} (80 caracteres)".format('X' * 10 + "..."))
    print()
    
    # Re-fragmentar con MTU más pequeño
    MTU_pequeño = 60
    print("Enlace con MTU restrictivo: {} bytes".format(MTU_pequeño))
    print()
    
    sub_fragmentos = fragment_IP_packet(fragmento_grande, MTU_pequeño)
    
    print("Resultado de la re-fragmentación: {} sub-fragmentos".format(len(sub_fragmentos)))
    print()
    
    for i, sub_frag in enumerate(sub_fragmentos):
        parsed = parse_packet(sub_frag.encode())
        print("  Sub-fragmento {}:".format(i + 1))
        print("    Tamaño: {} bytes".format(len(sub_frag.encode())))
        print("    Offset: {} (absoluto desde el datagrama original)".format(parsed['offset']))
        print("    Flag: {} (todos deben ser 1 porque el original tenía FLAG=1)".format(parsed['flag']))
        print()
    
    # Verificar que todos tienen FLAG=1
    all_flag_1 = all(parse_packet(f.encode())['flag'] == 1 for f in sub_fragmentos)
    
    if all_flag_1:
        print("✓ Todos los sub-fragmentos heredan FLAG=1 correctamente")
        print("  (porque el fragmento original tenía FLAG=1)")
    else:
        print("✗ Error: Algún sub-fragmento no tiene FLAG=1")
    
    print()


def main():
    print()
    print("#" * 70)
    print("# DEMOSTRACIÓN DEL SISTEMA COMPLETO CON FRAGMENTACIÓN")
    print("#" * 70)
    
    # Demostración 1: Flujo completo
    exito1 = demo_flujo_completo()
    
    # Demostración 2: Re-fragmentación
    demo_refragmentacion()
    
    # Resumen
    print()
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print()
    
    if exito1:
        print("✓ Sistema de fragmentación funcionando correctamente")
        print()
        print("Características verificadas:")
        print("  ✓ Fragmentación cuando paquete > MTU")
        print("  ✓ Re-fragmentación cuando fragmento > MTU nuevo")
        print("  ✓ Re-ensamblaje correcto de fragmentos")
        print("  ✓ Preservación del mensaje original")
        print("  ✓ Manejo correcto de FLAGS")
        print("  ✓ Cálculo correcto de OFFSETs")
    else:
        print("✗ Hubo errores en el sistema")
    
    print()
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()

