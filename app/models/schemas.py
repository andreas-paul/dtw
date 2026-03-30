from pydantic import BaseModel
from typing import Optional

class CoreSeries(BaseModel):
    name:    str
    depth_m: list[float]
    values:  list[float]

class CompareRequest(BaseModel):
    target:      CoreSeries
    data:        CoreSeries
    normalize:   bool = False
    smooth:      bool = False
    window_size: int  = 11
    polynomial:  int  = 3

class MinDistanceRequest(CompareRequest):
    start_time:     float
    end_time:       float
    time_step_size: float
    warp_path:      bool = True

class WarpingPoint(BaseModel):
    i:       int
    j:       int
    depth_a: float
    depth_b: float

class CompareResult(BaseModel):
    distance:     float
    warping_path: Optional[list[WarpingPoint]] = None

class MinDistanceResult(BaseModel):
    distance:          float
    best_time:         float
    min_distances:     dict[str, float]   # time_step → distance map
    warping_path:      Optional[list[WarpingPoint]] = None