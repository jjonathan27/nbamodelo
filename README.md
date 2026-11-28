# 🏀 NBA Picks Analyzer

Herramienta diaria para analizar partidos de la NBA y encontrar las mejores jugadas (**Over** y **Under**) en 8 mercados: **Puntos, Rebotes, Asistencias, Triples, PRA, PR, PA y RA**.

Compara el rendimiento reciente de cada jugador, su historial contra el rival, lesiones del día, ritmo de juego y defensas rivales para proyectar resultados, detectar alertas de riesgo y calcular el valor real frente a los momios del mercado.

---

## 📋 Antes de empezar

Solo necesitas tener instalado **Python** en tu computadora:
* Descárgalo gratis desde [python.org](https://www.python.org/downloads/).
* **Importante en Windows:** Al instalarlo, marca la casilla **"Add Python to PATH"** en la primera pantalla.

---

## 🚀 Cómo instalarlo y usarlo en tu laptop

### 1. Descarga el proyecto
Abre una terminal (PowerShell en Windows o Terminal en Mac) y ejecuta:

```bash
git clone [https://github.com/TU-USUARIO/nbamodelo.git](https://github.com/TU-USUARIO/nbamodelo.git)
cd nbamodelo
```
*(Si prefieres no usar Git, haz clic en el botón verde **Code → Download ZIP** en GitHub, descomprime la carpeta y ábrela en tu terminal).*

### 2. Instala las librerías necesarias
Esto solo se hace **una vez**:

```bash
python -m pip install -r requirements.txt
```
*(En Mac o Linux, si `python` no funciona, usa `python3` en su lugar).*

### 3. Inicia la aplicación
Cada vez que quieras usar el modelo, corre este comando dentro de la carpeta del proyecto:

```bash
python -m streamlit run app.py
```

En unos segundos se abrirá automáticamente en tu navegador (si te pide un correo la primera vez, solo presiona **Enter** para saltarlo).

### 4. Cómo apagarlo
Cuando termines de revisar tus picks, ve a la terminal y presiona **`Ctrl + C`** (o simplemente cierra la ventana).

---

## 🎰 Líneas reales de casas de apuestas (Opcional)

La página funciona de inmediato con **líneas estimadas automáticas**. Si quieres ver las líneas y momios reales de casas como FanDuel o DraftKings:

1. Crea una clave gratuita en **The Odds API**.
2. Pégala en el panel izquierdo de la app y haz clic en **💾 Guardar clave**.
3. Quedará guardada en tu computadora para no tener que escribirla diario.

---

## 💡 Atajo rápido en Windows (Opcional)

Si no quieres escribir comandos cada día, crea un archivo llamado **`Iniciar_NBA.bat`** en esta misma carpeta con el siguiente texto y ábrelo con doble clic:

```bat
@echo off
cd /d "%~dp0"
python -m streamlit run app.py
pause
```
