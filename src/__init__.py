from typing import Annotated, TypeVar

import anyio
from fastapi import (
    BackgroundTasks,
    FastAPI,
    File,
    HTTPException,
    Path,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from markitdown import MarkItDown
from openai import OpenAI
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.presentation.schemas.review_model_schema import ReviewModelSchema


class AppSettings(BaseSettings):
    """application base settings"""

    model_base_url: str
    model_name: str

    model_config = SettingsConfigDict(env_file=".env")


settings = AppSettings() # type: ignore
app = FastAPI()
md = MarkItDown()
client = OpenAI(base_url=settings.model_base_url, api_key='api_key_simulada')

T = TypeVar("T")

class DataResponse[T](BaseModel):
    """ Data generic resposne """

    data: T

async def process_the_curriculumn_vitae(file_path: str):
    markdown_result = md.convert(file_path).markdown

    response = client.chat.completions.create(
        model=settings.model_name,
        timeout=10,
        response_format={'type': 'json_object'},
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": """
                Eres un revisor de curriculumn vitae
                tu tarea sera revisar el contenido de los curriculumn que nos pasen en formato
                markdown deberas decir la ciudad, informacion personal, educacion y historial laboral.

                formato esperado:
                    ```json
                    {
	  "data": {
		  "name": "Cristian Barajas",
		  "phone": "+58 4247239504",
		  "email": "cristian.barajasdev@gmail.com",
		  "educations" : [
			  {
				  "from_date": "2026-03-05",
				  "to_date": "2026-12-01",
				  "title": "Tecnologo"
			  },
			/* ... */
		  ],
		  "jobs" : [
			  {
				  "from_date": "2026-03-05",
				  "to_date": "2026-12-01",
				  "title": "Tecnologo"
			  },
			/* ... */
		  ],
	  }
                    }
                    ```
                """,
            },
            {
                "role": "user",
                "content": markdown_result
            }
        ],
    )

    schema_response = DataResponse[ReviewModelSchema].model_validate_json(response.choices[0].message.content or "")

    print(schema_response)


@app.post("/")
async def upload_the_curriculum_vitae(
    file: Annotated[UploadFile, File()], background_tasks: BackgroundTasks
):
    """upload the curriculum vitae"""

    valid_formats = ("application/pdf",)

    if file.content_type not in valid_formats:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"the passed file doesn'nt accept content please send valid format in {valid_formats}",
        )

    local_path = f"./media/{file.filename}"

    async with await anyio.open_file(local_path, "wb") as local_file:
        content = await file.read()

        await local_file.write(content)

    background_tasks.add_task(process_the_curriculumn_vitae, file_path=local_path)

    return {"status": "ok"}


@app.get("/{file_name}")
async def get_curriculumn_vitae(file_name: Annotated[str, Path()]):

    return FileResponse(f"./media/{file_name}", media_type="application/pdf")
