from typing import List, Optional
from sqlalchemy.orm import Session
from src.models.entities import FaturaEnergia, UnidadeConsumidora, InstalacaoEntity, EnderecoEntity
from src.dto.fatura import Fatura
from src.utils.mappers import FaturaMapper

class FaturaRepository:
    def __init__(self, db: Session):
        self.db = db

    def salvar(self, fatura_dto: Fatura, status_auditoria: str = "PENDENTE") -> Fatura:
        """
        Salva uma fatura (DTO) no banco de dados, gerenciando relacionamentos.
        """
        # 1. Gerenciar Unidade e Endereço
        unidade_dto = fatura_dto.instalacao.unidade
        
        # Busca Unidade por Nome (Simplificação, ideal seria um código único)
        unidade_entity = self.db.query(UnidadeConsumidora).filter(UnidadeConsumidora.nome == unidade_dto.nome).first()
        
        if not unidade_entity:
            # Cria Endereço
            end_dto = unidade_dto.endereco
            endereco_entity = EnderecoEntity(
                logradouro=end_dto.logradouro,
                bairro=end_dto.bairro,
                cidade=end_dto.cidade,
                estado=end_dto.estado,
                cep=end_dto.cep
            )
            self.db.add(endereco_entity)
            self.db.flush() # Para gerar ID
            
            # Cria Unidade
            unidade_entity = UnidadeConsumidora(
                nome=unidade_dto.nome,
                endereco_id=endereco_entity.id,
                distribuidora=fatura_dto.instalacao.concessionaria.nome # Legado
            )
            self.db.add(unidade_entity)
            self.db.flush()
            
        # 2. Gerenciar Instalação
        inst_dto = fatura_dto.instalacao
        # Tenta identificar por Medidor (já que não temos código da instalação no OCR ainda)
        instalacao_entity = self.db.query(InstalacaoEntity).filter(
            InstalacaoEntity.unidade_id == unidade_entity.id,
            InstalacaoEntity.medidor_identificador == inst_dto.medidor.identificador
        ).first()
        
        if not instalacao_entity:
            from src.models.entities import TipoGrupoEnum
            try:
                grupo_enum = TipoGrupoEnum[inst_dto.tipo_grupo.name]
            except:
                grupo_enum = TipoGrupoEnum.B
                
            instalacao_entity = InstalacaoEntity(
                unidade_id=unidade_entity.id,
                codigo_instalacao=f"INST-{unidade_entity.id}-{inst_dto.medidor.identificador}", # Mock de código
                concessionaria_nome=inst_dto.concessionaria.nome,
                tipo_grupo=grupo_enum,
                medidor_identificador=inst_dto.medidor.identificador,
                medidor_constante_kwh=inst_dto.medidor.constante_kwh
            )
            self.db.add(instalacao_entity)
            self.db.flush()

        # 3. Salvar Fatura
        fatura_entity = FaturaMapper.to_entity(fatura_dto)
        fatura_entity.instalacao_id = instalacao_entity.id
        fatura_entity.status_auditoria = status_auditoria
        
        self.db.add(fatura_entity)
        self.db.commit()
        self.db.refresh(fatura_entity)
        
        return FaturaMapper.to_dto(fatura_entity)
