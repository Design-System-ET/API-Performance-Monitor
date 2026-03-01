# 🚀 API Performance Monitor

Herramienta de **pruebas de carga HTTP en tiempo real** con interfaz gráfica moderna desarrollada en **Python + PyQt6 + aiohttp**.

Permite simular usuarios concurrentes, medir rendimiento de endpoints y visualizar métricas clave en vivo.

---

## ✨ Características

- 🔥 Generación de carga asíncrona (aiohttp + asyncio)
- 📊 Métricas en tiempo real:
  - RPS (Requests per second)
  - Latencia promedio
  - Errores
  - p95 y p99
- 📈 Gráficas en vivo (matplotlib)
- ⏸️ Pausa y reanudación de prueba
- 💡 Modo Stress progresivo
- 🟢 LED indicador de stress
- 📤 Exportación a CSV
- 🔍 Visualización de response JSON bajo demanda
- 🖥️ Interfaz oscura moderna
- ⚙️ Auto-instalación de dependencias desde `requirements.txt`

---

## 🧱 Requisitos

- Python **3.9 o superior**
- Windows / Linux / macOS
- Conexión a red para pruebas remotas

---

## 📦 Instalación

### 1️⃣ Clonar repositorio

```bash
git https://github.com/Design-System-ET/API-Performance-Monitor.git
cd api-performance-monitor
```

### 2️⃣ (Opcional recomendado) Crear entorno virtual
```python
python -m venv .venv
.venv\Scripts\activate      # Windows
# source .venv/bin/activate # Linux/Mac
```

### 3️⃣ Ejecutar

El programa instala automáticamente dependencias faltantes:

```python
python main.py
```

### 📁 Dependencias

El proyecto usa:

PyQt6

aiohttp

matplotlib

Definidas en:

```txt
requirements.txt
```

###

## 🖥️ Uso
#### 1. Configurar
Host → URL base de la api

Endpoint → /endpoint

Usuarios → concurrencia inicial

Spawn → velocidad de crecimiento

###

#### 2. Botones
▶️ Iniciar

Comienza la prueba de carga.

⏸️ Pause

Congela métricas y gráficas sin detener usuarios.

⏹️ Detener

Finaliza la prueba y limpia gráficas.

🔥 Stress ON/OFF

Incrementa usuarios progresivamente.

LED verde = stress activo.

🔍 View Response

Muestra el último JSON devuelto por el endpoint.

Ventana no modal.

📤 Export CSV

Guarda histórico de métricas.

###

## 📊 Métricas
| Métrica  | Descripción          |
| -------- | -------------------- |
| RPS      | Requests por segundo |
| Latencia | Promedio en ms       |
| Errores  | Total HTTP >= 400    |
| p95      | Percentil 95         |
| p99      | Percentil 99         |

####
### Conceptos clave de métricas

- RPS (Requests Per Second)
Cantidad de peticiones que el sistema procesa por segundo. Mide la capacidad de throughput.

- Latencia
Tiempo promedio que tarda el servidor en responder una petición (en milisegundos). Mide la velocidad de respuesta.

- Errores
Número de respuestas fallidas (generalmente HTTP ≥ 400). Indica estabilidad y confiabilidad.

- p95 (Percentil 95)
El 95 % de las peticiones responden en ese tiempo o menos. Mide el comportamiento típico bajo carga.

- p99 (Percentil 99)
El 99 % de las peticiones responden en ese tiempo o menos. Detecta colas lentas y picos extremos.

####

## 🌐 Pruebas remotas

✅ Tu herramienta soporta:

- APIs locales

- APIs remotas

- IPs privadas

- Dominios públicos

Solo cambia:

```python
Host + Endpoint
```
####

## ⚠️ Recomendaciones de carga
### Baja carga

- 50–200 usuarios

### Media

- 200–800 usuarios

### Stress

- 800–2000+ usuarios

⚠️ Cuidado con saturar APIs públicas.

####

## 🧪 Interpretación rápida

### Excelente

- RPS alto estable

- Latencia < 50 ms

- Errores = 0

- p95 cercano al promedio

### Problema de escalado

- Latencia sube con usuarios

- p95/p99 se disparan

- RPS se estanca

####

## 📈 Casos de uso

- Testing de APIs Spring Boot

- Validación antes de producción

- Comparación de endpoints

- Pruebas locales rápidas

- Smoke performance tests

####

## 🔮 Mejoras futuras

- Modo distribuido

- Percentiles avanzados

- Export JSON

- Guardado de sesiones

- Autodiscovery de endpoints

- Docker image

####

## 📄 Licencia

- MIT License