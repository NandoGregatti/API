from sqlalchemy import create_engine, Column, String, Boolean, Integer, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy_utils.types import ChoiceType

# Processo de Migração.
# Caso o banco sofra alguma alteração estrutural, Alembic faz o processo de migração.
# Exemplo: adicionar um campo, depois do banco ja ter sido criado

# Cria conexão (engine) do banco.
db = create_engine("sqlite:///banco.db") # Utilizar o link do banco de dados como parâmetro. 

# Cria a base do banco de dados.
Base = declarative_base()

# Cria as classes/tabelas do banco.
# Usuário
class Usuario(Base):
    __tablename__ = "usuarios" # Nome na tabela no banco.

    # Atributos.
    id = Column("id", Integer, primary_key=True, autoincrement=True)
        # Define como chave primária.
        # autoincrement: O valor deste campo se auto incrementa automáticamente. Sempre que criar um user, não precisa
        # dizer qual o valor do id dele, já que o sistema incrementa por si. 
    nome = Column("nome", String, nullable=False)
    email = Column("email", String, nullable=False)
    password = Column("password", String, nullable=False)
    ativo = Column("ativo", Boolean)
    telefone = Column("telefone", String)
    admin = Column("admin", Boolean, default=False)

    # Métodos. 
    def __init__(self, nome, email, password, telefone,  ativo=True, admin=False): # Construtor. 
        self.nome = nome
        self.email = email
        self.password = password
        self.ativo = ativo
        self.telefone = telefone
        self.admin = admin


# Pedidos
class Pedido(Base):
    __tablename__ = "pedidos"

    # Tupla. 
    # STATUS_PEDIDOS = (
    #    # (CHAVE, VALOR) -> Chave: sem caracteres especiais. 
    #    ("PENDENTE", "PENDENTE"),
    #    ("FINALIZADO", "FINALIZADO"),
    #    ("CANCELADO", "CANCELADO"),
    # ) 

    # Atributos.
    id = Column("id", Integer, primary_key=True, autoincrement=True)
    status = Column("status", String) # Status: Pendente, Cancelado, Finalizado. ChoiceType(choices=STATUS_PEDIDOS)
    usuario = Column("usuarioPedido", ForeignKey("usuarios.id")) # ForeignKey("usuarios.id"): "usuarios" porque deve ser o nome da tabela, não da classe.
    preco = Column("preco", Float)
    itens = relationship("ItemPedido", cascade="all, delete") # Conecta as duas tabelas, mas não cria uma dependencia. Não é chave estrangeira

    # Métodos. 
    def __init__(self, usuario, status="PENDENTE", preco=0):
        self.usuario = usuario
        self.preco = preco
        self.status = status
    
    def calcular_preco(self):
        preco_pedido = 0
        for item in self.itens:
            preco_item =  item.preco_unitario * item.quantidade
            preco_pedido += preco_item
        self.preco = preco_pedido

# ItensPedido
class ItemPedido(Base):
    __tablename__ = "itens_pedido"

    # Atributos.
    id = Column("id", Integer, primary_key=True, autoincrement=True)
    quantidade = Column("quantidade", Integer)
    sabor = Column("sabor", String)
    tamanho = Column("tamanho", String)
    tipo_borda = Column("tipo_borda", String, default="Padrão") 
    preco_unitario = Column("preco_unitario", Float)
    pedido = Column("pedido", ForeignKey("pedidos.id"))

    # Métodos. 
    def __init__(self, quantidade, sabor, tamanho, tipo_borda, preco_unitario, pedido):
        self.quantidade = quantidade
        self.sabor = sabor
        self.tamanho = tamanho 
        self.tipo_borda = tipo_borda
        self.preco_unitario = preco_unitario
        self.pedido = pedido

# Executa a criação dos metadados do seu banco (cria o banco efetivamente).
