from abc import ABC, abstractmethod
from datetime import date
from src.dto.fatura import Fatura
from src.dto.tipo_item_fatura import TipoItemFatura
from src.dto.tipo_grupo import TipoGrupo

class IRegraAuditoria(ABC):
    """Interface para regras de auditoria (SOLID: Open/Closed Principle)"""
    
    @abstractmethod
    def validar(self, fatura: Fatura) -> dict:
        pass

class RegraUltrapassagemDemanda(IRegraAuditoria):
    """Valida se a demanda medida ultrapassou a contratada (REN 1.000)"""
    
    def validar(self, fatura: Fatura) -> dict:
        # Extrair demanda medida dos itens da fatura
        demanda_medida = 0.0
        for item in fatura.itens:
            if item.tipo == TipoItemFatura.DEMANDA_ULTRAPASSAGEM:
                demanda_medida = item.quantidade
                break
        
        # Como não temos a demanda contratada no DTO de Fatura (está na Unidade/Instalação),
        # vamos assumir um valor fixo ou tentar pegar do mock se disponível.
        # No protótipo anterior, estava em fatura.unidade.demanda_contratada_kw.
        # Agora está em fatura.instalacao.unidade... mas o mock não tem esse campo populado corretamente ainda.
        # Vamos assumir 100.0 kW para teste se não houver dado.
        demanda_contratada = 100.0 
        
        if demanda_medida == 0:
             return {"status": "N/A", "msg": "Dados de demanda ausentes na fatura"}

        limite = demanda_contratada * 1.05 # 5% tolerância
        
        if demanda_medida > limite:
            excesso = demanda_medida - demanda_contratada
            return {
                "status": "ERRO",
                "msg": f"Ultrapassagem de Demanda: {excesso:.2f} kW acima do contratado.",
                "valor_estimado_multa": excesso * 30.0 # Valor fictício da tarifa de ultrapassagem
            }
        return {"status": "OK", "msg": "Demanda dentro do limite."}

from src.services.aneel_service import AneelService
from src.database.connection import SessionLocal

class RegraTarifaProporcional(IRegraAuditoria):
    """Valida o cálculo proporcional em meses de reajuste (REN 1.000)"""
    
    def __init__(self, aneel_service: AneelService):
        self.aneel_service = aneel_service

    def validar(self, fatura: Fatura) -> dict:
        # Precisamos das datas de leitura. No DTO atual, temos apenas 'vencimento' e 'referencia'.
        # O OCRService extraiu 'data_anterior' e 'data_atual' mas o DTO Fatura não tem esses campos explícitos no nível raiz,
        # eles deveriam estar em 'leitura' ou similar.
        # Para o protótipo, vamos usar o mês de referência para validar a vigência.
        
        # Consulta Tarifa na ANEEL
        distribuidora = fatura.instalacao.concessionaria.nome
        # Data de referência aproximada (dia 1 do mês da fatura)
        data_ref = date(fatura.referencia.ano, fatura.referencia.mes, 1)
        
        # Busca tarifa vigente
        # Identifica se é Grupo A ou B baseado na instalação (ou mock)
        grupo = "A4" if fatura.instalacao.tipo_grupo == TipoGrupo.A else "B3"
        
        tarifa_aneel = self.aneel_service.get_tarifa(distribuidora, data_ref, grupo) 
        
        if tarifa_aneel:
            # Busca Bandeira Tarifária
            bandeira = self.aneel_service.get_bandeira(fatura.referencia.mes, fatura.referencia.ano)
            custo_bandeira_kwh = bandeira["valor_adicional"] / 100.0 # Converte de R$/100kWh para R$/kWh
            
            # Cálculo da Tarifa com Impostos (Gross up)
            # Tarifa Final = (TUSD + TE + Bandeira) / (1 - (ICMS + PIS + COFINS))
            
            tusd = tarifa_aneel['tusd_kwh']
            te = tarifa_aneel['te_kwh']
            tarifa_base = tusd + te + custo_bandeira_kwh
            
            imposto = fatura.imposto
            aliquota_total = (imposto.icms + imposto.pis + imposto.cofins) / 100.0
            
            # Evita divisão por zero ou alíquota absurda
            if aliquota_total >= 1.0:
                aliquota_total = 0.0
                
            tarifa_calculada = tarifa_base / (1 - aliquota_total)
            
            msg = f"Tarifa ANEEL (S/ Impostos): R$ {tarifa_base:.4f} (TUSD: {tusd:.4f} + TE: {te:.4f} + Band. {bandeira['tipo']}: {custo_bandeira_kwh:.4f}). "
            msg += f"Impostos: {aliquota_total*100:.2f}%. "
            msg += f"Tarifa Calculada (C/ Impostos): R$ {tarifa_calculada:.4f}. "
            
            # Comparação com a fatura
            tarifa_fatura = 0.0
            for item in fatura.itens:
                if item.tarifa > 0:
                    tarifa_fatura = item.tarifa
                    break
            
            status = "OK"
            if tarifa_fatura > 0:
                diff = abs(tarifa_fatura - tarifa_calculada)
                # Tolerância de 5%
                if diff > (tarifa_calculada * 0.05):
                    status = "ALERTA"
                    msg += f"Divergência! Tarifa na Fatura: R$ {tarifa_fatura:.4f}."
                else:
                    msg += f"Compatível com Fatura (R$ {tarifa_fatura:.4f})."
            else:
                msg += "Tarifa unitária não encontrada na fatura para comparação."

            if tarifa_aneel.get("tusd_kw"):
                msg += f" | TUSD Demanda (S/ Impostos): R$ {tarifa_aneel['tusd_kw']:.2f}"
                
            return {
                "status": status, 
                "msg": msg
            }
        
        return {"status": "ALERTA", "msg": "Não foi possível validar a tarifa na ANEEL."}

class RegraValidacaoImpostos(IRegraAuditoria):
    """Valida se as alíquotas de impostos estão dentro do esperado"""
    
    def validar(self, fatura: Fatura) -> dict:
        imposto = fatura.imposto
        msgs = []
        
        # ICMS RJ (Geralmente 18% ou 20% + FECP, mas varia. Alerta se for muito discrepante)
        if imposto.icms > 0:
            if imposto.icms < 15 or imposto.icms > 35:
                msgs.append(f"ICMS incomum: {imposto.icms}%")
        else:
            msgs.append("ICMS não detectado ou zerado.")
            
        # PIS/COFINS (Varia, mas geralmente ~1% e ~5%)
        if imposto.pis > 5:
             msgs.append(f"PIS alto: {imposto.pis}%")
             
        if imposto.cofins > 10:
             msgs.append(f"COFINS alto: {imposto.cofins}%")
             
        if msgs:
            return {"status": "ALERTA", "msg": " | ".join(msgs)}
            
        return {"status": "OK", "msg": "Impostos dentro dos parâmetros esperados."}

class RegraIndicadoresContinuidade(IRegraAuditoria):
    """
    Valida os indicadores de continuidade (DIC, FIC, DMIC, DICRI) conforme REN 1.000.
    Verifica se houve violação dos limites e se a compensação financeira foi creditada.
    """
    
    def validar(self, fatura: Fatura) -> dict:
        if not fatura.indicadores:
            return {"status": "N/A", "msg": "Indicadores de continuidade não extraídos."}
            
        violacoes = []
        compensacoes_encontradas = []
        
        # Procura por itens de compensação na fatura
        for item in fatura.itens:
            desc = item.descricao.upper()
            if "COMPENSA" in desc or "CREDITO" in desc:
                if "DIC" in desc or "FIC" in desc or "DMIC" in desc:
                    compensacoes_encontradas.append(desc)
        
        inds = fatura.indicadores
        lista_inds = [
            ("DIC", inds.dic),
            ("FIC", inds.fic),
            ("DMIC", inds.dmic),
            ("DICRI", inds.dicri)
        ]
        
        status_geral = "OK"
        msgs = []
        
        for nome, ind in lista_inds:
            if ind and ind.apurado_mensal > ind.limite_mensal:
                # Violação detectada
                msg_violacao = f"{nome} violado (Apurado: {ind.apurado_mensal:.2f} > Limite: {ind.limite_mensal:.2f})"
                
                # Verifica se houve compensação
                compensado = False
                for comp in compensacoes_encontradas:
                    if nome in comp:
                        compensado = True
                        break
                
                if compensado:
                    msgs.append(f"{msg_violacao} [COMPENSADO]")
                else:
                    status_geral = "ALERTA"
                    msgs.append(f"{msg_violacao} [NÃO COMPENSADO - REQUERER CRÉDITO]")
            elif ind:
                msgs.append(f"{nome} OK")
                
        if not msgs:
             return {"status": "OK", "msg": "Indicadores dentro dos limites."}
             
        return {"status": status_geral, "msg": " | ".join(msgs)}

class RegraDuplicidadeFatura(IRegraAuditoria):
    """
    Verifica se já existe uma fatura cadastrada para a mesma instalação e competência.
    Evita pagamentos em duplicidade (Art. 323 REN 1.000).
    """
    
    def __init__(self, db_session):
        self.db = db_session
        
    def validar(self, fatura: Fatura) -> dict:
        # Se a fatura não tiver instalação vinculada (mock), não dá pra validar
        if not fatura.instalacao or fatura.instalacao.id == 0:
             return {"status": "N/A", "msg": "Instalação não identificada para verificação de duplicidade."}
             
        from src.models.entities import FaturaEnergia
        
        # Busca no banco
        existente = self.db.query(FaturaEnergia).filter(
            FaturaEnergia.instalacao_id == fatura.instalacao.id,
            FaturaEnergia.mes_referencia == fatura.referencia.mes,
            FaturaEnergia.ano_referencia == fatura.referencia.ano
        ).first()
        
        if existente:
            return {
                "status": "ERRO", 
                "msg": f"Duplicidade! Fatura já existe no banco (ID: {existente.id}). Risco de pagamento duplo."
            }
            
        return {"status": "OK", "msg": "Sem duplicidade detectada."}

class AuditoriaService:
    """
    Serviço de Domínio que orquestra as regras de auditoria.
    Baseado na Resolução Normativa ANEEL nº 1.000/2021 (REN 1000).
    """
    
    def __init__(self):
        # Injeção de Dependência Manual (Idealmente usar container)
        self.db = SessionLocal()
        self.aneel_service = AneelService(self.db)
        
        self.regras = [
            RegraUltrapassagemDemanda(),
            RegraTarifaProporcional(self.aneel_service),
            RegraValidacaoImpostos(),
            RegraIndicadoresContinuidade(),
            RegraDuplicidadeFatura(self.db)
        ]
    
    def auditar_fatura(self, fatura: Fatura) -> list:
        resultados = []
        for regra in self.regras:
            resultados.append(regra.validar(fatura))
        return resultados
        
    def __del__(self):
        self.db.close()
