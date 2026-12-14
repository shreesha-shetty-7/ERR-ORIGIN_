import io
from PIL import Image, ImageOps
from PIL.ExifTags import TAGS, GPSTAGS

def _to_degrees(value):
    d, m, s = [float(v) for v in value]
    return round(d + (m / 60.0) + (s / 3600.0), 6)

def inspect_and_scrub_image(file_bytes: bytes, filename: str):
    img = Image.open(io.BytesIO(file_bytes))
    exif = img.getexif()
    leaks = {}

    for tag_id, value in exif.items():
        tag_name = TAGS.get(tag_id, str(tag_id))
        if tag_name in ("Make", "Model", "Software", "DateTime", "DateTimeOriginal"):
            leaks[tag_name] = str(value)

    gps_ifd = exif.get_ifd(0x8825)
    if gps_ifd:
        gps_data = {GPSTAGS.get(k, k): v for k, v in gps_ifd.items()}
        if "GPSLatitude" in gps_data and "GPSLongitude" in gps_data:
            lat = _to_degrees(gps_data["GPSLatitude"])
            lon = _to_degrees(gps_data["GPSLongitude"])
            if gps_data.get("GPSLatitudeRef") == "S":
                lat = -lat
            if gps_data.get("GPSLongitudeRef") == "W":
                lon = -lon
            leaks["GPS Location"] = f"{lat}, {lon}"

    fixed_img = ImageOps.exif_transpose(img)
    clean_img = Image.new(fixed_img.mode, fixed_img.size)
    clean_img.putdata(list(fixed_img.getdata()))

    out = io.BytesIO()
    fmt = "PNG" if filename.lower().endswith(".png") else "JPEG"
    if fmt == "JPEG" and clean_img.mode in ("RGBA", "P"):
        clean_img = clean_img.convert("RGB")
    clean_img.save(out, format=fmt)

    risk = "HIGH" if "GPS Location" in leaks else ("MEDIUM" if leaks else "SAFE")
    return leaks, risk, out.getvalue()