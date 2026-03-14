from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
import io
from typing import Optional

app = FastAPI(title="Image Resizer")

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def root():
    with open("static/index.html") as f:
        return f.read()


@app.post("/resize")
async def resize_image(
    file: UploadFile = File(...),
    width: Optional[int] = Form(None),
    height: Optional[int] = Form(None),
):
    if not width and not height:
        return Response(content="Provide at least width or height.", status_code=400)

    image = Image.open(io.BytesIO(await file.read()))
    original_width, original_height = image.size

    if width and height:
        new_size = (width, height)
    elif width:
        ratio = width / original_width
        new_size = (width, round(original_height * ratio))
    else:
        ratio = height / original_height
        new_size = (round(original_width * ratio), height)

    resized = image.resize(new_size, Image.LANCZOS)

    output = io.BytesIO()
    fmt = image.format or "PNG"
    resized.save(output, format=fmt)
    output.seek(0)

    media_type = f"image/{fmt.lower()}"
    filename = f"resized_{file.filename}"
    return Response(
        content=output.read(),
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
