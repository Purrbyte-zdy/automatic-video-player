from loguru import logger

from core.parser import VideoTypes


def play(video_type: VideoTypes, force_mode: bool = False) -> bool:
    if video_type not in {VideoTypes.NEWS, VideoTypes.UNKNOWN}:
        logger.warning("Only CCTV news playback is supported by this MVP.")
        return False
    from core.service.playback import PlaybackService

    result = PlaybackService().play_news()
    return result.success
