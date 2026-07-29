import sounddevice as sd

print("Dispositivos de audio disponibles:\n")
print(sd.query_devices())
print("\nDispositivo de entrada por defecto:")
print(sd.query_devices(kind='input'))