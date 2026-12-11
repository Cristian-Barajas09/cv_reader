from abc import ABC, abstractmethod

import anyio


class FileManager(ABC):

    @abstractmethod
    async def upload_file(self, path: str, content: bytes):
        pass

class LocalFileManager(FileManager):

    async def upload_file(self, path: str, content: bytes):
        async with await anyio.open_file(path, "wb") as local_file:
            await local_file.write(content)


class Logger:
    """logger"""

    def log(self, *content: str):
        with open("./app.log", "w") as file:
            file.write(" ".join(content))
