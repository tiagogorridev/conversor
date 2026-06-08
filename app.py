from flask import Flask, request, send_file, render_template
from PIL import Image
import io
import zipfile
import os

app = Flask(__name__)

MAX_WIDTH = 150
MAX_HEIGHT = 120
MAX_SIZE_KB = 10
MAX_SIZE_BYTES = MAX_SIZE_KB * 1024


def convert_image(file_bytes: bytes, filename: str) -> tuple[bytes, str]:
    img = Image.open(io.BytesIO(file_bytes))
    img = img.convert("RGB")
    img = img.resize((MAX_WIDTH, MAX_HEIGHT), Image.LANCZOS)

    quality = 85
    while True:
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=quality, optimize=True)
        size = buffer.tell()
        if size <= MAX_SIZE_BYTES or quality <= 5:
            break
        quality -= 5

    buffer.seek(0)
    base = os.path.splitext(filename)[0]
    return buffer.read(), f"{base}.jpg"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/convert", methods=["POST"])
def convert():
    files = request.files.getlist("images")
    if not files:
        return {"error": "Nenhuma imagem enviada"}, 400

    results = []
    for f in files:
        data = f.read()
        converted, new_name = convert_image(data, f.filename)
        results.append((new_name, converted))

    if len(results) == 1:
        name, data = results[0]
        return send_file(
            io.BytesIO(data),
            mimetype="image/jpeg",
            as_attachment=True,
            download_name=name,
        )

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in results:
            zf.writestr(name, data)
    zip_buffer.seek(0)
    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name="imagens_convertidas.zip",
    )


if __name__ == "__main__":
    app.run(debug=True)
