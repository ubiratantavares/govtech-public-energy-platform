from src.models.entities import (
    FaturaEnergia, UnidadeConsumidora, InstalacaoEntity, EnderecoEntity, ItemFatura as ItemFaturaEntity,
    TipoGrupoEnum, TipoBandeiraEnum, TipoItemFaturaEnum
)
from src.dto.fatura import Fatura
from src.dto.unidade import Unidade
from src.dto.instalacao import Instalacao
from src.dto.referencia import Referencia
from src.dto.item_fatura import ItemFatura
from src.dto.tipo_item_fatura import TipoItemFatura
from src.dto.medidor import Medidor
from src.dto.concessionaria import Concessionaria
from src.dto.tipo_grupo import TipoGrupo
from src.dto.endereco import Endereco
from src.dto.contato import Contato
from src.dto.bandeira_tarifaria import BandeiraTarifaria
from src.dto.tipo_bandeira_tarifaria import TipoBandeiraTarifaria
from src.dto.imposto import Imposto
from datetime import date

class FaturaMapper:
    @staticmethod
    def to_dto(entity: FaturaEnergia) -> Fatura:
        # Mapeamento Entity -> DTO
        
        # 1. Endereço
        end_ent = entity.instalacao.unidade.endereco
        endereco_dto = Endereco(
            id=end_ent.id,
            tipo_logradouro="", # Não persistido
            logradouro=end_ent.logradouro or "",
            numero=end_ent.numero or "",
            complemento=end_ent.complemento or "",
            bairro=end_ent.bairro or "",
            cidade=end_ent.cidade or "",
            estado=end_ent.estado or "",
            cep=end_ent.cep or "",
            latitude=end_ent.latitude or 0.0,
            longitude=end_ent.longitude or 0.0
        )
        
        # 2. Unidade
        uni_ent = entity.instalacao.unidade
        unidade_dto = Unidade(
            id=uni_ent.id,
            nome=uni_ent.nome,
            endereco=endereco_dto,
            contato=Contato(id=0, telefone=uni_ent.telefone or "", email=uni_ent.email or "")
        )
        
        # 3. Instalação
        inst_ent = entity.instalacao
        instalacao_dto = Instalacao(
            id=inst_ent.id,
            unidade=unidade_dto,
            medidor=Medidor(
                id=0, 
                identificador=inst_ent.medidor_identificador or "", 
                constante_kwh=inst_ent.medidor_constante_kwh or 1.0, 
                constante_kw=1.0, constante_kvarh=1.0
            ),
            concessionaria=Concessionaria(id=0, nome=inst_ent.concessionaria_nome or "", sigla=""),
            tipo_grupo=TipoGrupo[inst_ent.tipo_grupo.name]
        )
        
        # 4. Referência
        referencia_dto = Referencia(ano=entity.ano_referencia, mes=entity.mes_referencia)
        
        # 5. Itens
        itens_dto = []
        for item_ent in entity.itens:
            # Mapeia Enum Entity -> Enum DTO (Assumindo nomes compatíveis)
            try:
                tipo_dto = TipoItemFatura[item_ent.tipo.name]
            except:
                tipo_dto = TipoItemFatura.OUTROS
                
            itens_dto.append(ItemFatura(
                tipo=tipo_dto,
                descricao=item_ent.descricao,
                quantidade=item_ent.quantidade,
                tarifa=item_ent.tarifa_unitaria,
                valor_total_faturado=item_ent.valor_item
            ))
            
        # 6. Bandeira
        tipo_bandeira_dto = TipoBandeiraTarifaria.VERDE
        if entity.bandeira_tipo:
            try:
                tipo_bandeira_dto = TipoBandeiraTarifaria[entity.bandeira_tipo.value]
            except:
                pass
                
        bandeira_dto = BandeiraTarifaria(
            id=0,
            referencia=referencia_dto,
            tipo=tipo_bandeira_dto,
            custo_adicional_por_100_kwh=entity.bandeira_valor
        )
        
        # 7. Imposto
        imposto_dto = Imposto(
            pis=entity.imposto_pis,
            cofins=entity.imposto_cofins,
            icms=entity.imposto_icms
        )

        return Fatura(
            instalacao=instalacao_dto,
            referencia=referencia_dto,
            numero_nf=str(entity.id),
            vencimento=entity.data_vencimento or date.today(),
            bandeira=bandeira_dto,
            imposto=imposto_dto,
            itens=itens_dto,
            relatorio_auditoria=entity.relatorio_auditoria
        )

    @staticmethod
    def to_entity(dto: Fatura) -> FaturaEnergia:
        # Mapeamento DTO -> Entity
        # Nota: Este método assume que as entidades relacionadas (Unidade, Instalação) 
        # já existem ou serão gerenciadas pelo repositório. 
        # Aqui retornamos a FaturaEnergia populada.
        
        # Mapeia Itens
        itens_entity = []
        for item_dto in dto.itens:
            # Mapeia Enum DTO -> Enum Entity
            try:
                tipo_ent = TipoItemFaturaEnum(item_dto.tipo.name)
            except:
                tipo_ent = TipoItemFaturaEnum.OUTROS
                
            itens_entity.append(ItemFaturaEntity(
                tipo=tipo_ent,
                descricao=item_dto.descricao,
                quantidade=item_dto.quantidade,
                tarifa_unitaria=item_dto.tarifa,
                valor_item=item_dto.valor_total_faturado
            ))
            
        # Mapeia Bandeira
        try:
            bandeira_enum = TipoBandeiraEnum(dto.bandeira.tipo.name)
        except:
            bandeira_enum = TipoBandeiraEnum.VERDE

        # Calcula total se não vier (soma dos itens)
        total = dto.valor_total_faturado
        if total == 0 and itens_entity:
            total = sum(i.valor_item for i in itens_entity)

        return FaturaEnergia(
            # instalacao_id deve ser setado pelo repositório ao buscar/criar a instalação
            mes_referencia=dto.referencia.mes,
            ano_referencia=dto.referencia.ano,
            data_vencimento=dto.vencimento,
            
            imposto_icms=dto.imposto.icms,
            imposto_pis=dto.imposto.pis,
            imposto_cofins=dto.imposto.cofins,
            
            bandeira_tipo=bandeira_enum,
            bandeira_valor=dto.bandeira.custo_adicional_por_100_kwh,
            
            valor_total_fatura=total,
            status_auditoria="PENDENTE",
            relatorio_auditoria=dto.relatorio_auditoria,
            itens=itens_entity
        )
