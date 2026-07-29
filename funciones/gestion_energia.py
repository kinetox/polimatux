import subprocess

# Windows trae "planes de energía" predefinidos con estos identificadores estándar
PLANES = {
    "ahorro": "a1841308-3541-4fab-bc81-f71556f20b4a",
    "equilibrado": "381b4222-f694-41f0-9685-ff5bb260df2e",
    "rendimiento": "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
}

def cambiar_plan_energia(nombre_plan):
    nombre_plan = nombre_plan.lower().strip()
    id_plan = PLANES.get(nombre_plan)

    if not id_plan:
        print(f"No reconozco el plan '{nombre_plan}'. Opciones: {list(PLANES.keys())}")
        return

    subprocess.run(["powercfg", "/setactive", id_plan], capture_output=True)
    print(f"Plan de energía cambiado a: {nombre_plan}")

def consultar_plan_actual():
    resultado = subprocess.run(["powercfg", "/getactivescheme"], capture_output=True, text=True)
    print(resultado.stdout)

# Prueba directa
if __name__ == "__main__":
    print("Plan actual:")
    consultar_plan_actual()

    opcion = input("\n¿A qué plan quieres cambiar? (ahorro/equilibrado/rendimiento): ")
    cambiar_plan_energia(opcion)

    print("\nPlan después del cambio:")
    consultar_plan_actual()