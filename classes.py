import numpy as np
import random

def calc_overall(offense: float, defense: float, special_teams: float) -> float:
    return offense + defense + special_teams

class Team:
    def __init__(self, name: str, team_id: int, conference: str, division: str):
        self.name = name
        self.team_id = team_id
        self.conference = conference
        self.division = division
        self.wins = 0
        self.losses = 0
        self.preseason_rank = None # 1-16
        self.paired_division_same_conference = None
        self.paired_division_opposite_conference = None
        self.schedule = Schedule()
        self.bye_week = None

        # attributes
        self.offense = np.random.rand()
        self.defense = np.random.rand()
        self.special_teams = np.random.rand()
        self.overall = calc_overall(self.offense, self.defense, self.special_teams)


class Game:
    def __init__(self, home_team: Team, away_team: Team, week: int, bye_week: bool):
        self.home_team = home_team
        self.away_team = away_team
        self.week = week
        self.bye_week = bye_week

    def print_game_info(self):
        if not self.bye_week:
            print(f"Week {self.week}: {self.away_team.name} @ {self.home_team.name}")
        else:
            print("Bye week.")

class Schedule:
    def __init__(self):
        self.games = [None for _ in range(18)]

    def add_game(self, game: Game):
        self.games[game.week - 1] = game

