"""FastAPI program - chapter 4 - main.py"""

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date

import crud, schemas
from database import SessionLocal


api_description = """
This API provides read-only access to info from the swc fantasy football API
The enfpoints are grouped into the following categories:

## Analytics
Get information about the health of the API and counts of leagues, teams,
and players.
## Player
You can get a list of NFL players, or search for an individual player by
player_id.
## Scoring
You can get a list of NFL player performances, including the fantasy points
they scored using SWC league scoring.
## Membership
Get information about all the SWC fantasy football leagues and the teams in them,
"""

# fastapi constructor details added for Openiapi specification


app = FastAPI(
    description=api_description,
    title= "Sports World Central (SWC) Fantasy Football API,",
    version = "0.1"
)



# Dependency to get a database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", tags=["analytics"])
async def root():
    return {"message":"API health check is successful"}


@app.get("/v0/players/", response_model=list[schemas.Player],
         tags=["player"])
@app.get("/v0/players/", response_model=list[schemas.Player], tags=["player"])
def read_players(
    skip: int = Query(0, description="The number of items to skip at the beginning of API call."),
    limit: int = Query(100, description="The number of records to return after the skipped records."),
    minimum_last_changed_date: date = Query(None, description="The minimum data of change that you want to return records. Exclude any records changed before this."),
    first_name: str = Query(None, description="The first name of the players to return"),
    last_name: str = Query(None, description="The last name of the players to return"),
    db: Session = Depends(get_db)
):

    players = crud.get_players(db,
                               skip = skip,
                               limit = limit,
                               min_last_changed_date = minimum_last_changed_date,
                               first_name = first_name,
                               last_name = last_name)
    return players



@app.get("/v0/players/{player_id}", response_model=schemas.Player,
         summary="f you have an SWC Player ID of a player from another APIcall such as v0_get_players, you can call this APIusing the player ID",
         response_description="One NFL Player",
         operation_id="v0_get_player_by_player_id",
         tags=["player"])

def read_player(player_id: int, db: Session = Depends(get_db)):
    player = crud.get_player(db, player_id=player_id)

    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@app.get("/v0/performances/", response_model=list[schemas.Performance], tags=["scoring"])
def  read_performances(skip: int=0,
                      limit: int=100,
                      minimum_last_changed_date: date = None,
                      db: Session = Depends(get_db)):

    performances = crud.get_performances(db,
                                         skip = skip,
                                         limit = limit,
                                         min_last_changed_date = minimum_last_changed_date)
    return performances

@app.get("/v0/leagues/{league_id}", response_model=schemas.League, tags=["Membership"])
def read_league(league_id: int, db: Session = Depends(get_db)):
    league = crud.get_league(db, league_id=league_id)

    if league is None:
        raise HTTPException(status_code=404, detail="League not found")
    return league


@app.get("/v0/leagues/", response_model=list[schemas.League], tags=["Membership"])
def read_leagues(skip: int=0,
                 limit: int = 100,
                 minimum_last_changed_date: date=None,
                 league_name: str= None,
                 db: Session = Depends(get_db)):
    leagues = crud.get_leagues(db,
                               skip=skip,
                               limit=limit,
                               min_last_changed_date=minimum_last_changed_date,
                               league_name=league_name)
    return leagues

@app.get("/v0/teams/", response_model=list[schemas.Team], tags=["Membership"])
def read_teams(skip: int = 0, 
               limit: int = 100, 
               minimum_last_changed_date: date = None, 
               team_name: str = None, 
               league_id: int = None, 
               db: Session = Depends(get_db)):
    teams = crud.get_teams(db, 
                skip=skip, 
                limit=limit, 
                min_last_changed_date=minimum_last_changed_date, 
                team_name=team_name,
                league_id=league_id)
    return teams


@app.get("/v0/counts/", response_model=schemas.Counts, tags = ["analytics"])
def get_count(db: Session = Depends(get_db)):
    counts = schemas.Counts(
        league_count=crud.get_league_count(db),
        team_count=crud.get_team_count(db),
        player_count=crud.get_player_count(db))
    return counts



