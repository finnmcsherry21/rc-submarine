#!/usr/bin/env python3
"""Raspberry Pi Zero 2 W companion bridge for RC Submarine V3.
Bridges topside Ethernet UDP (port 5005) <-> ESP32 UART1 (/dev/serial0, 115200 baud)
and monitors Blue Robotics SOS leak Channel A on Pi GPIO17 (pin 11) as an independent backup.
"""
import argparse, socket, sys, time

try:
    import serial
except ImportError:
    serial = None

try:
    import RPi.GPIO as GPIO
except ImportError:
    GPIO = None


def main():
    ap = argparse.ArgumentParser(description="RC Sub V3 Pi Zero 2 W Ethernet-to-ESP32 bridge")
    ap.add_argument("--uart", default="/dev/serial0", help="ESP32 UART device")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--listen-port", type=int, default=5005)
    ap.add_argument("--sos-gpio", type=int, default=17, help="BCM GPIO for SOS leak board")
    args = ap.parse_args()

    if serial is None:
        sys.exit("pyserial not installed: pip3 install pyserial")

    if GPIO is not None:
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(args.sos_gpio, GPIO.IN)

    ser = serial.Serial(args.uart, args.baud, timeout=0.01)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", args.listen_port))
    sock.setblocking(False)
    topside_addr = None

    print(f"[pi_bridge] UART {args.uart}@{args.baud} <-> UDP :{args.listen_port}")
    try:
        while True:
            # 1. Topside UDP -> ESP32 UART1
            try:
                data, addr = sock.recvfrom(512)
                topside_addr = addr
                if data:
                    ser.write(data if data.endswith(b"\n") else data + b"\n")
            except BlockingIOError:
                pass

            # 2. ESP32 UART1 -> Topside UDP
            line = ser.readline()
            if line and topside_addr is not None:
                sock.sendto(line, topside_addr)

            # 3. Independent Pi GPIO17 SOS leak monitor
            if GPIO is not None and GPIO.input(args.sos_gpio) == GPIO.HIGH:
                if topside_addr is not None:
                    sock.sendto(b"ALARM,PI_GPIO17_LEAK,SURFACE_NOW\n", topside_addr)
                time.sleep(0.05)
    finally:
        ser.close()
        sock.close()
        if GPIO is not None:
            GPIO.cleanup()


if __name__ == "__main__":
    main()
