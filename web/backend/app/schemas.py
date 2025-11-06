from pydantic import BaseModel
from typing import Dict, List, Optional, Any

class DatasetInfo(BaseModel):
    id: str
    name: str
    shape: tuple
    features: List[str]
    target_column: Optional[str] = None
    task_type: Optional[str] = None
    preview: List[Dict]

class TrainRequest(BaseModel):
    dataset_id: str
    features: List[str]
    label: str
    split_ratios: Dict[str, float]
    algorithm: str
    hyperparams: Dict[str, Any]
    random_seed: int = 42
    shuffle: bool = True

class TrainResponse(BaseModel):
    training_id: str
    status: str
    message: str
    metrics: Optional[Dict] = None
    visualization_data: Optional[Dict] = None

class TrainingStatus(BaseModel):
    training_id: str
    status: str
    progress: float
    message: str
    logs: List[str]
    metrics: Optional[Dict] = None
    visualization_data: Optional[Dict] = None
