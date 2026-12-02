from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints

Code = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9-]{2,22}$")]
Pressure = Annotated[float, Field(ge=1, le=9, allow_inf_nan=False)]
Tilt = Annotated[float, Field(ge=-8, le=8, allow_inf_nan=False)]
Offset = Annotated[float, Field(ge=-20, le=20, allow_inf_nan=False)]


class PrintEntry(BaseModel):
    template_code: Code
    pressure: Pressure
    tilt: Tilt


class RecutEntry(BaseModel):
    pressure: Pressure | None = None
    tilt: Tilt | None = None


class Supply(BaseModel):
    roll_code: Code


class FaceCheck(BaseModel):
    residual_x: Offset
    residual_y: Offset


class Historical(BaseModel):
    sample: Code
    span_mm: Annotated[int, Field(ge=140, le=330)]
    curvature: Annotated[float, Field(ge=0.1, le=5, allow_inf_nan=False)]
    pressure: Pressure
    tilt: Tilt
    drift_x: Offset
    drift_y: Offset
