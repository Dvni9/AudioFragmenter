# AudioFragmenter

Herramienta de escritorio en Python para dividir y fragmentar pistas de audio de larga duración de forma rápida y precisa.

> **Categoría:** Automatización Multimedia · Utilidad de Escritorio  
> **Stack principal:** Python 3 · FFmpeg / PyDub · PyInstaller  
> **Autor:** Daniel San Miguel López  
> **Portfolio:** https://danielsanmiguel.vercel.app

---

## 1. Funcionalidades principales

1. **Fragmentación de audio por segmentos:**
   - Corte automático de grabaciones extensas en bloques manejables sin pérdida de calidad.
   - Preparación de pistas listas para transcripción automática o archivado.
2. **Empaquetado standalone:**
   - Configuración `cortar.spec` lista para compilar ejecutable independiente en Windows con PyInstaller.

---

## 2. Arquitectura del repositorio

```text
AudioFragmenter/
├── .gitignore
├── cortar.py
└── cortar.spec
```

---

## 3. Puesta en marcha

```bash
# Clonar el repositorio
git clone https://github.com/Dvni9/AudioFragmenter.git
cd AudioFragmenter

# Ejecutar
python cortar.py
```

### Compilación de ejecutable

```bash
pyinstaller cortar.spec
```

---

## 4. Tecnologías utilizadas

| Capa | Tecnología | Uso |
|---|---|---|
| Lenguaje | Python 3 | Lógica de segmentación de audio |
| Empaquetado | PyInstaller | Generación de ejecutable Windows |
