import subprocess
from pathlib import Path


def detect_scenes(video_path: Path):
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-i",
        str(video_path),
        "-filter:v",
        "select='gt(scene,0.30)',showinfo",
        "-f",
        "null",
        "-",
    ]

    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180
        )

        import re

        stamps = [
            float(x)
            for x in re.findall(
                r"pts_time:([0-9.]+)",
                p.stderr
            )
        ]

    except Exception:
        stamps = []

    cuts = [0.0] + sorted(set(stamps))
    scenes = []

    for i, start in enumerate(cuts):
        end = cuts[i + 1] if i + 1 < len(cuts) else None

        scenes.append({
            "index": i + 1,
            "start": round(start, 2),
            "end": round(end, 2) if end is not None else None,
            "description": "请根据参考视频画面补充本镜头动作、景别和运镜。",
            "prompt": "保持商品外观、颜色、结构与参考商品图一致；真实电商短视频质感。"
        })

    return scenes
