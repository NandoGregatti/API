# Objetivo de tipar fortemente o código. Ajuda em velocidade e integridade das operações.
from pydantic import BaseModel
from typing import Optional, List # Parâmetro opcional 

class UsuarioSchema(BaseModel):
    # Classe que vai dizer o que precisa passar de informação para criar um usuário.
    nome: str
    email: str 
    password: str
    telefone: str
    ativo: Optional[bool]
    admin: Optional[bool]

    class Config:
        from_attributes = True 
        # Isso indica que a classe não será interpretado como dicionário
        # e sim como ORM (classe) que será transformado num sql no bd

class PedidoSchema(BaseModel):
    usuario: int
    
    class Config:
        from_attributes = True
    
class LoginSchema(BaseModel):
    email: str
    password: str

    class Config:
        from_attributes = True

class ItemPedidoSchema(BaseModel):
    quantidade: int
    sabor: str
    tamanho:  str
    tipo_borda: str
    preco_unitario: float

    class Config:
        from_attributes = True

class ResponsePedidoSchema(BaseModel):
    id: int
    status: str
    preco: float
    itens: List[ItemPedidoSchema]
    
    class Config:
        from_attributes = True