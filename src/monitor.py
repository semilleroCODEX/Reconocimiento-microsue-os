"""Programa 1: monitor en tiempo real (ventana de OpenCV).

Responsable: Liseth Roa (frente A).
Ejecución prevista: python src/monitor.py
Flujo: docs/03_casos_de_uso.md, actividad 1.
"""


def main():
    """Abre la cámara, analiza cada cuadro, emite la alarma N1 y guarda los eventos.

    Pasos previstos (día 4):
    1. Crear la sesión en la base de datos.
    2. Leer cuadros, llamar a vision.analizar_cuadro y a TemporizadorCierre.actualizar.
    3. Ante un evento nuevo: alarma N1, registrar evento y evaluar N2/N3 con alerts.
    4. Mostrar EAR, estado y FPS en la ventana.
    5. Con la tecla q: cerrar la sesión, liberar la cámara y cerrar la ventana.
    """
    # Pendiente: día 4
    raise NotImplementedError("Pendiente: día 4 (Liseth)")


# Solo se ejecuta cuando el archivo se corre directamente
if __name__ == "__main__":
    main()
