#!/usr/bin/env python3
"""Topside pilot CLI for RC Submarine V3.
Works over Primary Link (Ethernet UDP to Pi Zero 2 W) OR Backup Link (direct CP2102 USB-serial at 57600 baud).
"""
import argparse, socket, sys, time

try:
    import serial
except ImportError:
    serial = None


def xor_crc(s: str) -> str:
    c = 0
    for b in s.encode("ascii"):
        c ^= b
    return f"{c:02X}"


def frame(body: str) -> bytes:
    return f"{body}*{xor_crc(body)}\n".encode("ascii")


def main():
    ap = argparse.ArgumentParser(description="RC Sub V3 Topside Pilot")
    ap.add_argument("--mode", choices=["udp", "serial"], default="udp")
    ap.add_argument("--host", default="192.168.2.2", help="Pi Zero 2 W IP on W5500 Ethernet")
    ap.add_argument("--port", type=int, default=5005)
    ap.add_argument("--serial-dev", default="/dev/ttyUSB0", help="CP2102 backup tether serial port")
    ap.add_argument("--baud", type=int, default=57600)
    args = ap.parse_args()

    sock = ser = None
    if args.mode == "udp":
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(0.05)
        target = (args.host, args.port)
        send = lambda b: sock.sendto(b, target)
        def recv():
            try:
                return sock.recvfrom(512)[0].decode("ascii", errors="replace").strip()
            except socket.timeout:
                return ""
    else:
        if serial is None:
            sys.exit("pyserial not installed: pip3 install pyserial")
        ser = serial.Serial(args.serial_dev, args.baud, timeout=0.05)
        send = lambda b: ser.write(b)
        recv = lambda: ser.readline().decode("ascii", errors="replace").strip()

    print("Commands: arm | disarm | bench | stab | manual | surface | estop | reset_leak | go <surge> <yaw> <heave> | quit")
    surge = yaw = heave = 0.0
    armed = 0
    try:
        while True:
            cmd = input("sub> ").strip()
            if not cmd:
                send(frame(f"CMD,{surge:.2f},{yaw:.2f},{heave:.2f},0.00,{armed}"))
            elif cmd == "quit":
                send(frame("ESTOP"))
                break
            elif cmd == "arm":
                surge = yaw = heave = 0.0
                armed = 1
                send(frame("CMD,0.00,0.00,0.00,0.00,1"))
            elif cmd == "disarm":
                armed = 0
                surge = yaw = heave = 0.0
                send(frame("CMD,0.00,0.00,0.00,0.00,0"))
            elif cmd in ("estop", "surface", "reset_leak"):
                armed = 0
                send(frame(cmd.upper()))
            elif cmd in ("bench", "stab", "manual"):
                send(frame(f"MODE,{cmd.upper()}"))
            elif cmd.startswith("go "):
                parts = cmd.split()
                if len(parts) == 4:
                    surge, yaw, heave = float(parts[1]), float(parts[2]), float(parts[3])
                    send(frame(f"CMD,{surge:.2f},{yaw:.2f},{heave:.2f},0.00,{armed}"))
            else:
                send(frame(cmd))
            time.sleep(0.05)
            for _ in range(3):
                line = recv()
                if line:
                    print("  <-", line)
    finally:
        if sock: sock.close()
        if ser: ser.close()


if __name__ == "__main__":
    main()
