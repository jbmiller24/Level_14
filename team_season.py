import requests
import pandas
from bs4 import BeautifulSoup

# Create a class to represent a team-season
class TeamSeason:
    def __init__(self, name, year, wins, losses, ot_loss, win_percentage, goals_for, goals_against):
        self.name = name
        self.year = year
        self.wins = wins
        self.losses = losses
        self.ot_loss = ot_loss
        self.win_percentage = win_percentage
        self.goals_for = goals_for
        self.goals_against = goals_against
    
    # Define a method to calculate goal difference
    def goal_difference(self):
        return self.goals_for - self.goals_against
    
    # Define a method to determine if the team-season has a winning record
    def winning_record(self):
        return self.wins > (self.losses + self.ot_loss)
    
    # Define a method to convert the object into a dictionary
    def to_dict(self):
        return {
            "Team": self.name,
            "Year": self.year,
            "Wins": self.wins,
            "Losses": self.losses,
            "OT Losses": self.ot_loss,
            "Win Percentage": self.win_percentage,
            "Goals For": self.goals_for,
            "Goals Against": self.goals_against,
            "Goal Differential": self.goal_difference(),
            "Winning Record": self.winning_record()
        }

# Empty list to eventually store teams in
teams = []

# Start at page 1
page_num = 1

# Continue through all available pages
while True:

    # Create the URL for the current page
    url = f"https://www.scrapethissite.com/pages/forms/?page_num={page_num}"

    # Request the website and error out if not available
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    # Convert HTML into a BeautifulSoup object
    soup = BeautifulSoup(response.text, "html.parser")

    # Find all the team rows on the current page
    team_list = soup.select("tr.team")
    if not team_list:
        break

    # Go through each team in the list
    for team in team_list:
        

        # Find the team name
        name = team.select_one("td.name").get_text(strip=True)

        # Find the year
        year = int(team.select_one("td.year").get_text(strip=True))

        # Find wins
        wins = int(team.select_one("td.wins").get_text(strip=True))

        # Find losses
        losses = int(team.select_one("td.losses").get_text(strip=True))

        # Find overtime losses
        ot_loss_text = team.select_one("td.ot-losses").get_text(strip=True)

        if ot_loss_text:
            ot_loss = int(ot_loss_text)
        else:
            ot_loss = 0

        # Find win percentage
        win_percentage = float(team.select_one("td.pct").get_text(strip=True))

        # Find goals for
        goals_for = int(team.select_one("td.gf").get_text(strip=True))

        # Find goals against
        goals_against = int(team.select_one("td.ga").get_text(strip=True))

        # Create a TeamSeason object
        team_season = TeamSeason(
            name, year, wins, losses, ot_loss,
            win_percentage, goals_for, goals_against
        )

        # Add the object to the team list
        teams.append(team_season)

    # Move to the next page
    page_num += 1

# Convert each TeamSeason object into a dictionary
team_dicts = []

for team in teams:
    team_dicts.append(team.to_dict())

# Create a Pandas DataFrame
df = pandas.DataFrame(team_dicts)

# Save the DataFrame as a CSV file
df.to_csv("hockey_team_statistics.csv", index=False)

print("CSV file successfully created!")

# Count team-seasons with winning records
winning_teams = 0

for team in teams:
    if team.winning_record():
        winning_teams += 1

# Find team-season with the most wins
most_wins = max(teams, key=lambda team: team.wins)

# Find team-season with highest win percentage
highest_percentage = max(teams, key=lambda team: team.win_percentage)

# Find team-season with greatest goal differential
greatest_difference = max(teams, key=lambda team: team.goal_difference())

# Display summary
print("\nHOCKEY STATISTICS SUMMARY")
print("-------------------------")

print("Total records collected:", len(teams))
print("Team-seasons with winning records:", winning_teams)

print("Most wins:",
      most_wins.name, most_wins.year, most_wins.wins)

print("Highest win percentage:",
      highest_percentage.name, highest_percentage.year,
      highest_percentage.win_percentage)

print("Greatest goal differential:",
      greatest_difference.name, greatest_difference.year,
      greatest_difference.goal_difference())