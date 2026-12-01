from fastapi import FastAPI , APIRouter , Depends , UploadFile , status
from fastapi.responses import JSONResponse
from helpers.config import getSettings , settings
import os
import aiofiles
from models import ResponseSignal
from controllers import DataController, ProjectController
import logging

logger = logging.getLogger("uvicorn.error")


data_router = APIRouter(
    prefix = "/api/v1/data",
    tags = [ 'data']
)

datacontroller = DataController()
@data_router.post("/upload")
async def upload_file(project_id:str , file:UploadFile, app_settings:settings = Depends(getSettings)):
    #validate the file properties
    is_valid , Signal_message = datacontroller.validate_uploaded_file(file = file)

    if not is_valid:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {"signal":Signal_message}
        )

    project_dir_path = ProjectController().get_project_path(project_id = project_id)
    file_path , file_id = datacontroller.generate_unique_filepath(original_file_name = file.filename , project_id = project_id)

    try:

        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_CHUNK_SIZE):
                await f.write(chunk)
        return JSONResponse(
            content = {
                "signal": ResponseSignal.UPLOAD_SUCCESS.value,
                "file_id":file_id
            }
        )
    except Exception as e:
        logger.error(f"Error happend while uploading the file :{e}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "signal": ResponseSignal.FILE_UPLOAD_FAILED.value
            }
        )
