
import os
import json
import uuid
import base64
import binascii
import logging

from io import BytesIO

import boto3

from PIL import (
    Image,
    ImageDraw,
    ImageOps,
    UnidentifiedImageError
)

logger = logging.getLogger()
logger.setLevel(logging.INFO)

from botocore.config import Config

s3 = boto3.client(
    "s3",
    region_name="ap-south-1",
    endpoint_url="https://s3.ap-south-1.amazonaws.com",
    config=Config(signature_version="s3v4")
)

BUCKET_NAME = os.environ["BUCKET_NAME"]

MAX_IMAGE_SIZE = 3_500_000
OUTPUT_SIZE = 512

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


def make_response(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


def process_image(image_bytes):

    with Image.open(BytesIO(image_bytes)) as original:

        if original.format not in ALLOWED_FORMATS:
            raise ValueError("Only JPEG, PNG and WebP are supported")

        if getattr(original, "is_animated", False):
            raise ValueError("Animated images are not supported")

        original = ImageOps.exif_transpose(original)
        original.load()

        # Convert to RGBA
        image = original.convert("RGBA")

        width, height = image.size

        # Center crop into a square
        crop_size = min(width, height)

        left = (width - crop_size) // 2
        top = (height - crop_size) // 2

        image = image.crop((
            left,
            top,
            left + crop_size,
            top + crop_size
        ))

        # Resize
        image = image.resize(
            (OUTPUT_SIZE, OUTPUT_SIZE),
            Image.Resampling.LANCZOS
        )

        # Create circular mask
        mask = Image.new(
            "L",
            (OUTPUT_SIZE, OUTPUT_SIZE),
            0
        )

        draw = ImageDraw.Draw(mask)

        draw.ellipse(
            (0, 0, OUTPUT_SIZE - 1, OUTPUT_SIZE - 1),
            fill=255
        )

        image.putalpha(mask)

        # Export as transparent PNG
        output = BytesIO()

        image.save(
            output,
            format="PNG",
            optimize=True
        )

        output.seek(0)

        return output


def lambda_handler(event, context):

    try:

        body = event.get("body")

        if not body:
            return make_response(400, {
                "success": False,
                "message": "Request body is missing"
            })

        if event.get("isBase64Encoded"):
            body = base64.b64decode(body)

        if isinstance(body, bytes):
            body = body.decode("utf-8")

        data = json.loads(body)

        image_data = data.get("image")

        if not image_data:
            return make_response(400, {
                "success": False,
                "message": "Image is required"
            })

        if image_data.startswith("data:"):
            image_data = image_data.split(",", 1)[1]

        # Decode Base64
        image_bytes = base64.b64decode(
            image_data,
            validate=True
        )

        if len(image_bytes) > MAX_IMAGE_SIZE:
            return make_response(413, {
                "success": False,
                "message": "Maximum image size is 3.5 MB"
            })

        # Process image
        output = process_image(image_bytes)

        # Generate unique filename
        image_key = f"processed/{uuid.uuid4()}.png"

        # Upload final PNG to S3
        s3.upload_fileobj(
            output,
            BUCKET_NAME,
            image_key,
            ExtraArgs={
                "ContentType": "image/png"
            }
        )

        # Generate temporary access URL
        image_url = s3.generate_presigned_url(
            "get_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": image_key
            },
            ExpiresIn=3600
        )

        logger.info("Image saved: %s", image_key)

        return make_response(200, {
            "success": True,
            "message": "Image processed successfully",
            "imageUrl": image_url,
            "key": image_key,
            "contentType": "image/png",
            "width": OUTPUT_SIZE,
            "height": OUTPUT_SIZE
        })

    except (
        ValueError,
        binascii.Error,
        UnidentifiedImageError
    ) as error:

        logger.warning("Invalid image: %s", error)

        return make_response(400, {
            "success": False,
            "message": str(error)
        })

    except Exception:

        logger.exception("Image processing failed")

        return make_response(500, {
            "success": False,
            "message": "Internal server error"
        })
