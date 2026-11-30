# Pipeline DevOps para Extracción y Análisis de Datos (Éxito Colombia)

## Descripción del Proyecto

Este proyecto evoluciona un script de web scraping y análisis de sentimientos en Python hacia un flujo con prácticas de **DevOps, control de versiones y automatización**, integrando Git, GitHub, GitHub Actions, Docker y una API/dashboard web en Flask (`src/app.py` y `src/templates/dashboard.html`) para consultar los datos generados en `data/`.

---

## Fases del Ciclo de Vida Implementadas (DevOps)

### 1. Control de Versiones (Git y GitHub)
- Gestión de ramas (`main`, `master`) y control de cambios del extractor (`src/SCRAPING.py`),
  la API/dashboard (`src/app.py`, `src/templates/dashboard.html`) y las pruebas (`tests/`).
- Configuración de `.gitignore` para excluir entornos virtuales (`.venv/`), cachés y archivos temporales.

### 2. Integración Continua (CI) - GitHub Actions
- Automatización definida en `.github/workflows/pipeline.yml`.
- Validación mediante **Jobs, Steps y estrategia de matrices** en Python 3.10 y 3.11.
- Ejecución automática de pruebas con `pytest`, comprobación de sintaxis (`py_compile`) y ejecución bajo demanda (`workflow_dispatch`).

### 3. Pruebas Automatizadas
- Pruebas con `pytest` para validar limpieza/conversión de precios, lectura de CSV y calidad de los datos.
- Ejecución integrada en GitHub Actions antes de validar cambios.

### 4. Contenerización y Despliegue (Docker / Web)
- `Dockerfile` y `requirements.txt` para el entorno completo del scraper.
- `Dockerfile.web` y `requirements-web.txt` para la imagen ligera con **Gunicorn** sirviendo `src/app.py` 
  y `src/templates/dashboard.html` sobre `data/`.

### 5. Visualización, Monitoreo y Diagnóstico
- Dashboard web en `src/templates/dashboard.html` con filtro por marca, KPIs, gráfico por marca (Chart.js) y tabla de productos.
- Endpoints en `src/app.py` (`/`, `/health`, `/resumen`, `/catalogo.csv`, `/detalles.csv`) para verificar estado, consultar métricas resumidas y descargar los CSV.
- Publicación de resultados y diagnósticos como artefactos en GitHub Actions.

---

## Instalación y Preparación del Entorno

1. Clonar el repositorio e ingresar al directorio del proyecto:

   git clone [https://github.com/Fercho9612/SCRAPING.git](https://github.com/Fercho9612/SCRAPING.git)
   cd SCRAPING

1. (Recomendado) Crear y activar un entorno virtual:
   python -m venv .venv
   # En Windows (PowerShell):
          .\.venv\Scripts\Activate.ps1
   # En Linux / macOS:
          source .venv/bin/activate

Uso y Ejecución Local
A. Scraper y Análisis de Sentimientos (src/SCRAPING.py)
Requiere las dependencias completas (requirements.txt):

            1 Instalar dependencias del scraper:
              pip install -r requirements.txt
                       
            2 Ejecutar el scraper (genera/actualiza los CSV en data/):
                python src/SCRAPING.py

B. Dashboard y API Web (src/app.py)
Requiere solo las dependencias ligeras de la aplicación web (requirements-web.txt), sin necesidad de instalar librerías del scraper:

    1. Instalar dependencias web:
        pip install -r requirements-web.txt

    2 Ejecutar la aplicación web en desarrollo 
        python src/app.py

La aplicación queda disponible en http://127.0.0.1:5000.
Para ejecutar con Gunicorn (como en Dockerfile.web):

    3 Ejecutar con servidor WSGI de producción (igual que en Dockerfile.web):
        gunicorn --chdir src --bind 0.0.0.0:8080 --workers 2 app:app

C. Pruebas Automatizadas (tests/)
Asegúrate de tener instaladas las dependencias de prueba/ejecución en tu entorno activo y luego corre:

        python -m pytest tests -vv

D. Contenedores Docker (Dockerfile y Dockerfile.web)

    -Imagen completa (scraper + entorno general): usa Dockerfile y requirements.txt.
    -Imagen web ligera (API + dashboard): usa Dockerfile.web y requirements-web.txt (expone el puerto configurado en PORT, por defecto 8080)
