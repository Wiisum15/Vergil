import socket
import json
import time

def detect_govee_devices():
    """
    Detects Govee devices on the local network using UDP broadcast.
    Use when you want to find Govee devices connected to your local network. This function sends a broadcast message and listens for responses from Govee devices.
    """

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("", 4002))
        sock.settimeout(2)

        sock.sendto(json.dumps({"msg": {"cmd": "scan", "data": {"account_topic": "reserve"}}}).encode(), ("239.255.255.250", 4001))
   

        while True:
            try:
                data, addr = sock.recvfrom(4096)
                return(f"Received data from {addr}: {json.loads(data.decode('utf-8'))}")
            except socket.timeout:
                break

def turn_govee_command(device_ip: str, value: int):
    """
    Sends a command to turn a Govee device on or off.
    Use when you want to control the power state of a Govee device. The value should be 1 for "on" and 0 for "off".
    Use after detecting the device with detect_govee_devices() to get the device's IP address.
    
    Parameters:
    - device_ip: The IP address of the Govee device. (str)
    - value: The power state to set (int, 1 for "on", 0 for "off").
    """

    print(f"Sending command to {device_ip} with value {value}")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(json.dumps({"msg": {"cmd": "turn", "data": {"value": value}}}).encode(), (device_ip, 4003))
        return f"Sent command to {device_ip}"
    

def set_govee_color(device_ip: str, r: int, g: int, b: int):
    """
    Sets the color of a Govee device.
    Use when you want to change the color of a Govee device. The r, g, and b parameters should be integers between 0 and 255 representing the red, green, and blue color components, respectively.
    Use after detecting the device with detect_govee_devices() to get the device's IP address.
    
    Parameters:
    - device_ip: The IP address of the Govee device. (str)
    - r: The red color component (int, 0-255).
    - g: The green color component (int, 0-255).
    - b: The blue color component (int, 0-255).
    """
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(json.dumps({"msg": {"cmd": "colorwc", "data": {"color": {"r": r, "g": g, "b": b}}}}).encode(), (device_ip, 4003))

    return f"Sent color command to {device_ip} with RGB values ({r}, {g}, {b})"

def set_govee_brightness(device_ip: str, brightness: int):
    """
    Sets the brightness of a Govee device.
    Use when you want to control the brightness of a Govee device. The brightness parameter should be an integer between 0 and 100.
    Use after detecting the device with detect_govee_devices() to get the device's IP address.
    
    Parameters:
    - device_ip: The IP address of the Govee device. (str)
    - brightness: The brightness level to set (int, 0-100).
    """
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.sendto(json.dumps({"msg": {"cmd": "brightness", "data": {"value": brightness}}}).encode(), (device_ip, 4003))
    return f"Sent brightness command to {device_ip} with value {brightness}"