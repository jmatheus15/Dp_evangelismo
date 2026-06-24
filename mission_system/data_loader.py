# -*- coding: utf-8 -*-
"""
Módulo de Carregamento - Experiência Sim ou Não.
"""
import pandas as pd
import os
from mission_system import config

class Participant:
    def __init__(self, name, birth_date, has_experience):
        self.name = str(name).strip()
        self.birth_date = birth_date
        self.age = self._calculate_age(birth_date)
        self.is_minor = 1 if self.age < 18 else 0
        self.age_group = self._parse_age_group(self.age)
        self.gender = self._infer_gender(self.name)
        
        # Volta para a estrutura Sim ou Não solicitada
        self.experience_str = "Sim" if has_experience else "Não"
        self.experience_score = 3 if has_experience else 0

    def _calculate_age(self, birth_date):
        try:
            current_year = 2026
            if isinstance(birth_date, str):
                dt = pd.to_datetime(birth_date).date()
            else:
                dt = birth_date
            if dt.year >= current_year: return 18
            return current_year - dt.year
        except:
            return 18

    def _parse_age_group(self, age):
        if 12 <= age <= 17: return "12-17"
        elif 18 <= age <= 25: return "18-25"
        elif 26 <= age <= 40: return "26-40"
        else: return "Acima de 40"

    def _infer_gender(self, full_name):
        first_name = full_name.split()[0].upper()
        f_names = ["MARIA", "IASMIM", "NATÁLIA", "NATALIA", "SARA", "ANA", "NATHALY", "GABRIELA", 
                   "LÍVIA", "LIVIA", "LETÍCIA", "LETICIA", "AYRA", "YASMIM", "CAMYLLA", "MAYSA", 
                   "LÍDIA", "LIDIA", "ESTER", "TAÍS", "TAIS", "NICOLY", "SAMANTHA", "SAMARA", 
                   "SARAH", "KENELLY", "THAINÁ", "THAINA", "IOHANA", "RAFAELLA", "JAMILLY", 
                   "JUNIA", "REBECA", "MAYLLA", "TEREZINHA", "ÉMILE", "EMILE", "YOHANA", "WAYANNE", 
                   "FLÁVIA", "FLAVIA", "EDILVA", "THAMIRES", "BRUNA", "PRISCILA", "NICOLE", "BIANCA"]
        if first_name in f_names: return "Feminino"
        if first_name.endswith("A") and first_name not in ["CARLOS", "LUCAS", "MATHEUS", "MICAEL", "REIS"]:
            return "Feminino"
        return "Masculino"

class DataLoader:
    def __init__(self, filepath):
        self.filepath = filepath
        self.participants = []
        self.leaders = []

    def load_and_validate(self):
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"Erro: O arquivo '{self.filepath}' não foi encontrado.")

        if self.filepath.endswith('.csv'):
            df = pd.read_csv(self.filepath)
        else:
            df = pd.read_excel(self.filepath)

        df = df.drop_duplicates(subset=[config.COLUNA_NOME])

        for index, row in df.iterrows():
            if pd.isna(row[config.COLUNA_NOME]) or str(row[config.COLUNA_NOME]).strip() == "":
                continue

            name = str(row[config.COLUNA_NOME]).strip()
            birth_date = row[config.COLUNA_NASCIMENTO]
            exp_val = str(row[config.COLUNA_JA_PARTICIPOU]).strip().upper()
            has_exp = exp_val in ["SIM", "S", "TRUE", "1"]

            is_leader = False
            assigned_color = "Sem Cor"
            for key, color in config.LIDERES_MAPA.items():
                if key.lower() in name.lower():
                    is_leader = True
                    assigned_color = color
                    break

            p_obj = Participant(name, birth_date, has_exp)

            if is_leader:
                self.leaders.append({"object": p_obj, "color": assigned_color})
            else:
                self.participants.append(p_obj)

        return self.participants, self.leaders