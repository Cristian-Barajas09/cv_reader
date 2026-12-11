import os
from typing import Annotated
from uuid import UUID

import anyio
from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    File,
    Form,
    HTTPException,
    Path,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.responses import FileResponse
from markitdown import MarkItDown
from openai import OpenAI

from src.config import constants
from src.infrastructure.dependencies.ai_model import AIModel
from src.infrastructure.dependencies.helpers import (
    FileManager,
    LocalFileManager,
    Logger,
)
from src.infrastructure.dependencies.web_sockets import (
    ConnectionManager,
    get_connection_manager,
)
from src.presentation.schemas.cv_schemas import CvCheckResponse
from src.presentation.schemas.review_model_schema import ReviewModelSchema
from src.presentation.schemas.shared_schemas import DataResponse

app = FastAPI()
md = MarkItDown()
logger = Logger()


async def process_the_curriculumn_vitae(
    connection_manager: ConnectionManager,
    ai_model: AIModel,
    file_path: str,
    channel_id: UUID,
):
    markdown_result = md.convert(file_path).markdown

    response = ai_model.send_messages(
        [
            {
                "role": "system",
                "content": constants.PROMPT_SYSTEM_READ_CV,
            },
            {"role": "user", "content": markdown_result},
        ]
    )

    schema_response = DataResponse[ReviewModelSchema].model_validate_json(response)

    await connection_manager.send_to_channel(
        str(channel_id), schema_response.model_dump(mode="json")
    )


@app.post("/cv/check")
async def upload_the_curriculum_vitae(
    file: Annotated[UploadFile, File()],
    channel_id: Annotated[UUID, Form()],
    connection_manager: Annotated[ConnectionManager, Depends(get_connection_manager)],
    file_manager: Annotated[FileManager, Depends(LocalFileManager)],
    background_tasks: BackgroundTasks,
    ai_model: Annotated[AIModel, Depends()],
):
    """upload the curriculum vitae"""

    valid_formats = ("application/pdf",)

    if file.content_type not in valid_formats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"the passed file doesn'nt accept content please send valid format in {valid_formats}",
        )

    if not os.path.isdir(constants.UPLOAD_FILE_DIRECTORY):
        os.mkdir(constants.UPLOAD_FILE_DIRECTORY)

    local_path = f"{constants.UPLOAD_FILE_DIRECTORY}/{file.filename}"

    content = await file.read()
    await file_manager.upload_file(local_path, content)

    background_tasks.add_task(
        process_the_curriculumn_vitae,
        ai_model=ai_model,
        connection_manager=connection_manager,
        file_path=local_path,
        channel_id=channel_id,
    )

    return DataResponse[CvCheckResponse](
        data=CvCheckResponse(status="ok", channel_id=channel_id)
    )


@app.get("/{file_name}")
async def get_curriculumn_vitae(file_name: Annotated[str, Path()]):

    return FileResponse(
        f"{constants.UPLOAD_FILE_DIRECTORY}/{file_name}", media_type="application/pdf"
    )


@app.websocket("/ws/{channel}")
async def websocket_endpoint(
    websocket: WebSocket,
    channel: Annotated[UUID, Path()],
    connection_manager: Annotated[ConnectionManager, Depends(get_connection_manager)],
):
    await connection_manager.connect(str(channel), websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(str(channel), websocket)
