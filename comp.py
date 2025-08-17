import serial.tools.list_ports

def list_com_ports():
    ports = serial.tools.list_ports.comports()
    if not ports:
        print("No COM ports found.")
    else:
        print("Available COM Ports:\n")
        for port in ports:
            print(f"{port.device} - {port.description}")

list_com_ports()