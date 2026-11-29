## Preparación del Entorno

1. Clonar el repositorio e ingresar al directorio del proyecto:

    git clone [https://github.com/Fercho9612/SCRAPING.git]
    cd SCRAPING

   1. (Recomendado) Crear y activar un entorno virtual:
   python -m venv .venv
       # En Windows (PowerShell):
           .\.venv\Scripts\Activate.ps1
       # En Linux / macOS:
           source .venv/bin/activate

Ejecución según el Componente
    A. Scraper y Análisis de Sentimientos (src/SCRAPING.py)
    Requiere las dependencias completas del proyecto (requirements.txt):
    
        1 Instalar dependencias del scraper:
          pip install -r requirements.txt
    
        2 Ejecutar el scraper (genera/actualiza los CSV en data/):    python src/SCRAPING.py
            python src/SCRAPING.py

B. Dashboard y API Web (src/app.py)
    Requiere solo las dependencias ligeras de la aplicación web (requirements-web.txt), sin necesidad de instalar librerías del scraper:

    1. Instalar dependencias web:
        pip install -r requirements-web.txt

    2 Ejecutar la aplicación web en desarrollo 
    (http://127.0.0.1:5000):
        python src/app.py

    3 Ejecutar con servidor WSGI de producción (igual que en Dockerfile.web):
        gunicorn --chdir src --bind 0.0.0.0:8080 --workers 2 app:app

C. Pruebas Automatizadas (tests/)
    Asegúrate de tener instaladas las dependencias de prueba/ejecución en tu entorno activo y luego corre:
        
        python -m pytest tests -vv

D. Contenedores Docker (Dockerfile y Dockerfile.web)

    -Imagen completa (scraper + entorno general): usa Dockerfile y requirements.txt.
    -Imagen web ligera (API + dashboard): usa Dockerfile.web y requirements-web.txt (expone el puerto configurado en PORT, por defecto 8080)
