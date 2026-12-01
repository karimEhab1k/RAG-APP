from fastapi import FastAPI , APIRouter , Depends
from helpers.config import getSettings


base_router = APIRouter(
        prefix = "/api/v1",
        tags = ['api/v1']
)



@base_router.get("/")
async def welcome(app_settings = Depends(getSettings)):
   # app_settings = getSettings()
    app_name = app_settings.APP_NAME
    app_version = app_settings.APP_VERSION
    return {
        "message":"Message From System Env",
        "APP_Name": app_name,
        "APP_Version":app_version
    }