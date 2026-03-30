from fastapi import APIRouter, File, UploadFile, Form
from app.models.schemas import (
    CompareRequest,
    MinDistanceRequest,
    CompareResult,
    MinDistanceResult,
    WarpingPoint,
)
from app.services.ingest import series_to_df, csv_to_df
from dtw.sediment_dtw import SedimentDTW
import asyncio

router = APIRouter(prefix="/compare", tags=["Compare"])


# TODO: Move this function elsewhere - utils?
def build_warping_points(best_path, df_data, df_target) -> list[WarpingPoint]:
    return [
        WarpingPoint(
            i=i,
            j=j,
            depth_a=float(df_data.iloc[i, 0]),
            depth_b=float(df_target.iloc[j, 0]),
        )
        for i, j in best_path
    ]


# TODO: Remove this function in production
@router.get("/test")
async def test():
    return {"test": "OK"}


@router.post("/simple", response_model=CompareResult)
async def simple_compare(req: CompareRequest):
    df_target = series_to_df(req.target.depth_m, req.target.values)
    df_data = series_to_df(req.data.depth_m, req.data.values)

    dtw_obj = SedimentDTW(
        df_target,
        df_data,
        normalize=req.normalize,
        smooth=req.smooth,
        window_size=req.window_size,
        polynomial=req.polynomial,
    )
    distance = dtw_obj.simple_distance()
    return CompareResult(distance=distance)


@router.post("/min-distance", response_model=MinDistanceResult)
async def min_distance(req: MinDistanceRequest):
    df_target = series_to_df(req.target.depth_m, req.target.values)
    df_data = series_to_df(req.data.depth_m, req.data.values)

    dtw_obj = SedimentDTW(
        df_target,
        df_data,
        normalize=req.normalize,
        smooth=req.smooth,
        window_size=req.window_size,
        polynomial=req.polynomial,
    )

    distance, best_time, min_distances = await asyncio.to_thread(
        dtw_obj.find_min_distance,
        req.start_time,
        req.end_time,
        req.time_step_size,
        req.warp_path,
    )

    warping_path = None
    if req.warp_path and hasattr(dtw_obj, "best_path"):
        warping_path = build_warping_points(dtw_obj.best_path, df_data, df_target)

    return MinDistanceResult(
        distance=distance,
        best_time=float(best_time),
        min_distances={str(k): v for k, v in min_distances.items()},
        warping_path=warping_path,
    )


@router.post("/upload", response_model=MinDistanceResult)
async def upload_data(
    file_target: UploadFile = File(...),
    file_data: UploadFile = File(...),
    start_time: float = Form(...),
    end_time: float = Form(...),
    time_step_size: float = Form(...),
    normalize: bool = Form(False),
    smooth: bool = Form(False),
    warp_path: bool = Form(True),
):
    df_target = await csv_to_df(file_target)
    df_data = await csv_to_df(file_data)

    dtw_obj = SedimentDTW(df_target, df_data, normalize=normalize, smooth=smooth)

    distance, best_time, min_distances = await asyncio.to_thread(
        dtw_obj.find_min_distance, start_time, end_time, time_step_size, warp_path
    )

    warping_path = None
    if warp_path and hasattr(dtw_obj, "best_path"):
        warping_path = build_warping_points(dtw_obj.best_path, df_data, df_target)

    return MinDistanceResult(
        distance=distance,
        best_time=float(best_time),
        min_distances={str(k): v for k, v in min_distances.items()},
        warping_path=warping_path,
    )
