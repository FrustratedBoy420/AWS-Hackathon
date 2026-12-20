"""Optional local recipe artwork. Retain only a display copy and a thumbnail."""
from __future__ import annotations

import asyncio
from io import BytesIO

from fastapi import APIRouter, HTTPException, Request, Response
from PIL import Image, ImageOps

from server.store import Store

MAX_BYTES = 8 * 1024 * 1024
MAX_PIXELS = 24_000_000


def prepare(raw: bytes) -> tuple[bytes, bytes]:
    def jpeg(image: Image.Image, width: int, height: int) -> bytes:
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
        stream = BytesIO()
        image.save(stream, format="JPEG", quality=87)
        return stream.getvalue()

    try:
        with Image.open(BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > MAX_PIXELS or getattr(source, "is_animated", False):
                raise ValueError("Unsupported dimensions or animation")
            # Apply orientation once. Discard all original metadata, including location.
            image = ImageOps.exif_transpose(source).convert("RGB")
            image.info.clear()
            return jpeg(image, 1920, 1920), jpeg(image, 320, 320)
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise HTTPException(422, "Invalid cover image") from exc


def routes(store: Store) -> APIRouter:
    router = APIRouter(prefix="/api/sessions/{sid}/cover")
    slot = asyncio.Semaphore(1)

    @router.get("")
    def read(sid: str, thumbnail: bool = False) -> Response:
        photo = store.cover(sid, thumbnail)
        if not photo:
            raise HTTPException(404, "No cover image")
        return Response(photo, media_type="image/jpeg", headers={
            "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
        })

    @router.put("", status_code=204)
    async def replace(sid: str, request: Request) -> Response:
        if request.headers.get("content-type") not in {"image/jpeg", "image/png", "image/webp"}:
            raise HTTPException(415, "Choose a JPEG, PNG or WebP image")
        async with slot:
            raw = bytearray()
            async for part in request.stream():
                if len(raw) + len(part) > MAX_BYTES:
                    raise HTTPException(413, "Maximum file size is 8 MiB")
                raw.extend(part)
            copies = await asyncio.to_thread(prepare, bytes(raw))
            if not await asyncio.to_thread(store.set_cover, sid, copies):
                raise HTTPException(409, "Save the recipe before adding a cover")
        return Response(status_code=204)

    @router.delete("", status_code=204)
    def remove(sid: str) -> Response:
        store.clear_cover(sid)
        return Response(status_code=204)

    return router
