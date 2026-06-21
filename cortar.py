'''
Script para fragmentar audios pesados en trozos más manejables.
Desarrollado para el equipo de Info / DSML.

Usa FFmpeg para hacer el corte sin re-codificar (parámetro -c copy), 
lo que lo hace prácticamente instantáneo.

Autor: DSML
Email: marketing_j@sociograph.es
'''

import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import os
import sys
from PIL import Image, ImageTk

def obtener_ruta_base():
    """
    Gestiona las rutas tanto si se ejecuta como script .py 
    como si es un ejecutable compilado con PyInstaller.
    """
    if hasattr(sys, '_MEIPASS'):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

# Configuración de rutas base
RUTA_BASE = obtener_ruta_base()

class AudioSplitterSG:
    def __init__(self, ventana):
        self.root = ventana
        self.root.title("SG Audio Fragmenter")
        self.root.geometry("480x320")
        self.root.configure(padx=20, pady=20)
        
        # Variables de estado
        self.archivo_seleccionado = tk.StringVar()
        self.carpeta_destino = ""
        
        # --- UI ---
        tk.Label(ventana, text="Selecciona el archivo de audio:", font=("Arial", 10, "bold")).pack(anchor="w")
        
        frame_input = tk.Frame(ventana)
        frame_input.pack(fill="x", pady=5)
        
        self.entry_ruta = tk.Entry(frame_input, textvariable=self.archivo_seleccionado, state="readonly")
        self.entry_ruta.pack(side="left", fill="x", expand=True)
        
        tk.Button(frame_input, text="Explorar", command=self.seleccionar_audio).pack(side="right", padx=5)
        
        tk.Label(ventana, text="Duración de cada fragmento (minutos):").pack(anchor="w", pady=(15, 0))
        
        frame_ajustes = tk.Frame(ventana)
        frame_ajustes.pack(fill="x", pady=5)
        
        # Spinbox para los minutos, 30 por defecto me parece lo más estándar
        self.spin_minutos = tk.Spinbox(frame_ajustes, from_=1, to=500, increment=1, width=10)
        self.spin_minutos.delete(0, "end")
        self.spin_minutos.insert(0, "30")
        self.spin_minutos.pack(side="left")
        
        # Logo de la empresa (si existe)
        try:
            path_logo = os.path.join(RUTA_BASE, "logo.png")
            img = Image.open(path_logo)
            img.thumbnail((80, 80))
            self.render_logo = ImageTk.PhotoImage(img)
            tk.Label(frame_ajustes, image=self.render_logo).pack(side="right", padx=10)
        except Exception:
            # Si falla el logo, no pasa nada, ponemos un placeholder o simplemente nada
            pass
        
        # Botones de acción
        self.btn_cortar = tk.Button(ventana, text="INICIAR PROCESO", command=self.ejecutar_corte, 
                                   bg="#005691", fg="white", font=("Arial", 10, "bold"), height=2)
        self.btn_cortar.pack(fill="x", pady=(20, 10))
        
        self.btn_abrir = tk.Button(ventana, text="Abrir carpeta de salida", command=self.abrir_folder, 
                                  state="disabled")
        self.btn_abrir.pack(fill="x")

    def seleccionar_audio(self):
        tipos = (
            ("Archivos de audio", "*.mp3 *.wav *.m4a *.aac *.flac *.ogg"),
            ("Todos los archivos", "*.*")
        )
        ruta = filedialog.askopenfilename(title="Seleccionar archivo para cortar", filetypes=tipos)
        if ruta:
            self.archivo_seleccionado.set(ruta)
            self.carpeta_destino = os.path.dirname(ruta)
            self.btn_abrir.config(state="disabled")

    def ejecutar_corte(self):
        entrada = self.archivo_seleccionado.get()
        if not entrada:
            messagebox.showwarning("Falta archivo", "Por favor, selecciona primero un archivo de audio.")
            return

        try:
            minutos = int(self.spin_minutos.get())
            if minutos <= 0: raise ValueError
        except ValueError:
            messagebox.showerror("Error de entrada", "La duración debe ser un número entero positivo.")
            return

        # FFmpeg trabaja en segundos
        segundos_segmento = minutos * 60
        
        base = os.path.basename(entrada)
        nombre, ext = os.path.splitext(base)
        
        # El patrón %d hará que ffmpeg numere los archivos automáticamente
        formato_salida = os.path.join(self.carpeta_destino, f"{nombre}_parte_%03d{ext}")

        # Localizamos el binario de ffmpeg
        if hasattr(sys, 'frozen'):
            dir_ejecucion = os.path.dirname(sys.executable)
        else:
            dir_ejecucion = os.path.dirname(os.path.abspath(__file__))
            
        ffmpeg_bin = os.path.join(dir_ejecucion, "ffmpeg.exe" if os.name == 'nt' else "ffmpeg")
        
        # Si no está en la carpeta local, intentamos usar el del sistema global
        if not os.path.exists(ffmpeg_bin):
            ffmpeg_bin = "ffmpeg"

        # Comando optimizado: usamos -c copy para que sea instantáneo y no pierda calidad
        comando = [
            ffmpeg_bin,
            "-y", 
            "-i", entrada,
            "-f", "segment",
            "-segment_time", str(segundos_segmento),
            "-c", "copy",
            formato_salida
        ]

        try:
            # Ocultamos la ventana de consola en Windows para que quede más "limpio"
            flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            
            subprocess.run(comando, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=flags)
            
            messagebox.showinfo("Éxito", f"Proceso finalizado.\nLos fragmentos están en:\n{self.carpeta_destino}")
            self.btn_abrir.config(state="normal")
            
        except FileNotFoundError:
            messagebox.showerror("FFmpeg no encontrado", "No se ha detectado FFmpeg. Asegúrate de que ffmpeg.exe está en la carpeta del programa.")
        except subprocess.CalledProcessError as e:
            error_log = e.stderr.decode('utf-8', errors='ignore')
            messagebox.showerror("Error de FFmpeg", f"Hubo un problema al procesar el audio:\n{error_log}")
        except Exception as e:
            messagebox.showerror("Error inesperado", f"Ocurrió un error: {str(e)}")

    def abrir_folder(self):
        """Abre el explorador de archivos en la carpeta de salida."""
        if self.carpeta_destino and os.path.exists(self.carpeta_destino):
            if os.name == 'nt':
                os.startfile(self.carpeta_destino)
            else:
                subprocess.run(['open' if sys.platform == 'darwin' else 'xdg-open', self.carpeta_destino])

if __name__ == "__main__":
    app_root = tk.Tk()
    # Icono si existiera
    # app_root.iconbitmap(os.path.join(RUTA_BASE, "favicon.ico")) 
    ui = AudioSplitterSG(app_root)
    app_root.mainloop()