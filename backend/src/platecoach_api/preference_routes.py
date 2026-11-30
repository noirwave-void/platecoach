from typing import Literal
from fastapi import Depends,HTTPException
from pydantic import BaseModel,ConfigDict
from .app import app,authenticated_identity


def preference_service():
    service=getattr(app.state,'preferences',None)
    if service is None:
        raise HTTPException(503,'Nutrition recommendations are not configured yet.')
    return service


class ChoiceFeedback(BaseModel):
    model_config=ConfigDict(extra='forbid')
    presentation_id:str
    outcome:Literal['prefer_a','prefer_b','reject_a','reject_b','neither','no_preference','skipped']


@app.get('/v1/preferences/model')
def model_status(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    return service.status(identity.subject)


@app.post('/v1/preferences/model')
def initialize_model(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    if not service.grant(identity.subject):
        raise HTTPException(403,'Consented experimental access required.')
    try:
        return service.initialize(identity.subject)
    except PermissionError:
        raise HTTPException(403,"Consented experimental access required.") from None


@app.delete('/v1/preferences/model')
def reset_model(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    return service.reset(identity.subject)


@app.post('/v1/preferences/feedback')
def feedback(body:ChoiceFeedback,identity=Depends(authenticated_identity),service=Depends(preference_service)):
    try:
        return service.feedback(identity.subject,body.presentation_id,body.outcome)
    except PermissionError as error:
        raise HTTPException(403,str(error)) from None
    except KeyError:
        raise HTTPException(404,'Presentation unavailable.') from None
    except ValueError as error:
        raise HTTPException(409,str(error)) from None


@app.get('/v1/preferences/evaluation')
def evaluation(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    return service.evaluation(identity.subject)

@app.delete('/v1/preferences/consent')
def withdraw(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    return service.withdraw(identity.subject)

@app.delete('/v1/preferences')
def delete_preferences(identity=Depends(authenticated_identity),service=Depends(preference_service)):
    return service.delete(identity.subject)
