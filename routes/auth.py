from fastapi import APIRouter, Depends, HTTPException
from models.models import Usuario
from dependencies.dependencies import pegar_sessao, verificar_token
from main import bcrypt_context, ALGORITHM, ACESS_TOKEN_EXPIRE_MINUTE, SECRET_KEY
from schemas import UsuarioSchema, LoginSchema
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime, timedelta, timezone

auth_router = APIRouter(prefix="/auth", tags=["auth"]) 
    # Define que essas rotas terão o prefixo /auth para acesso
    # tags define uma lista para onde as rotas estarão organizadas dentro

def criar_token(id_usuario, duracao_token = timedelta(ACESS_TOKEN_EXPIRE_MINUTE)):
    """
    Gera tokens JWT.

    Vai ser gerado um access_token para suprir a demanda de Login e Senha constantemente.
    O access_token possui uma duração finita. 
    Feito isso usará um refresh_token cujo objetivo é prolongar a duração do access_token, sem necessidade
    de Login e Senha novamente. O refresh_token é usado para gerar um novo access_token. 

    Duvidas:
    duracao_token = timedelta(ACESS_TOKEN_EXPIRE_MINUTE) é default. Então se eu passo o parâmetro ele considera o valor passado?
    """
    data_expiracao = datetime.now(timezone.utc) + duracao_token
        # timezone.utc: defino que o horário que estou usando para passar ao datetime segue o fuso UTC.
    dic_info = {"sub" : str(id_usuario), "exp ": data_expiracao.timestamp()} # "sub" corresponde ao id, na formatação JWT 
    encoded_jwt = jwt.encode(dic_info, SECRET_KEY, ALGORITHM)

    return encoded_jwt

def autenticar(email, senha, session):
    usuario = session.query(Usuario).filter(Usuario.email == email).first()
    if not usuario:
        return False
    elif not bcrypt_context.verify(senha, usuario.password):
        return False
    else:
        return usuario

@auth_router.get("/")
async def home():
    """
    Essa é a rota de autenticação do sistema. 
    """
    return {"mensagem" : "Você acessou a rota padrão de autenticação."}

@auth_router.post("/auth")
async def registrar_usuario(usuario_schema: UsuarioSchema, session: Session = Depends(pegar_sessao)):
    # session = Depends(pegar_sessao): Passo a sessao por parâmetro mas não executa ela ali. 
    # O usuario não passa a sessao por parâmetro, mas ela é enviada como 
    """
    Essa é a rota de registro de usuários no sistema.

    Problemas:
    4. Sem criptografia 
    """
    usuario = session.query(Usuario).filter(Usuario.email==usuario_schema.email).first() # Consulto se existe algum email já cadastrado

    if usuario: 
        # Existe usuário
        raise HTTPException(status_code=400, detail="Email do usuário já cadastrado.")
        # raise: Ele não vai retornar uma respostas e sim levantar uma exceção. Apenas pra alinhar. 
    else: 
        senha_criptografada = bcrypt_context.hash(usuario_schema.password)
        novo_usuario = Usuario(usuario_schema.nome, usuario_schema.email, senha_criptografada, usuario_schema.telefone, usuario_schema.ativo, usuario_schema.admin)
        session.add(novo_usuario)        
        session.commit() # Salva as adições da sessão no bd
        return {"mensagem": f"Usuario {usuario_schema.email} cadastrado com sucesso."}
    
@auth_router.post("/login")
async def login(login_schema: LoginSchema, session: Session = Depends(pegar_sessao)):
    """
    Login: email + senha -> token JWT (Json web token)

    Bearer: Você faz login. O servidor te dá um token. Em cada requisição, você envia esse token.
    O servidor confere: “esse token é válido?” -> se sim, libera acesso.
    """
    usuario = autenticar(login_schema.email, login_schema.password, session)
    if not usuario:
        raise HTTPException(status_code = 400, detail="Usuário não encontrado ou credenciais inválidas.")
    else: 
        access_token = criar_token(usuario.id)
        refresh_token = criar_token(usuario.id, duracao_token=timedelta(days=7))
        return {"access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "Bearer" }
        # JWT BEARER
        # headers = {"Access token": "Bearer token"}
        
@auth_router.post("/login-form")
async def login_form(dados_formulario: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(pegar_sessao)):
    """
    Objetivo: Login pela interface do fastAPI
    
    Botão "Authorize" do /docs
    dados_formulario: Depends(): Dependencia vazia porque pega automaticamente. 
    Não gera refresh token porque não precisa.
    """
    usuario = autenticar(dados_formulario.username, dados_formulario.password, session)
    if not usuario:
        raise HTTPException(status_code = 400, detail="Usuário não encontrado ou credenciais inválidas.")
    else: 
        access_token = criar_token(usuario.id)
        return {"access_token": access_token,
                "token_type": "Bearer" }
        # JWT BEARER
        # headers = {"Access token": "Bearer token"}


@auth_router.get("/refresh")
async def use_refresh_token(usuario: Usuario = Depends(verificar_token)):
    """
    Verificar se o token está correto (quem é o usuário) -> Gerar um novo access_token
    """
    access_token = criar_token(usuario.id)
    return {"access_token": access_token,
            "token_type": "Bearer" }

    return 0