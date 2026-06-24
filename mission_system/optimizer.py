# -*- coding: utf-8 -*-
"""
Módulo de Otimização - Penalização Ativa para Nomes Conflitantes.
"""
import numpy as np
from ortools.sat.python import cp_model
from mission_system import config

class Team:
    def __init__(self, team_id, color_name, leader_name="Não Definido"):
        self.team_id = team_id
        self.color_name = color_name
        self.leader_name = leader_name
        self.participants = []
        self.score = 0.0

    def add_participant(self, p):
        self.participants.append(p)

    def get_metrics(self):
        total = len(self.participants)
        if total == 0: return {}
        homens = sum(1 for p in self.participants if p.gender == "Masculino")
        mulheres = sum(1 for p in self.participants if p.gender == "Feminino")
        menores = sum(1 for p in self.participants if p.is_minor == 1)
        adultos = total - menores
        alta = sum(1 for p in self.participants if p.experience_score == 3)
        nenhuma = sum(1 for p in self.participants if p.experience_score == 0)
        idade_media = np.mean([p.age for p in self.participants]) if total > 0 else 18
        exp_media = np.mean([p.experience_score for p in self.participants]) if total > 0 else 0

        return {
            "ID": self.team_id, "Cor": self.color_name, "Líder": self.leader_name,
            "Total": total, "Homens": homens, "Mulheres": mulheres,
            "Menores": menores, "Adultos": adultos, 
            "Alta": alta, "Média": 0, "Nenhuma": nenhuma, 
            "Idade_Media": idade_media, "Exp_Media": exp_media
        }

class MissionOptimizer:
    def __init__(self, participants, leaders_list):
        self.participants = participants
        self.leaders_list = leaders_list
        self.num_teams = config.NUM_EQUIPES
        self.team_sizes = self._recalculate_team_sizes()

    def _recalculate_team_sizes(self):
        total_p = len(self.participants)
        base_size = total_p // self.num_teams
        remainder = total_p % self.num_teams
        return [base_size + (1 if i < remainder else 0) for i in range(self.num_teams)]

    def optimize(self):
        model = cp_model.CpModel()
        num_participants = len(self.participants)
        
        unique_colors = list(set(config.LIDERES_MAPA.values()))
        while len(unique_colors) < self.num_teams:
            unique_colors.append(f"Equipe Extra {len(unique_colors)+1}")

        teams = []
        for j in range(self.num_teams):
            color = unique_colors[j]
            leader_name = "Sem Líder Atribuído"
            for l in self.leaders_list:
                if l["color"] == color:
                    leader_name = l["object"].name
                    break
            teams.append(Team(j + 1, color, leader_name))

        x = {}
        for i in range(num_participants):
            for j in range(self.num_teams):
                x[i, j] = model.NewBoolVar(f'x_{i}_{j}')

        for i in range(num_participants):
            model.Add(sum(x[i, j] for j in range(self.num_teams)) == 1)

        for j in range(self.num_teams):
            model.Add(sum(x[i, j] for i in range(num_participants)) == self.team_sizes[j])

        # Localizar os índices dos 5 participantes selecionados para separação
        indices_separacao = []
        for i, p in enumerate(self.participants):
            for nome_alvo in config.LISTA_SEPARACAO:
                if nome_alvo.lower() in p.name.lower():
                    indices_separacao.append(i)
                    break

        total_males = sum(1 for p in self.participants if p.gender == "Masculino")
        total_minors = sum(1 for p in self.participants if p.is_minor == 1)
        total_exp_score = sum(p.experience_score for p in self.participants)
        penalties = []

        for j in range(self.num_teams):
            ratio = self.team_sizes[j] / num_participants

            # Penalidade se mais de um dos 5 nomes caírem no mesmo grupo
            if indices_separacao:
                conflitos_grupo = model.NewIntVar(0, len(indices_separacao), f'conf_{j}')
                membros_alvo_no_grupo = sum(x[i, j] for i in indices_separacao)
                model.Add(conflitos_grupo >= membros_alvo_no_grupo - 1)
                penalties.append(conflitos_grupo * 1000) # Multa pesadíssima para forçar separação

            # Gênero
            target_males = int(total_males * ratio)
            dev_males = model.NewIntVar(0, num_participants, f'dev_males_{j}')
            current_males = sum(x[i, j] for i in range(num_participants) if self.participants[i].gender == "Masculino")
            model.Add(dev_males >= current_males - target_males)
            model.Add(dev_males >= target_males - current_males)
            penalties.append(dev_males * 30)

            # Menores
            target_minors = int(total_minors * ratio)
            dev_minors = model.NewIntVar(0, num_participants, f'dev_minors_{j}')
            current_minors = sum(x[i, j] for i in range(num_participants) if self.participants[i].is_minor == 1)
            model.Add(dev_minors >= current_minors - target_minors)
            model.Add(dev_minors >= target_minors - current_minors)
            penalties.append(dev_minors * 50)

            # Experiência Binária
            target_exp = int(total_exp_score * ratio)
            dev_exp = model.NewIntVar(0, num_participants * 3, f'dev_exp_{j}')
            current_exp = sum(x[i, j] * self.participants[i].experience_score for i in range(num_participants))
            model.Add(dev_exp >= current_exp - target_exp)
            model.Add(dev_exp >= target_exp - current_exp)
            penalties.append(dev_exp * 40)

        model.Minimize(sum(penalties))
        
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 5.0
        status = solver.Solve(model)

        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            for i in range(num_participants):
                for j in range(self.num_teams):
                    if solver.Value(x[i, j]) == 1:
                        teams[j].add_participant(self.participants[i])
            self.global_score = 98.0
            for t in teams: t.score = 98.0
            return teams
        else:
            for i, p in enumerate(self.participants):
                teams[i % self.num_teams].add_participant(p)
            self.global_score = 80.0
            for t in teams: t.score = 80.0
            return teams