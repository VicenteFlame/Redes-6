#!/bin/bash

# Script para iniciar los 5 routers con MTU

echo "======================================================================"
echo "INICIANDO 5 ROUTERS CON MTU"
echo "======================================================================"
echo ""

# Limpiar procesos anteriores
echo "Limpiando procesos anteriores..."
pkill -f "python3 router.py" 2>/dev/null
sleep 1

# Crear directorio para logs
mkdir -p logs

# Iniciar los 5 routers
echo "Iniciando R1 (puerto 8881)..."
python3 router.py 127.0.0.1 8881 rutas_R1_v3_mtu.txt > logs/R1.log 2>&1 &
R1_PID=$!

echo "Iniciando R2 (puerto 8882)..."
python3 router.py 127.0.0.1 8882 rutas_R2_v3_mtu.txt > logs/R2.log 2>&1 &
R2_PID=$!

echo "Iniciando R3 (puerto 8883)..."
python3 router.py 127.0.0.1 8883 rutas_R3_v3_mtu.txt > logs/R3.log 2>&1 &
R3_PID=$!

echo "Iniciando R4 (puerto 8884)..."
python3 router.py 127.0.0.1 8884 rutas_R4_v3_mtu.txt > logs/R4.log 2>&1 &
R4_PID=$!

echo "Iniciando R5 (puerto 8885)..."
python3 router.py 127.0.0.1 8885 rutas_R5_v3_mtu.txt > logs/R5.log 2>&1 &
R5_PID=$!

echo ""
echo "Esperando 2 segundos para que los routers inicien..."
sleep 2

echo ""
echo "Routers iniciados:"
echo "  R1: PID=$R1_PID (puerto 8881)"
echo "  R2: PID=$R2_PID (puerto 8882)"
echo "  R3: PID=$R3_PID (puerto 8883)"
echo "  R4: PID=$R4_PID (puerto 8884)"
echo "  R5: PID=$R5_PID (puerto 8885)"
echo ""
echo "Para detener los routers: pkill -f 'python3 router.py'"
echo "Para ver logs: tail -f logs/RX.log"
echo ""
echo "======================================================================"

