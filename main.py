# -*- coding: utf-8 -*-
"""
Módulo Principal de Execução com Salvamento Direto nos Downloads do Sistema.
"""
import os
from mission_system.data_loader import DataLoader
from mission_system.optimizer import MissionOptimizer
from mission_system.reports import ReportGenerator

def main():
    # 1. Localiza a pasta Downloads padrão do utilizador logado no sistema operacional
    home_dir = os.path.expanduser("~")
    downloads_folder = os.path.join(home_dir, "Downloads")
    
    # Caminhos completos de saída definidos para a pasta de downloads
    excel_output_path = os.path.join(downloads_folder, "equipes_missionarias.xlsx")
    pdf_output_path = os.path.join(downloads_folder, "equipes_missionarias.pdf")

    # Nome do ficheiro de dados que você colocou junto com o main.py
    excel_file = "inscritos_evangelismo.xlsx"
    
    print("[INFO] Iniciando o sistema de distribuição automática de equipes...")
    
    try:
        # Carregamento e Isolamento de Líderes
        loader = DataLoader(excel_file)
        participants, leaders = loader.load_and_validate()
        
        # Otimização Combinatória via CP-SAT
        print("[INFO] Executando otimizador matemático por cores...")
        optimizer = MissionOptimizer(participants, leaders)
        teams = optimizer.optimize()
        
        # Geração dos arquivos diretamente na pasta de Downloads do seu computador
        print(f"[INFO] Exportando relatórios direto para: {downloads_folder}")
        reporter = ReportGenerator(teams, leaders, optimizer.global_score)
        reporter.generate_excel(excel_output_path)
        reporter.generate_pdf(pdf_output_path)
        
        print("\n" + "="*60)
        print("         DISTRIBUIÇÃO POR LÍDERES E CORES CONCLUÍDA")
        print("="*60)
        for t in teams:
            m = t.get_metrics()
            print(f"Equipe {m['Cor']} | Líder: {m['Líder']} | Liderados: {m['Total']} (Menores: {m['Menores']} / Experientes: {m['Alta']})")
        print("="*60)
        print("[SUCESSO] Processamento finalizado! Verifique a sua pasta de Downloads.")
        
    except Exception as e:
        print(f"\n[ERRO DO SISTEMA] {str(e)}")

if __name__ == "__main__":
    main()