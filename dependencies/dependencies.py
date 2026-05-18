from sqlalchemy.orm import sessionmaker, Session
from models.models import db, Usuario
from fastapi import Depends, HTTPException
from jose import jwt, JWTError
from main import SECRET_KEY, ALGORITHM
from core.security import oauth2_schema

def pegar_sessao():
    try: 
        Session = sessionmaker(bind=db) # Cria uma conexão com o banco de dados
        session = Session() # Instancio a conexão

        yield session 
        # Faz a minha função retornar um valor (return) mas não encerra a execução da sessão, como no return.
        # Isso permite encerrar a sessão abaixo. Não consegue lidar com erros, ou seja, se a sessão travar ele não a encerra (problemático). 
    finally: # Executa INDEPENDETE do que acontecer, se der certo ou errado. 
        session.close()

def verificar_token(token: str = Depends(oauth2_schema), session: Session = Depends(pegar_sessao)):
    """
    Verificar se o token é válido e, sendo válido, extrair o id do usuário do token. 
    """

    try:
        dic_info = jwt.decode(token, SECRET_KEY, ALGORITHM) # Decodifica o token recebido. Retorna um dicionario
        id_usuario = int(dic_info.get("sub"))
    except JWTError as erro:
        print(erro)
        raise HTTPException(status_code=401, detail="Acesso Negado, verifique a validade do token.")
    usuario = session.query(Usuario).filter(Usuario.id == id_usuario).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Acesso Inválido.")

    return usuario