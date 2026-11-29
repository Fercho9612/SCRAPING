# Pipeline DevOps para Extracción y Análisis de Datos (Éxito Colombia)

## Descripción del Proyecto

Este proyecto es una evolución de un script de Web Scraping y análisis de sentimientos en Python, integrado con prácticas de **DevOps, Control de Versiones y Automatización**, mediante Git, GitHub, GitHub Actions, Docker y una interfaz/API web en Flask para visualizar los resultados.

---

## Fases del Ciclo de Vida Implementadas (DevOps)

### 1. Control de Versiones (Git y GitHub)

- Gestión de ramas (`main`, `master`) y control de cambios del extractor (`src/SCRAPING.py`), la API/dashboard (`src/app.py`, `src/templates/dashboard.html`) y las pruebas.
- Configuración de `.gitignore` para evitar subir entornos virtuales (`.venv/`), cachés y archivos temporales.

### 2. Integración Continua (CI) - GitHub Actions

- Automatización mediante el workflow (`.github/workflows/pipeline.yml`).
- Uso de **Jobs, Steps y Estrategia de Matrices** para validar el proyecto en Python 3.10 y 3.11.
- Ejecución automatizada de pruebas con `pytest`, validación de sintaxis (`py_compile`) y ejecución opcional del scraper bajo demanda (`workflow_dispatch`).

### 3. Pruebas Automatizadas

- Implementación de pruebas con `pytest` para verificar la conversión/limpieza de precios, lectura de datos y calidad de información.
- Ejecución de las pruebas dentro del pipeline de integración continua antes de dar por válido el cambio.

### 4. Contenerización y Despliegue (Docker / Web)

- `Dockerfile` para el entorno de scraping y dependencias completas (`requirements.txt`).
- `Dockerfile.web` y `requirements-web.txt` para la imagen ligera de despliegue web con **Gunicorn** sirviendo `src/app.py` y `src/templates/dashboard.html` sobre `data/`.

### 5. Visualización, Monitoreo y Diagnóstico

- Panel web oscuro en `src/templates/dashboard.html` con filtro por marca, indicadores clave (KPIs), gráfico de referencias por marca (Chart.js) y tabla de productos.
- Endpoints en `src/app.py` (`/`, `/health`, `/resumen`, `/catalogo.csv`, `/detalles.csv`) para consultar el estado y descargar los CSV generados.
- Almacenamiento de salidas y diagnósticos como artefactos descargables en GitHub Actions.

---

## Instrucciones de Ejecución Local

1. Clonar el repositorio:

   ```bash
   git clone [https://github.com/Fercho9612/SCRAPING.git](https://github.com/Fercho9612/SCRAPING.git)
   cd SCRAPING