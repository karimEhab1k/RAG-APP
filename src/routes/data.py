from fastapi import FastAPI , APIRouter , Depends , UploadFile , status , Request
from fastapi.responses import JSONResponse
from helpers.config import getSettings , settings
import os
import aiofiles
from models import ResponseSignal
from controllers import DataController, ProjectController , ProcessController
from schemas.data import ProcessRequest
import logging
from models.ProjectModel import ProjectModel
from models.chunk_model import ChunkModel
from models.db_schemas import DataChunk
from bson.objectid import ObjectId

logger = logging.getLogger("uvicorn.error")


data_router = APIRouter(
    prefix = "/api/v1/data",
    tags = [ 'data']
)

datacontroller = DataController()
@data_router.post("/upload")
async def upload_file(request: Request , project_id:str , file:UploadFile, app_settings:settings = Depends(getSettings)):
    
    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )
    project = await project_model.get_project_or_create_one(project_id = project_id)
    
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
                "file_id":file_id,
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


@data_router.post("/process/{project_id}")
async def process_endpoint(request:Request , project_id: str , process_request:ProcessRequest):
    processcontroller = ProcessController(project_id)


    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    project_model = await ProjectModel.create_instance(
        db_client= request.app.db_client
    )
    project = await project_model.get_project_or_create_one(project_id = project_id)
 


    docs = processcontroller.get_file_content(file_id)
    file_chunks = processcontroller.process_file_content(file_docs = docs , file_id = file_id , chunk_size = chunk_size , overlap_size = overlap_size)

    if len(file_chunks) == 0 or file_chunks is None:
        return JSONResponse(
            status_code = status.HTTP_400_BAD_REQUEST,
            content = {
                "signal": ResponseSignal.PROCESSING_FAILED.value,
            }
        )
    file_chunks_records = [
        DataChunk(
                chunk_text= chunk.page_content,
                chunk_metadata= chunk.metadata,
                chunk_order = i+1,
                chunk_project_id = project.id,
        )
        for i,chunk in enumerate(file_chunks)
        ]
    Chunk_model = await ChunkModel.create_instance(
        db_client = request.app.db_client
    )
    if do_reset == 1:
        _ = await Chunk_model.delete_chunks_by_project_id(
            project_id=project.id
        )


    no_records = await Chunk_model.insert_many_chunks(chunks=file_chunks_records)
    return JSONResponse(
        content={
            "signal":ResponseSignal.PROCESSING_SUCCESS.value,
            "inserted_chunks":no_records
        }
    )
