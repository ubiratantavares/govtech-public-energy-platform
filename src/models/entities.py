from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from src.database.connection import Base
import enum

# Enums (Espelhados dos DTOs)
class TipoGrupoEnum(str, enum.Enum):
    A = "A"
    B = "B"

class TipoBandeiraEnum(str, enum.Enum):
    VERDE = "VERDE"
    AMARELA = "AMARELA"
    VERMELHA_1 = "VERMELHA_1"
    VERMELHA_2 = "VERMELHA_2"
    ESCASSEZ_HIDRICA = "ESCASSEZ_HIDRICA"

class TipoItemFaturaEnum(str, enum.Enum):
    CONSUMO_FP = "CONSUMO_FP"
    CONSUMO_P = "CONSUMO_P"
    CONSUMO_BT = "CONSUMO_BT"
    DEMANDA_ATIVA = "DEMANDA_ATIVA"
    DEMANDA_ULTRAPASSAGEM = "DEMANDA_ULTRAPASSAGEM"
    ENERGIA_REATIVA = "ENERGIA_REATIVA"
    ADICIONAL_BANDEIRA = "ADICIONAL_BANDEIRA"
    CIP = "CIP"
    OUTROS = "OUTROS"

# Entidades

class EnderecoEntity(Base):
    __tablename__ = "enderecos"
    id = Column(Integer, primary_key=True, index=True)
    logradouro = Column(String)
    numero = Column(String)
    complemento = Column(String)
    bairro = Column(String)
    cidade = Column(String)
    estado = Column(String)
    cep = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    
    unidade = relationship("UnidadeConsumidora", back_populates="endereco", uselist=False)

class UnidadeConsumidora(Base):
    __tablename__ = "unidades_consumidoras"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    endereco_id = Column(Integer, ForeignKey("enderecos.id"))
    
    # Contato (Simplificado como colunas por enquanto, ou poderia ser outra tabela)
    telefone = Column(String, nullable=True)
    email = Column(String, nullable=True)

    endereco = relationship("EnderecoEntity", back_populates="unidade")
    instalacoes = relationship("InstalacaoEntity", back_populates="unidade")

class InstalacaoEntity(Base):
    __tablename__ = "instalacoes"
    
    id = Column(Integer, primary_key=True, index=True)
    unidade_id = Column(Integer, ForeignKey("unidades_consumidoras.id"))
    codigo_instalacao = Column(String, unique=True, index=True) # Identificador da Instalação
    
    # Concessionaria
    concessionaria_nome = Column(String)
    
    # Grupo Tarifário
    tipo_grupo = Column(Enum(TipoGrupoEnum), nullable=False)
    
    # Medidor (Atualmente 1 por instalação, mas poderia ser N)
    medidor_identificador = Column(String)
    medidor_constante_kwh = Column(Float, default=1.0)
    
    unidade = relationship("UnidadeConsumidora", back_populates="instalacoes")
    faturas = relationship("FaturaEnergia", back_populates="instalacao")

class FaturaEnergia(Base):
    __tablename__ = "faturas_energia"

    id = Column(Integer, primary_key=True, index=True)
    instalacao_id = Column(Integer, ForeignKey("instalacoes.id"))
    
    # Referencia
    mes_referencia = Column(Integer, nullable=False)
    ano_referencia = Column(Integer, nullable=False)
    data_vencimento = Column(Date, nullable=True)
    
    # Impostos (Embedded)
    imposto_icms = Column(Float, default=0.0)
    imposto_pis = Column(Float, default=0.0)
    imposto_cofins = Column(Float, default=0.0)
    
    # Bandeira Tarifária (Embedded)
    bandeira_tipo = Column(Enum(TipoBandeiraEnum), nullable=True)
    bandeira_valor = Column(Float, default=0.0)
    
    # Totais (Cálculo/Cache)
    valor_total_fatura = Column(Float, nullable=False)
    status_auditoria = Column(String, default="PENDENTE")
    relatorio_auditoria = Column(String, nullable=True)
    
    instalacao = relationship("InstalacaoEntity", back_populates="faturas")
    itens = relationship("ItemFatura", back_populates="fatura", cascade="all, delete-orphan")

class ItemFatura(Base):
    __tablename__ = "itens_fatura"
    
    id = Column(Integer, primary_key=True, index=True)
    fatura_id = Column(Integer, ForeignKey("faturas_energia.id"))
    
    tipo = Column(Enum(TipoItemFaturaEnum), nullable=False)
    descricao = Column(String, nullable=False)
    quantidade = Column(Float, nullable=False)
    tarifa_unitaria = Column(Float, nullable=False)
    valor_item = Column(Float, nullable=False)
    
    fatura = relationship("FaturaEnergia", back_populates="itens")
