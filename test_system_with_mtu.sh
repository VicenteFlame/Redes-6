#!/bin/bash

# Script de prueba para verificar el sistema de 5 routers con MTU
# Este script inicia los 5 routers y envía un paquete simple

echo "======================================================================"
echo "PRUEBA DEL SISTEMA CON 5 ROUTERS Y MTU"
echo "======================================================================"
echo ""

# Limpiar procesos anteriores
echo "Limpiando procesos anteriores de routers..."
pkill -f "python3 router.py" 2>/dev/null
sleep 1

# Iniciar los 5 routers en segundo plano
echo "Iniciando routers..."
echo ""

echo "Iniciando R1 (puerto 8881)..."
python3 router.py 127.0.0.1 8881 rutas_R1_v3_mtu.txt > output_R1.log 2>&1 &
R1_PID=$!

echo "Iniciando R2 (puerto 8882)..."
python3 router.py 127.0.0.1 8882 rutas_R2_v3_mtu.txt > output_R2.log 2>&1 &
R2_PID=$!

echo "Iniciando R3 (puerto 8883)..."
python3 router.py 127.0.0.1 8883 rutas_R3_v3_mtu.txt > output_R3.log 2>&1 &
R3_PID=$!

echo "Iniciando R4 (puerto 8884)..."
python3 router.py 127.0.0.1 8884 rutas_R4_v3_mtu.txt > output_R4.log 2>&1 &
R4_PID=$!

echo "Iniciando R5 (puerto 8885)..."
python3 router.py 127.0.0.1 8885 rutas_R5_v3_mtu.txt > output_R5.log 2>&1 &
R5_PID=$!

echo ""
echo "Esperando 2 segundos para que los routers inicien..."
sleep 2

# Verificar que los procesos están corriendo
echo ""
echo "Verificando procesos de routers..."
ps aux | grep "python3 router.py" | grep -v grep

echo ""
echo "======================================================================"
echo "Enviando paquete de prueba desde R1 hacia R5"
echo "======================================================================"
echo ""

# Crear un mensaje de prueba simple
echo "Hola desde R1 hacia R5 con el nuevo formato y MTU" > mensaje_mtu_test.txt

# Enviar el mensaje (de R1 a R5: R1 -> R2 -> R3 -> R5)
# Headers: IP;Puerto;TTL donde el destino es R5 (8885)
echo "Enviando mensaje con headers: 127.0.0.1;8885;10"
python3 prueba_router.py 127.0.0.1\;8885\;10 127.0.0.1 8881 mensaje_mtu_test.txt

echo ""
echo "Esperando 2 segundos para que los paquetes se procesen..."
sleep 2

echo ""
echo "======================================================================"
echo "LOGS DE LOS ROUTERS"
echo "======================================================================"
echo ""

echo "--- LOG R1 (8881) ---"
cat output_R1.log
echo ""

echo "--- LOG R2 (8882) ---"
cat output_R2.log
echo ""

echo "--- LOG R3 (8883) ---"
cat output_R3.log
echo ""

echo "--- LOG R4 (8884) ---"
cat output_R4.log
echo ""

echo "--- LOG R5 (8885) ---"
cat output_R5.log
echo ""

# Detener los routers
echo "======================================================================"
echo "Deteniendo routers..."
echo "======================================================================"
kill $R1_PID $R2_PID $R3_PID $R4_PID $R5_PID 2>/dev/null
sleep 1

# Limpiar archivos temporales
rm -f mensaje_mtu_test.txt

echo ""
echo "======================================================================"
echo "PRUEBA COMPLETADA"
echo "======================================================================"
echo ""
echo "Verifique los logs anteriores para confirmar que:"
echo "  1. Los routers iniciaron correctamente"
echo "  2. Los paquetes se redirigieron mostrando el MTU"
echo "  3. El mensaje llegó al destino (R5)"
echo "  4. No hubo errores de parsing o formato"
echo ""

