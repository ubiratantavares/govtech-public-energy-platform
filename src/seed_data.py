import sys
import os
import glob

# Adiciona a raiz do projeto ao path para permitir imports como 'from src...'
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from src.database.connection import SessionLocal, engine, Base
from src.models.entities import UnidadeConsumidora, TipoGrupoEnum, InstalacaoEntity, EnderecoEntity
from src.services.ocr_service import OCRService
from src.services.audit_service import AuditoriaService

def seed_database():
    # 1. Recriar Banco
    print("Recriando tabelas...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    ocr_service = OCRService()
    audit_service = AuditoriaService()
    
    try:
        # 2. Criar Unidades Consumidoras (Mock baseados nos nomes dos arquivos)
        print("Cadastrando Unidades...")
        
        # 1. Posto 02 (Grupo A)
        end1 = EnderecoEntity(
            logradouro="Rua da Educação", numero="100", bairro="Centro", 
            cidade="São Gonçalo", estado="RJ", cep="24440-000", 
            latitude=-22.8269, longitude=-43.0539
        )
        db.add(end1)
        db.flush()
        
        uc1 = UnidadeConsumidora(
            nome="Posto de Saúde 02",
            endereco_id=end1.id
        )
        db.add(uc1)
        db.flush()
        
        inst1 = InstalacaoEntity(
            unidade_id=uc1.id,
            codigo_instalacao="9999929-3",
            concessionaria_nome="Enel",
            tipo_grupo=TipoGrupoEnum.A,
            medidor_identificador="12345678",
            medidor_constante_kwh=1.0
        )
        db.add(inst1)
        
        # 2. Posto 03 (Grupo B)
        end2 = EnderecoEntity(
            logradouro="Av. Saúde", numero="500", bairro="Rocha", 
            cidade="São Gonçalo", estado="RJ", cep="24445-000", 
            latitude=-22.8350, longitude=-43.0450
        )
        db.add(end2)
        db.flush()
        
        uc2 = UnidadeConsumidora(
            nome="Posto de Saúde 03",
            endereco_id=end2.id
        )
        db.add(uc2)
        db.flush()
        
        inst2 = InstalacaoEntity(
            unidade_id=uc2.id,
            codigo_instalacao="84401-2",
            concessionaria_nome="Enel",
            tipo_grupo=TipoGrupoEnum.B,
            medidor_identificador="87654321",
            medidor_constante_kwh=1.0
        )
        db.add(inst2)
        
        # 3. Posto 04 (Grupo B)
        end3 = EnderecoEntity(
            logradouro="Rua Neves", numero="10", bairro="Neves", 
            cidade="São Gonçalo", estado="RJ", cep="24425-000", 
            latitude=-22.8150, longitude=-43.0650
        )
        db.add(end3)
        db.flush()
        
        uc3 = UnidadeConsumidora(
            nome="Posto de Saúde 04",
            endereco_id=end3.id
        )
        db.add(uc3)
        db.flush()
        
        inst3 = InstalacaoEntity(
            unidade_id=uc3.id,
            codigo_instalacao="7648-1",
            concessionaria_nome="Enel",
            tipo_grupo=TipoGrupoEnum.B,
            medidor_identificador="11223344",
            medidor_constante_kwh=1.0
        )
        db.add(inst3)

        db.commit()
        
        # Mapeamento para busca rápida no loop
        unidades_map = {
            "posto 02": inst1,
            "posto 03": inst2,
            "posto 04": inst3
        }
        
        # 3. Processar Faturas Reais
        path_faturas = os.path.join(os.path.dirname(__file__), "../docs/faturas/*.pdf")
        arquivos = glob.glob(path_faturas)
        print(f"Encontrados {len(arquivos)} arquivos de fatura.")
        
        for arquivo in arquivos:
            nome_arquivo = os.path.basename(arquivo)
            print(f"Processando: {nome_arquivo}")
            
            # Identifica a unidade pelo nome do arquivo
            instalacao_encontrada = None
            for key, inst in unidades_map.items():
                if key in nome_arquivo.lower():
                    instalacao_encontrada = inst
                    break
            
            if not instalacao_encontrada:
                print("  -> Pular: Unidade não cadastrada para este arquivo.")
                continue

            # Extração OCR
            try:
                # Passa um mock de instalação para o OCR, mas depois atualizamos com a real
                fatura_dto = ocr_service.processar_pdf(arquivo)
                
                # Atualiza com a instalação correta do banco
                # Precisamos reconstruir o DTO pois ele é imutável (frozen)
                # Mas o FaturaRepository vai lidar com a persistência baseada no DTO
                # O importante é que o DTO tenha dados coerentes para a auditoria
                
                # Auditoria
                resultados_auditoria = audit_service.auditar_fatura(fatura_dto)
                status_final = "OK"
                msgs = []
                for res in resultados_auditoria:
                    if res["status"] == "ALERTA":
                        status_final = "ALERTA"
                    msgs.append(res["msg"])
                
                if status_final == "ALERTA":
                    print(f"  -> Alertas encontrados: {len(msgs)}")
                
                # Persistência
                # O Repositório agora é inteligente. 
                # Mas para garantir que ele ligue na instalação que acabamos de criar,
                # vamos injetar os dados da instalação encontrada no DTO antes de salvar.
                
                # Hack: Atualizar o DTO com dados da instalação encontrada
                # Como é frozen, vamos criar um novo DTO de Instalação e Fatura
                from src.dto.instalacao import Instalacao
                from src.dto.unidade import Unidade
                from src.dto.medidor import Medidor
                from src.dto.concessionaria import Concessionaria
                from src.dto.tipo_grupo import TipoGrupo
                from src.dto.endereco import Endereco
                from src.dto.contato import Contato
                from src.dto.fatura import Fatura
                
                # Reconstrói DTOs para salvar corretamente vinculado
                novo_end = Endereco(
                    id=instalacao_encontrada.unidade.endereco.id,
                    logradouro=instalacao_encontrada.unidade.endereco.logradouro,
                    numero=instalacao_encontrada.unidade.endereco.numero,
                    bairro=instalacao_encontrada.unidade.endereco.bairro,
                    cidade=instalacao_encontrada.unidade.endereco.cidade,
                    estado=instalacao_encontrada.unidade.endereco.estado,
                    cep=instalacao_encontrada.unidade.endereco.cep,
                    latitude=instalacao_encontrada.unidade.endereco.latitude,
                    longitude=instalacao_encontrada.unidade.endereco.longitude,
                    tipo_logradouro="", complemento=""
                )
                
                nova_uc = Unidade(
                    id=instalacao_encontrada.unidade.id,
                    nome=instalacao_encontrada.unidade.nome,
                    endereco=novo_end,
                    contato=Contato(id=0, telefone="", email="")
                )
                
                nova_inst = Instalacao(
                    id=instalacao_encontrada.id,
                    unidade=nova_uc,
                    medidor=Medidor(id=0, identificador=instalacao_encontrada.medidor_identificador, constante_kwh=1.0, constante_kw=1.0, constante_kvarh=1.0),
                    concessionaria=Concessionaria(id=0, nome=instalacao_encontrada.concessionaria_nome, sigla=""),
                    tipo_grupo=TipoGrupo[instalacao_encontrada.tipo_grupo.name]
                )
                
                nova_fatura = Fatura(
                    instalacao=nova_inst,
                    referencia=fatura_dto.referencia,
                    numero_nf=fatura_dto.numero_nf,
                    vencimento=fatura_dto.vencimento,
                    bandeira=fatura_dto.bandeira,
                    imposto=fatura_dto.imposto,
                    relatorio_auditoria=fatura_dto.relatorio_auditoria,
                    itens=fatura_dto.itens
                )

                from src.repositories.fatura_repository import FaturaRepository
                repo = FaturaRepository(db)
                repo.salvar(nova_fatura, status_auditoria=status_final)
                print("  -> Salvo com sucesso.")
                
            except Exception as e:
                print(f"  -> Erro ao processar: {e}")
        
        db.commit()
        print("\nCarga de dados concluída!")
        
    except Exception as e:
        print(f"Erro fatal: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
