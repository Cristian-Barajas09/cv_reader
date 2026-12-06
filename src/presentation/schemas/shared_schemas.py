from pydantic import BaseModel


class DataResponse[T](BaseModel):
    """ Data generic resposne """

    data: T
