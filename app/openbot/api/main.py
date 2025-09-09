from fastapi import FastAPI
from api.model import Payload
from api.db import get_indicators
import io
from fastapi.responses import StreamingResponse
import uvicorn


app = FastAPI()


@app.post("/query")
async def get_query(payload: Payload):
    pl_dict = payload.model_dump()
    df = get_indicators(pl_dict["indicators"], when=pl_dict["when"]["value"])

    # Stream data --------------------------------------------------------------
    stream = io.BytesIO()
    df.to_csv(stream, index=False)  # type: ignore
    stream.seek(0)

    response = StreamingResponse(
        iter([stream.getvalue()]), media_type="text/csv"
    )
    response.headers["Content-Disposition"] = "attachment; filename=export.csv"

    return response


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
