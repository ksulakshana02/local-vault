import os
import datetime
from fastapi import FastAPI, UploadFile, File, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import socket
import qrcode
import io

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html",{"request": request})

@app.post("/upload_video")
async def upload_video(file: UploadFile = File(...)):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    ext = os.path.splitext(file.filename)[1]
    newname = f"video_{timestamp}{ext}"
    path = os.path.join(UPLOAD_FOLDER, newname)
    with open(path,"wb") as buffer:
        content = await file.read()
        buffer.write(content)
    return {"status": "ok", "file": newname}

@app.post("/upload_text")
async def upload_text(text: str = Form(...)):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    newname = f"note_{timestamp}.txt"
    path = os.path.join(UPLOAD_FOLDER, newname)
    with open(path, "w") as buffer:
        buffer.write(f"[{datetime.datetime.now().isoformat()}] {text}")
    return {"status": "ok", "file": newname}


@app.get("/api/files")
async def get_files():
    files = []
    all_files = os.listdir(UPLOAD_FOLDER)
    all_files.sort(reverse=True)
    for filename in all_files:
        path = os.path.join(UPLOAD_FOLDER, filename)
        if not os.path.isfile(path):
            continue
        stat = os.stat(path)
        size = stat.st_size
        url = f"/uploads/{filename}"
        if filename.startswith("video_"):
            ftype = "video"
            preview = None
        elif filename.startswith("note_"):
            ftype = "text"
            try:
                with open(path, "r", encoding="utf-8") as f:
                    cont = f.read()
                    preview = (cont[:200] + "...") if len(cont) > 200 else cont
            except:
                preview = "Error loading preview"
        else:
            continue
        files.append({
            "name": filename,
            "size": size,
            "url": url,
            "type": ftype,
            "preview": preview if ftype == "text" else None
        })
    return files

@app.get("/text/{filename}")
async def get_text(filename: str):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(path) or not filename.endswith(".txt"):
        raise HTTPException(404, "Not found or not text")
    with open(path, "r", encoding="utf-8") as f:
        return {"content": f.read()}

@app.delete("/delete/{filename}")
async def delete_file(filename: str):
    path = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(path):
        raise HTTPException(404, "Not found")
    os.remove(path)
    return {"status": "deleted"}


@app.get("/uploads/{filename:path}")
async def uploaded_file(filename: str):
    return FileResponse(os.path.join(UPLOAD_FOLDER, filename))


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

@app.get("/qr.png")
async def qr_code():
    ip = get_local_ip()
    url = f"http://{ip}:8000"
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f0", back_color="#000")
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    return StreamingResponse(img_byte_arr, media_type="image/png", headers={"Cache-Control": "no-cache"})

@app.get("/api/ip")
async def get_ip():
    return {"ip": get_local_ip(), "url": f"http://{get_local_ip()}:8000"}