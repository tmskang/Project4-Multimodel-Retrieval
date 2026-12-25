"""Run with python Web/app.py from the Project 4 directory."""

import sys
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps
from pydantic import BaseModel, Field

WEB = Path(__file__).resolve().parent
if not __package__:
    sys.path.insert(0, str(WEB.parent))

from Web import gallery
from Web.retrieval import Retrieval


@asynccontextmanager
async def lifespan(app):
    app.state.search = Retrieval()
    yield


app = FastAPI(title="图寻 · 图文检索", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=WEB / "static"), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "templates" / "index.html")


@app.get("/api/gallery")
def list_gallery(request: Request):
    return request.app.state.search.items()


@app.get("/api/gallery/{row_id}/image")
def photo(row_id: int, request: Request):
    rows = request.app.state.search.records
    if not 1 <= row_id <= len(rows):
        raise HTTPException(404, "找不到这张图片。")
    return FileResponse(gallery.image_path(rows[row_id - 1]))


def read_image(upload):
    limit = 15 * 1024 * 1024
    data = upload.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "图片大小请控制在 15 MB 以内。")
    extensions = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
    try:
        with Image.open(BytesIO(data), formats=list(extensions)) as image:
            width, height = image.size
            if width * height > 25_000_000 or max(width, height) > 50 * min(width, height):
                raise HTTPException(400, "图片分辨率或长宽比过大，请缩小后重试。")
            image.load()
            # Respect camera orientation before applying P4's resize and crop.
            if image.getexif().get(274, 1) != 1:
                buffer = BytesIO()
                ImageOps.exif_transpose(image).convert("RGB").save(buffer, "PNG")
                return buffer.getvalue(), ".png"
            return data, extensions[image.format]
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise HTTPException(400, "无法读取图片，请选择有效的 JPG、PNG 或 WebP 文件。") from error


class TextQuery(BaseModel):
    query: str = Field(max_length=1000)


def checked_text(value):
    text = value.strip()
    if not text or len(text) > 1000:
        raise HTTPException(400, "请输入 1 到 1000 个字符的描述。")
    return text


@app.post("/api/search/text")
def text_to_image(body: TextQuery, request: Request):
    return request.app.state.search.text_to_image(checked_text(body.query))


@app.post("/api/search/image")
def image_to_text(request: Request, image: UploadFile = File(...)):
    data, _ = read_image(image)
    return request.app.state.search.image_to_text(data)


@app.post("/api/gallery")
def add_pair(request: Request, image: UploadFile = File(...), text: str = Form(...)):
    description = checked_text(text)
    data, extension = read_image(image)
    return request.app.state.search.add(data, extension, description)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
