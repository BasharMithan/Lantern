from pydantic import BaseModel, Field
from pathlib import Path


defaultModelsPath = Path(__file__).parent.parent / "models" 


class IngestionConfig(BaseModel):
    supportedFormats: set[str] = {".pdf", ".md"}
    chunkSize: int = Field(default=1000, gt=0)
    overlap: int = Field(default=150, ge=0)



class EmbeddingConfig(BaseModel):
    model: str = "all-MiniLM-L6-v2"
    batchSize: int = Field(32, gt=0)
