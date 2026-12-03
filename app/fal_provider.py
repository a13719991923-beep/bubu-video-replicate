import os
import fal_client


def submit_image_to_video(image_url: str, prompt: str):
    endpoint = os.getenv(
        "FAL_IMAGE_TO_VIDEO_ENDPOINT",
        "fal-ai/ltx-video/image-to-video"
    )

    key = os.getenv("FAL_KEY")

    if not key:
        raise RuntimeError("服务器尚未配置 FAL_KEY")

    os.environ["FAL_KEY"] = key

    return fal_client.submit(
        endpoint,
        arguments={
            "image_url": image_url,
            "prompt": prompt
        }
    )


def get_status(request_id: str):
    endpoint = os.getenv(
        "FAL_IMAGE_TO_VIDEO_ENDPOINT",
        "fal-ai/ltx-video/image-to-video"
    )

    return fal_client.status(
        endpoint,
        request_id,
        with_logs=True
    )


def get_result(request_id: str):
    endpoint = os.getenv(
        "FAL_IMAGE_TO_VIDEO_ENDPOINT",
        "fal-ai/ltx-video/image-to-video"
    )

    return fal_client.result(
        endpoint,
        request_id
    )
