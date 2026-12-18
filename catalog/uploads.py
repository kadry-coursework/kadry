from io import BytesIO
from pathlib import Path
from uuid import uuid4

from django import forms
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

EXTENSIONS = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP"}
ACCEPT = "image/jpeg,image/png,image/webp"
FORMAT_ERROR = "Выберите корректный файл JPG, JPEG, PNG или WebP."


class Photo(forms.FileField):
    def __init__(self, **kwargs):
        kwargs.setdefault("widget", forms.FileInput(attrs={"accept": ACCEPT}))
        super().__init__(**kwargs)

    limit = 10 * 1024 * 1024
    size_label = "10 МБ"

    def clean(self, data, initial=None):
        if not data:
            if self.required and not initial:
                raise forms.ValidationError("Добавьте хотя бы одну фотографию.")
            return initial or None
        upload = super().clean(data)
        if Path(upload.name).suffix.lower() not in EXTENSIONS:
            raise forms.ValidationError(FORMAT_ERROR)
        if upload.size > self.limit:
            raise forms.ValidationError(f"Размер фотографии не должен превышать {self.size_label}.")
        try:
            with Image.open(upload, formats=["JPEG", "PNG", "WEBP"]) as image:
                if image.format != EXTENSIONS[Path(upload.name).suffix.lower()]:
                    raise forms.ValidationError(FORMAT_ERROR)
                if image.width * image.height > 20000000:
                    raise forms.ValidationError("Максимум 20 мегапикселей.")
                clean = ImageOps.exif_transpose(image).convert("RGB")
                clean.thumbnail((1600, 1600))
                output = BytesIO()
                clean.save(output, "JPEG", quality=88)
        except (ValueError, OSError, Image.DecompressionBombError):
            raise forms.ValidationError(FORMAT_ERROR)
        return ContentFile(output.getvalue(), name=f"{uuid4().hex}.jpg")


class Avatar(Photo):
    limit = 500 * 1024
    size_label = "500 КБ"


class Photos(forms.FileField):
    max_photos = 4

    class Picker(forms.ClearableFileInput):
        allow_multiple_selected = True

    widget = Picker(attrs={"accept": ACCEPT})

    def clean(self, data, initial=None):
        if self.required and not data:
            raise forms.ValidationError("Добавьте хотя бы одну фотографию.")
        if len(data or []) > self.max_photos:
            raise forms.ValidationError(f"Можно добавить до {self.max_photos} фотографий.")
        return [Photo().clean(item) for item in data or []]
