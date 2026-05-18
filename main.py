# Rodar código, executar no terminal: uvicorn main:app --reload
# Criar uma migração: alembic revision --autogenerate -m "Mensagem da Migração"
# Implementar a migração (Alterar banco de dados): alembic upgrade head 
from fastapi import FastAPI
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from dotenv import load_dotenv
import os

load_dotenv() # Carrega as variáveis do ambiente do .env]

# VARIÁVEIS DE AMBIENTE 
# Criação de tokens: 
SECRET_KEY = os.getenv("SECRET_KEY") 
ALGORITHM = os.getenv("ALGORITHM") 
ACESS_TOKEN_EXPIRE_MINUTE = int(os.getenv("ACESS_TOKEN_EXPIRE_MINUTE"))

app = FastAPI()

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    # Se o schema de criptografia ficar obsoleto, ele automaticamente escolhe modelos que não estão obsoletos e são seguros 

# Esses imports devem vir depois de FastAPI()
from routes.auth import auth_router
from routes.order import order_router

app.include_router(auth_router)
app.include_router(order_router)

