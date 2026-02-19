from pydantic import BaseModel


class TableResponse(BaseModel):
    id: str
    name: str
    capacity: int

    model_config = {"from_attributes": True}
