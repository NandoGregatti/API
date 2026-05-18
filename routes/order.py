from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from dependencies.dependencies import pegar_sessao
from schemas import PedidoSchema, ItemPedidoSchema, ResponsePedidoSchema
from models.models import Pedido
from dependencies.dependencies import verificar_token
from models.models import Usuario, ItemPedido
from typing import List

order_router = APIRouter(prefix="/pedidos", tags=["pedidos"], dependencies=[Depends(verificar_token)]) 
    # Define que essas rotas terão o prefixo /order para acesso
    # tags define uma lista para onde as rotas estarão organizadas dentro
    # dependencies=[], explicita as dependencias para TODAS essas rotas. No caso, TODAS as rotas dependem de usuario logado.

@order_router.get("/") # roteador.tipo_de_requisição("/caminho")
async def exibir_pedidos():
    """
    Essa é a rota padrão de autenticação.
    Todos os usuários devem estar autenticados para utilizar essa função.
    """
    return {"mensagem" : "Você acessou a rota de pedidos."}
    # A resposta está em formato json (formato de resposta). 

@order_router.post("/pedido/criar-pedido")
async def criar_pedido(pedido_schema: PedidoSchema, session: Session = Depends(pegar_sessao)):
    novo_pedido = Pedido(usuario = pedido_schema.usuario)
    session.add(novo_pedido)
    session.commit()
    return {"Mensagem" : f"Pedido criado com sucesso. ID: {novo_pedido.id}"}

@order_router.post("/pedido/cancelar/{id_pedido}") # {id_pedido}: Parâmetro de Path. 
async def cancelar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """
    Essa função importar Usuario. Quando usamos Depends(verificar_token) em dependencies=[] o usuário em questão
    não pode ser usado nas funções. Quando necessário, deve ser importado na própria função. Portanto, aqui importamos ele.

    Principal objetivo: 
    Determinar que esta rota só pode ser acessado com certo nível de autorização. Níveis de acesso. 
    """
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido or pedido.status=="CANCELADO": # Não existe ou já foi cancelado.
        raise HTTPException(status_code = 401, detail="Pedido não encontrado.")
    if not usuario.admin and pedido.usuario != usuario.id: # Nem admin, nem usuário do pedido.
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa modificação.")   
    pedido.status = "CANCELADO"
    session.commit()
    return {"Mensagem" : f"Pedido número: {pedido.id} cancelado com sucesso.",
            "Pedido" : pedido}

@order_router.get("/pedidos/listar")
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    if not usuario.admin:
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa operação.")
    else:
        pedidos = session.query(Pedido).all()
        return {
            "pedidos" : pedidos
        }

@order_router.post("/pedido/adicionar-item/{id_pedido}")
async def adicionar_item_pedido(id_pedido: int,
                                item_pedido_schema: ItemPedidoSchema,
                                session: Session = Depends(pegar_sessao),
                                usuario: Usuario = Depends(verificar_token)):
    """
    """
    pedido = session.query(Pedido).filter(Pedido.id == id_pedido).first()
    if not pedido:
        raise HTTPException(status_code = 400, detail="Pedido não existente.")
    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa operação.")
    item_pedido = ItemPedido(item_pedido_schema.quantidade, item_pedido_schema.sabor, item_pedido_schema.tamanho, 
                             item_pedido_schema.tipo_borda, item_pedido_schema.preco_unitario, pedido.id)
    session.add(item_pedido)
    pedido.calcular_preco()
    session.commit()
    return {
        "mensagem" : "Item criado com sucesso.",
        "item_id" : item_pedido.id,
        "preco_pedido" : pedido.preco
    }

@order_router.post("/pedido/remover-item/{id_item_pedido}")
async def remover_item_pedido(id_item_pedido: int,
                                session: Session = Depends(pegar_sessao),
                                usuario: Usuario = Depends(verificar_token)):
    """
    """
    item_pedido = session.query(ItemPedido).filter(ItemPedido.id == id_item_pedido).first()
    pedido = session.query(Pedido).filter(Pedido.id == item_pedido.pedido).first()
    if not item_pedido:
        raise HTTPException(status_code = 400, detail="Item pedido não existente.")
    elif not usuario.admin and usuario.id != pedido.usuario:
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa operação.")
    session.delete(item_pedido)
    pedido.calcular_preco() # Atualiza o preço
    session.commit()
    return {
        "mensagem" : "Item removido com sucesso.",
        "pedido_itens" : pedido.itens,
        "resumo" : pedido
    }

@order_router.post("/pedido/finalizar/{id_pedido}") # {id_pedido}: Parâmetro de Path. 
async def finalizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """
    """
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido or pedido.status=="FINALIZADO": # Não existe ou já foi cancelado.
        raise HTTPException(status_code = 401, detail="Pedido não encontrado.")
    if not usuario.admin and pedido.usuario != usuario.id: # Nem admin, nem usuário do pedido.
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa modificação.")   
    pedido.status = "FINALIZADO"
    session.commit()
    return {"Mensagem" : f"Pedido número: {pedido.id} finalizado com sucesso.",
            "Pedido" : pedido}

@order_router.get("pedido/{id_pedido}")
async def visualizar_pedido(id_pedido: int, session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """
    """
    pedido = session.query(Pedido).filter(Pedido.id==id_pedido).first()
    if not pedido or pedido.status=="FINALIZADO": # Não existe ou já foi cancelado.
        raise HTTPException(status_code = 401, detail="Pedido não encontrado.")
    if not usuario.admin and pedido.usuario != usuario.id: # Nem admin, nem usuário do pedido.
        raise HTTPException(status_code = 401, detail="Você não tem autorização para fazer essa modificação.")   
    return {
        "quantidade_itens_pedido" : len(pedido.itens),
        "pedido" : pedido
    }

# visualizar todos pedidos de um usuário 
@order_router.get("/pedidos/listar/pedidos-usuario", response_model=List[ResponsePedidoSchema])
async def listar_pedidos(session: Session = Depends(pegar_sessao), usuario: Usuario = Depends(verificar_token)):
    """
    Usuario logado. Tem como colocar {id_usuario} no path pra escolher o usuario.
    """
    pedidos = session.query(Pedido).filter(Pedido.usuario==usuario.id).all()
    return pedidos