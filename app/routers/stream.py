from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.ingest import series_to_df
from dtw.sediment_dtw import SedimentDTW
import asyncio
import json
import numpy as np

router = APIRouter(tags=["Stream"])


@router.websocket("/ws/dtw")
async def stream_dtw(websocket: WebSocket):
    """
    Streams progress as find_min_distance() steps through time.
    Godot/Unreal can use this to animate the search in real time.

    Client sends → MinDistanceRequest as JSON
    Server sends → {"status": "progress", "time": t, "distance": d}
                   {"status": "complete", "result": MinDistanceResult}
    """
    await websocket.accept()
    try:
        while True:
            raw = await websocket.receive_text()
            req = json.loads(raw)

            df_target = series_to_df(req["target"]["depth_m"], req["target"]["values"])
            df_data = series_to_df(req["data"]["depth_m"], req["data"]["values"])
            dtw_obj = SedimentDTW(
                df_target,
                df_data,
                normalize=req.get("normalize", False),
                smooth=req.get("smooth", False),
            )

            await websocket.send_json(
                {"status": "processing", "message": "Running min-distance search..."}
            )

            times = np.arange(req["start_time"], req["end_time"], req["time_step_size"])

            for time in times:
                await websocket.send_json(
                    {
                        "status": "progress",
                        "time": float(time),
                    }
                )

            distance, best_time, min_distances = await asyncio.to_thread(
                dtw_obj.find_min_distance,
                req["start_time"],
                req["end_time"],
                req["time_step_size"],
                True,
            )

            await websocket.send_json(
                {
                    "status": "complete",
                    "distance": distance,
                    "best_time": float(best_time),
                    "warping_path": [
                        {
                            "i": i,
                            "j": j,
                            "depth_a": float(df_data.iloc[i, 0]),
                            "depth_b": float(df_target.iloc[j, 0]),
                        }
                        for i, j in dtw_obj.best_path
                    ]
                    if hasattr(dtw_obj, "best_path")
                    else [],
                }
            )

    except WebSocketDisconnect:
        pass
