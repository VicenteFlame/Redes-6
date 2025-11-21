import socket
import sys

# Variable global para mantener el estado de round-robin
# Estructura: {destination_key: index}
# destination_key es una tupla (dest_ip, port_start, port_end)
round_robin_state = {}

# Variable global para almacenar fragmentos recibidos
# Estructura: {ID: [lista de fragmentos]}
# Almacena los fragmentos que llegan a este router (no los que se forwardean)
fragment_buffer = {}


def format_number(num, digits):
    """
    Formatea un número como string con cantidad fija de dígitos, rellenando con ceros a la izquierda.
    
    Args:
        num: Número a formatear (int)
        digits: Cantidad de dígitos deseados (int)
    
    Returns:
        String del número con ceros a la izquierda (ej: format_number(42, 8) -> "00000042")
    """
    return str(num).zfill(digits)


def parse_packet(IP_packet):
    """
    Extrae los headers y datos del paquete IP recibido con soporte para fragmentación.
    
    Args:
        IP_packet: Paquete en bytes con formato: IP;Puerto;TTL;ID;Offset;Tamaño;FLAG;mensaje
    
    Returns:
        Diccionario con las siguientes claves:
        - 'dest_ip': IP de destino (string)
        - 'dest_port': Puerto de destino (int)
        - 'ttl': Time To Live (int)
        - 'id': Identification number (int)
        - 'offset': Offset en bytes (int)
        - 'size': Tamaño del mensaje en bytes (int)
        - 'flag': More fragments flag (int, 0 o 1)
        - 'data': Mensaje/datos (string)
    """
    # Decodificar el paquete de bytes a string
    packet_str = IP_packet.decode()
    
    # Dividir por ';' máximo en 8 partes
    parts = packet_str.split(';', 7)
    
    if len(parts) != 8:
        raise ValueError("Formato de paquete inválido")
    
    parsed_packet = {
        'dest_ip': parts[0],
        'dest_port': int(parts[1]),
        'ttl': int(parts[2]),
        'id': int(parts[3]),
        'offset': int(parts[4]),
        'size': int(parts[5]),
        'flag': int(parts[6]),
        'data': parts[7]
    }
    
    return parsed_packet


def create_packet(parsed_IP_packet):
    """
    Crea un paquete IP en formato string a partir de la estructura parseada con soporte para fragmentación.
    
    Args:
        parsed_IP_packet: Diccionario con claves 'dest_ip', 'dest_port', 'ttl', 'id', 'offset', 'size', 'flag', 'data'
    
    Returns:
        String con formato: IP;Puerto;TTL;ID;Offset;Tamaño;FLAG;mensaje
        Donde:
        - Puerto: 4 dígitos
        - TTL: 3 dígitos
        - ID: 8 dígitos
        - Offset: 8 dígitos
        - Tamaño: 8 dígitos
        - FLAG: 1 dígito
    """
    packet_str = "{};{};{};{};{};{};{};{}".format(
        parsed_IP_packet['dest_ip'],
        format_number(parsed_IP_packet['dest_port'], 4),
        format_number(parsed_IP_packet['ttl'], 3),
        format_number(parsed_IP_packet['id'], 8),
        format_number(parsed_IP_packet['offset'], 8),
        format_number(parsed_IP_packet['size'], 8),
        parsed_IP_packet['flag'],
        parsed_IP_packet['data']
    )
    
    return packet_str


def fragment_IP_packet(IP_packet, MTU):
    """
    Fragmenta un datagrama IP si su tamaño excede el MTU del enlace.
    
    Args:
        IP_packet: Paquete IP en bytes o string
        MTU: Maximum Transmission Unit del enlace en bytes
    
    Returns:
        Lista de fragmentos (cada fragmento es un string)
        - Si el paquete cabe en el MTU: retorna [IP_packet]
        - Si no cabe: retorna lista de fragmentos
    """
    # Convertir a bytes si es necesario para calcular tamaño
    if isinstance(IP_packet, str):
        IP_packet_bytes = IP_packet.encode()
        IP_packet_str = IP_packet
    else:
        IP_packet_bytes = IP_packet
        IP_packet_str = IP_packet.decode()
    
    # Verificar si el paquete cabe en el MTU
    packet_size = len(IP_packet_bytes)
    
    if packet_size <= MTU:
        # El paquete cabe, no necesita fragmentación
        return [IP_packet_str]
    
    # El paquete necesita fragmentación
    # Parsear el paquete original
    parsed_packet = parse_packet(IP_packet_bytes)
    
    # Extraer información del paquete original
    dest_ip = parsed_packet['dest_ip']
    dest_port = parsed_packet['dest_port']
    ttl = parsed_packet['ttl']
    packet_id = parsed_packet['id']
    original_offset = parsed_packet['offset']
    original_flag = parsed_packet['flag']
    original_data = parsed_packet['data']
    original_data_bytes = original_data.encode()
    
    # Calcular el tamaño del header (siempre es fijo: 48 bytes para IP 127.0.0.1)
    # Formato: 127.0.0.1;PPPP;TTT;IIIIIIII;OOOOOOOO;SSSSSSSS;F;
    # donde P=puerto(4), T=ttl(3), I=id(8), O=offset(8), S=size(8), F=flag(1)
    sample_header = "{};{};{};{};{};{};{};".format(
        dest_ip,
        format_number(dest_port, 4),
        format_number(ttl, 3),
        format_number(packet_id, 8),
        format_number(0, 8),
        format_number(0, 8),
        0
    )
    header_size = len(sample_header.encode())
    
    # Calcular cuántos bytes de datos podemos poner en cada fragmento
    max_data_per_fragment = MTU - header_size
    
    if max_data_per_fragment <= 0:
        raise ValueError("MTU demasiado pequeño para fragmentar (MTU={}, header={})".format(MTU, header_size))
    
    # Crear fragmentos
    fragments = []
    data_offset = 0
    
    while data_offset < len(original_data_bytes):
        # Calcular cuántos bytes de datos van en este fragmento
        remaining_data = len(original_data_bytes) - data_offset
        fragment_data_size = min(max_data_per_fragment, remaining_data)
        
        # Extraer los datos para este fragmento
        fragment_data_bytes = original_data_bytes[data_offset:data_offset + fragment_data_size]
        fragment_data = fragment_data_bytes.decode()
        
        # Calcular el offset absoluto (offset original + offset actual)
        fragment_offset = original_offset + data_offset
        
        # Determinar el flag para este fragmento
        is_last_fragment = (data_offset + fragment_data_size >= len(original_data_bytes))
        
        if original_flag == 1:
            # Si el paquete original tenía FLAG=1 (había más fragmentos),
            # todos los nuevos fragmentos deben tener FLAG=1
            fragment_flag = 1
        else:
            # Si el paquete original tenía FLAG=0 (era el último),
            # solo el último nuevo fragmento tiene FLAG=0, el resto FLAG=1
            fragment_flag = 0 if is_last_fragment else 1
        
        # Crear el fragmento
        fragment_packet = {
            'dest_ip': dest_ip,
            'dest_port': dest_port,
            'ttl': ttl,
            'id': packet_id,
            'offset': fragment_offset,
            'size': fragment_data_size,
            'flag': fragment_flag,
            'data': fragment_data
        }
        
        # Convertir a string y añadir a la lista
        fragment_str = create_packet(fragment_packet)
        fragments.append(fragment_str)
        
        # Avanzar al siguiente fragmento
        data_offset += fragment_data_size
    
    return fragments


def reassemble_IP_packet(fragment_list):
    """
    Re-ensambla un paquete IP a partir de una lista de fragmentos.
    
    Args:
        fragment_list: Lista de fragmentos IP (strings)
    
    Returns:
        String con el paquete IP re-ensamblado, o None si la lista está incompleta
    """
    # Si la lista está vacía, retornar None
    if not fragment_list or len(fragment_list) == 0:
        return None
    
    # Si hay un solo elemento, verificar si es un paquete completo o un fragmento incompleto
    if len(fragment_list) == 1:
        fragment_str = fragment_list[0]
        # Convertir a bytes si es necesario
        if isinstance(fragment_str, bytes):
            fragment_bytes = fragment_str
        else:
            fragment_bytes = fragment_str.encode()
        
        parsed = parse_packet(fragment_bytes)
        
        # Un paquete completo (sin fragmentar) tiene offset=0 y flag=0
        if parsed['offset'] == 0 and parsed['flag'] == 0:
            # Es un paquete completo, retornarlo tal cual
            return fragment_str if isinstance(fragment_str, str) else fragment_str.decode()
        else:
            # Es un fragmento incompleto (o falta el inicio, o hay más fragmentos)
            return None
    
    # Parsear todos los fragmentos
    parsed_fragments = []
    for frag in fragment_list:
        if isinstance(frag, bytes):
            frag_bytes = frag
        else:
            frag_bytes = frag.encode()
        parsed_fragments.append(parse_packet(frag_bytes))
    
    # Ordenar por offset
    parsed_fragments.sort(key=lambda x: x['offset'])
    
    # Verificar que la lista está completa
    # 1. Debe empezar en offset 0
    if parsed_fragments[0]['offset'] != 0:
        return None
    
    # 2. Verificar continuidad: cada fragmento debe comenzar donde terminó el anterior
    expected_offset = 0
    for i, frag in enumerate(parsed_fragments):
        if frag['offset'] != expected_offset:
            # Hay un hueco en los fragmentos
            return None
        expected_offset += frag['size']
    
    # 3. El último fragmento debe tener flag=0
    if parsed_fragments[-1]['flag'] != 0:
        # Falta el último fragmento
        return None
    
    # 4. Todos los fragmentos excepto el último deben tener flag=1
    for i in range(len(parsed_fragments) - 1):
        if parsed_fragments[i]['flag'] != 1:
            # Un fragmento intermedio no tiene flag=1
            return None
    
    # La lista está completa, reconstruir el paquete
    # Usar los headers del primer fragmento (todos deben tener los mismos headers base)
    first_fragment = parsed_fragments[0]
    
    # Reconstruir el mensaje completo
    complete_data = ""
    for frag in parsed_fragments:
        complete_data += frag['data']
    
    # Crear el paquete completo con offset=0, flag=0 y el tamaño total
    complete_packet = {
        'dest_ip': first_fragment['dest_ip'],
        'dest_port': first_fragment['dest_port'],
        'ttl': first_fragment['ttl'],
        'id': first_fragment['id'],
        'offset': 0,
        'size': len(complete_data.encode()),
        'flag': 0,
        'data': complete_data
    }
    
    return create_packet(complete_packet)


def check_routes(routes_file_name, destination_address):
    """
    Revisa la tabla de rutas para encontrar el siguiente salto.
    Implementa round-robin cuando hay múltiples rutas posibles.
    Ahora también retorna el MTU del enlace.
    
    Args:
        routes_file_name: Nombre del archivo que contiene la tabla de rutas
        destination_address: Tupla (IP, puerto) de destino
    
    Returns:
        Tupla ((next_hop_IP, next_hop_puerto), MTU) del siguiente salto, o (None, None) si no hay ruta
    """
    global round_robin_state
    
    dest_ip, dest_port = destination_address
    
    try:
        # Primero, recolectar todas las rutas que coinciden con el destino
        matching_routes = []
        
        with open(routes_file_name, 'r') as f:
            for line in f:
                line = line.strip()
                # Ignorar líneas vacías y comentarios
                if line and not line.startswith('#'):
                    parts = line.split()
                    # Soportar tanto formato antiguo (5 campos) como nuevo (6 campos con MTU)
                    if len(parts) >= 5:
                        route_ip = parts[0]
                        port_start = int(parts[1])
                        port_end = int(parts[2])
                        gateway_ip = parts[3]
                        gateway_port = int(parts[4])
                        # Si hay MTU, leerlo; sino, usar None
                        mtu = int(parts[5]) if len(parts) >= 6 else None
                        
                        # Verificar si el destino coincide con esta ruta
                        if route_ip == dest_ip and port_start <= dest_port <= port_end:
                            matching_routes.append({
                                'route_ip': route_ip,
                                'port_start': port_start,
                                'port_end': port_end,
                                'gateway_ip': gateway_ip,
                                'gateway_port': gateway_port,
                                'mtu': mtu
                            })
        
        # Si no hay rutas, retornar None, None
        if len(matching_routes) == 0:
            return None, None
        
        # Si solo hay una ruta, retornarla directamente
        if len(matching_routes) == 1:
            return ((matching_routes[0]['gateway_ip'], matching_routes[0]['gateway_port']), 
                    matching_routes[0]['mtu'])
        
        # Si hay múltiples rutas, usar round-robin
        # La clave para identificar el área de red es (dest_ip, port_start, port_end)
        # de la primera ruta que coincidió (todas deberían tener el mismo rango)
        destination_key = (matching_routes[0]['route_ip'], 
                          matching_routes[0]['port_start'], 
                          matching_routes[0]['port_end'])
        
        # Obtener el índice actual de round-robin para esta área de red
        if destination_key not in round_robin_state:
            round_robin_state[destination_key] = 0
        
        # Obtener la ruta usando round-robin
        current_index = round_robin_state[destination_key]
        selected_route = matching_routes[current_index]
        
        # Actualizar el índice para la próxima vez (circular)
        round_robin_state[destination_key] = (current_index + 1) % len(matching_routes)
        
        return ((selected_route['gateway_ip'], selected_route['gateway_port']), 
                selected_route['mtu'])
    
    except FileNotFoundError:
        print("Error: No se encontró el archivo de rutas '{}'".format(routes_file_name))
        return None, None


def main():
    # Verificar que se recibieron los 3 argumentos necesarios
    if len(sys.argv) != 4:
        print("Uso: python3 router.py <router_IP> <router_puerto> <router_rutas.txt>")
        sys.exit(1)
    
    # Obtener parámetros de línea de comandos
    router_ip = sys.argv[1]
    router_port = int(sys.argv[2])
    routes_file = sys.argv[3]
    
    # Mostrar información del router
    print("=== Iniciando Router ===")
    print("IP: {}".format(router_ip))
    print("Puerto: {}".format(router_port))
    print("Tabla de rutas: {}".format(routes_file))
    print()
    
    # Crear socket UDP (no orientado a conexión)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Vincular el socket al par (IP, puerto)
    try:
        sock.bind((router_ip, router_port))
        print("Router escuchando en {}:{}".format(router_ip, router_port))
        print("Esperando paquetes...\n")
    except Exception as e:
        print("Error al vincular el socket: {}".format(e))
        sys.exit(1)
    
    # Escuchar de forma bloqueante
    while True:
        try:
            # Recibir datos de forma bloqueante
            data, addr = sock.recvfrom(4096)
            
            # Parsear el paquete
            parsed_packet = parse_packet(data)
            dest_ip = parsed_packet['dest_ip']
            dest_port = parsed_packet['dest_port']
            ttl = parsed_packet['ttl']
            pkt_id = parsed_packet['id']
            offset = parsed_packet['offset']
            size = parsed_packet['size']
            flag = parsed_packet['flag']
            message = parsed_packet['data']
            
            paquete_ip = "{}:{}:{}:{}".format(dest_ip, dest_port, ttl, message)
            destination_address = "{}:{}".format(dest_ip, dest_port)
            
            # Verificar si TTL es 0 o menor
            if ttl <= 0:
                print("Se recibio paquete {} con TTL 0".format(paquete_ip))
                continue
            
            # Verificar si el paquete es para este router
            if dest_ip == router_ip and dest_port == router_port:
                # El paquete es para este router
                global fragment_buffer
                
                # Almacenar el fragmento/paquete en el buffer usando el ID como llave
                if pkt_id not in fragment_buffer:
                    fragment_buffer[pkt_id] = []
                
                # Agregar el paquete actual a la lista de fragmentos para este ID
                # Crear el paquete string con el TTL actual
                current_packet_str = create_packet(parsed_packet)
                fragment_buffer[pkt_id].append(current_packet_str)
                
                # Intentar re-ensamblar la lista de fragmentos para este ID
                reassembled_packet = reassemble_IP_packet(fragment_buffer[pkt_id])
                
                if reassembled_packet is not None:
                    # El paquete se re-ensambló exitosamente
                    # Parsear el paquete re-ensamblado para obtener el mensaje
                    reassembled_parsed = parse_packet(reassembled_packet.encode())
                    
                    # Imprimir solo el contenido (sin headers)
                    print(reassembled_parsed['data'])
                    
                    # Limpiar el buffer para este ID ya que el paquete está completo
                    del fragment_buffer[pkt_id]
                # Si reassembled_packet es None, seguir esperando más fragmentos
            else:
                # El paquete no es para este router, buscar ruta
                next_hop, mtu = check_routes(routes_file, (dest_ip, dest_port))
                
                if next_hop:
                    next_hop_ip, next_hop_port = next_hop
                    direccion_router_actual = "{}:{}".format(router_ip, router_port)
                    direccion_next_hop = "{}:{}".format(next_hop_ip, next_hop_port)
                    
                    # Imprimir mensaje de redirección (incluir MTU si está disponible)
                    if mtu is not None:
                        print("redirigiendo paquete {} con destino final {} desde {} hacia {} (MTU: {})".format(
                            paquete_ip, destination_address, direccion_router_actual, direccion_next_hop, mtu))
                    else:
                        print("redirigiendo paquete {} con destino final {} desde {} hacia {}".format(
                            paquete_ip, destination_address, direccion_router_actual, direccion_next_hop))
                    
                    # Decrementar TTL antes de reenviar
                    parsed_packet['ttl'] = ttl - 1
                    
                    # Si el siguiente salto es el router default (puerto 7000),
                    # modificar el destino del paquete para que sea el default
                    if next_hop_port == 7000:
                        parsed_packet['dest_ip'] = next_hop_ip
                        parsed_packet['dest_port'] = next_hop_port
                    
                    # Crear el paquete con TTL decrementado
                    packet_to_send = create_packet(parsed_packet)
                    
                    # Fragmentar el paquete si es necesario (usando el MTU del enlace)
                    if mtu is not None:
                        fragments = fragment_IP_packet(packet_to_send, mtu)
                    else:
                        # Si no hay MTU, no fragmentar
                        fragments = [packet_to_send]
                    
                    # Enviar cada fragmento
                    for fragment in fragments:
                        sock.sendto(fragment.encode(), (next_hop_ip, next_hop_port))
                else:
                    # No hay ruta disponible
                    print("No hay rutas hacia {} para paquete {}".format(destination_address, paquete_ip))
        
        except KeyboardInterrupt:
            print("\n\nCerrando router...")
            break
        except Exception as e:
            print("Error al procesar paquete: {}".format(e))
    
    # Cerrar socket
    sock.close()
    print("Router cerrado.")


if __name__ == "__main__":
    main()

