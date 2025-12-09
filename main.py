from classes import *
from constants import *
import random
import numpy as np
from datetime import date, time

def generate_all_teams(team_dict) -> list:
    all_teams = []

    for key in team_dict:
        name = team_dict[key]['team']
        id = key
        all_teams.append(Team(name, id, team_dict[key]['conference'], team_dict[key]['division']))

    #checking
    for team in all_teams:
        assert team.team_id >= 1
        assert team.team_id <= 32

    for conference in CONFERENCES:
        conference_teams = [team for team in all_teams if team.conference == conference]
        preseason_rank = sorted(conference_teams, key=lambda conference_team: conference_team.overall)
        for team in conference_teams:
            rank = preseason_rank.index(team)
            team.preseason_rank = rank

    return all_teams


def generate_schedule(all_teams):

    # 17 games:
    # 6 divisional games
    # 4 paired conference games
    # 4 paired opposite conference games
    # 2 against similar ranked conference teams
    # 1 against same rank opposite conference

    #decide paired divisions
    for conference in CONFERENCES:
        already_paired_divisions_same_conference = []
        already_paired_divisions_opposite_conference = []
        for division in DIVISIONS:
            teams = [team for team in all_teams if team.conference == conference and team.division == division]

            #same conference
            choices = [selected_division for selected_division in DIVISIONS if selected_division \
                       not in already_paired_divisions_same_conference and selected_division != division]
            paired_division_same_conference = random.choice(choices)
            already_paired_divisions_same_conference.append(paired_division_same_conference)

            #opposite conference
            choices = [selected_division for selected_division in DIVISIONS if selected_division \
                       not in already_paired_divisions_opposite_conference]
            paired_division_opposite_conference = random.choice(choices)
            already_paired_divisions_opposite_conference.append(paired_division_opposite_conference)

            for team in teams:
                team.paired_division_same_conference = paired_division_same_conference
                team.paired_division_opposite_conference = paired_division_opposite_conference


    # assign bye weeks: thank you https://github.com/hmarquardtMIDS/nfl-schedule/blob/main/src/generator.py
    while True:
        bye_week_range = list(range(5, 15))  # Weeks 5 through 14
        teams_to_assign = all_teams.copy()

        random.shuffle(teams_to_assign)

        bye_weeks_count = {week: 0 for week in bye_week_range}  # teams with that bye week

        while teams_to_assign:
            available_weeks = [week for week in bye_week_range if bye_weeks_count[week] < 6]
            if not available_weeks:
                continue

            week = random.choice(available_weeks)
            teams_on_bye = random.sample(teams_to_assign, min(2, len(teams_to_assign)))

            for team in teams_on_bye:
                team.bye_week = week
                bye_game = Game(None, None, week, True)
                team.schedule.add_game(bye_game)
                teams_to_assign.remove(team)

            bye_weeks_count[week] += 2
        break


    #rest of games
    for team_to_schedule in all_teams:
        available_weeks = list(range(1, 18))
        available_weeks.remove(team_to_schedule.bye_week)

        #divisional games
        all_division_teams = [team for team in all_teams if team.conference == team_to_schedule.conference \
                                       and team.division == team_to_schedule.division]
        divisional_opponents = [team for team in all_division_teams if team is not team_to_schedule]
        for opponent in divisional_opponents:
            home = False
            for _ in range(2):
                week = random.choice(available_weeks)
                available_weeks.remove(week)

                home_team = team_to_schedule if home else opponent
                away_team = opponent if home else team_to_schedule
                game = Game(home_team, away_team, week, False)
                team_to_schedule.schedule.add_game(game)
                opponent.schedule.add_game(game)

                home = True

        # paired same conference and opposite conference games
        paired_division_opponents_same_conference = [team for team in all_teams if team.conference == team_to_schedule.conference \
                                                        and team.division == team_to_schedule.paired_division_same_conference]
        paired_division_opponents_opposite_conference = [team for team in all_teams if team.conference == (CONFERENCES[0] if team_to_schedule.conference == CONFERENCES[1] else CONFERENCES[1]) \
                                                        and team.division == team_to_schedule.paired_division_same_conference]
        for opponent in paired_division_opponents_same_conference:
            week = random.choice(available_weeks)
            available_weeks.remove(week)
            home = random.choice([True, False])

            home_team = team_to_schedule if home else opponent
            away_team = opponent if home else team_to_schedule
            game = Game(home_team, away_team, week, False)
            team_to_schedule.schedule.add_game(game)
            opponent.schedule.add_game(game)

        for opponent in paired_division_opponents_opposite_conference:
            week = random.choice(available_weeks)
            available_weeks.remove(week)
            home = random.choice([True, False])

            home_team = team_to_schedule if home else opponent
            away_team = opponent if home else team_to_schedule
            game = Game(home_team, away_team, week, False)
            team_to_schedule.schedule.add_game(game)
            opponent.schedule.add_game(game)

        #same conference similar rank
        hi_similar_team = None
        lo_similar_team = None
        opposite_conference_same_rank = None
        for team in all_teams:
            if (team.preseason_rank == team_to_schedule.preseason_rank + 1) and (team.conference == team_to_schedule.conference):
                hi_similar_team = team
            elif (team.preseason_rank == team_to_schedule.preseason_rank - 1) and (team.conference == team_to_schedule.conference):
                lo_similar_team = team
            elif (team.preseason_rank == team_to_schedule.preseason_rank) and (team.conference != team_to_schedule.conference):
                opposite_conference_same_rank = team

        for opponent in [hi_similar_team, lo_similar_team, opposite_conference_same_rank]:
            week = random.choice(available_weeks)
            available_weeks.remove(week)
            home = random.choice([True, False])

            home_team = team_to_schedule if home else opponent
            away_team = opponent if home else team_to_schedule
            game = Game(home_team, away_team, week, False)
            team_to_schedule.schedule.add_game(game)
            opponent.schedule.add_game(game)


        assert len(team_to_schedule.schedule.games) == 18

class Season:
    def __init__(self):
        # setup
        self.all_teams = generate_all_teams(NFL_TEAMS_DICT)

    def sim_season(self, all_teams):
        generate_schedule(all_teams)


if __name__ == "__main__":
    season = Season()
    season.sim_season(season.all_teams)
