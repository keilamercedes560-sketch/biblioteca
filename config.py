# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'clave_secreta_desarrollo')
    
    # Configuración para desarrollo local
    DB_CONFIG_LOCAL = {
        'host': 'localhost',
        'user': 'root',
        'password': '',
        'database': 'biblioteca_db'
    }
    
    # Configuración para PythonAnywhere
    DB_CONFIG_PA = {
        'host': os.environ.get('DB_HOST'),
        'user': os.environ.get('DB_USER'),
        'password': os.environ.get('DB_PASSWORD'),
        'database': os.environ.get('DB_NAME')
    }
    
    # Usar configuración según el entorno
    if os.environ.get('PYTHONANYWHERE'):
        DB_CONFIG = DB_CONFIG_PA
    else:
        DB_CONFIG = DB_CONFIG_LOCAL