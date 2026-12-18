from io import BytesIO
from uuid import uuid4

from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_safe
from PIL import Image

from .models import MediaFile


class DatabaseStorage(Storage):
    def _save(self, name, content):
        content.seek(0)
        data = content.read()
        with Image.open(BytesIO(data), formats=["JPEG", "PNG", "WEBP", "GIF"]) as image:
            mime = Image.MIME[image.format]
            image.verify()
        key = f"{uuid4().hex}.{mime.split('/')[-1]}"
        MediaFile.objects.create(name=key, data=data, mime=mime)
        return key

    def _open(self, name, mode="rb"):
        return ContentFile(bytes(MediaFile.objects.get(pk=name).data), name=name)

    def exists(self, name):
        return MediaFile.objects.filter(pk=name).exists()

    def delete(self, name):
        MediaFile.objects.filter(pk=name).delete()

    def size(self, name):
        return self._open(name).size

    def url(self, name):
        return reverse("stored_image", args=[name])


@require_safe
def stored_image(request, name):
    item = get_object_or_404(MediaFile, pk=name)
    return HttpResponse(bytes(item.data), content_type=item.mime,
                        headers={"Cache-Control": "public, max-age=3600"})
