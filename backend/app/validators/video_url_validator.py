from pydantic import AnyUrl, validator, BaseModel, field_validator
import re
from urllib.parse import urlparse

SUPPORTED_PLATFORMS = {
    "bilibili": r"(https?://)?(www\.)?bilibili\.com/video/[a-zA-Z0-9]+",
    "youtube": r"(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[\w\-]+",
}

# 按域名匹配（含子域），不能用「URL 里包含子串」判断——
# 否则 https://attacker.com/?x=douyin 也会被放行
PLATFORM_DOMAINS = {
    "douyin": ("douyin.com", "iesdouyin.com"),
    "kuaishou": ("kuaishou.com", "gifshow.com", "chenzhongtech.com"),
    "xiaohongshu": ("xiaohongshu.com", "xhslink.com"),
}


def _host_matches(host: str, domains: tuple) -> bool:
    host = (host or "").lower()
    return any(host == d or host.endswith("." + d) for d in domains)


def is_supported_video_url(url: str) -> bool:
    parsed = urlparse(url)

    # 检查是否为Bilibili的短链接
    if parsed.netloc == "b23.tv":
        return True
    # 小红书短链
    if parsed.netloc.endswith("xhslink.com"):
        return True

    for pattern in SUPPORTED_PLATFORMS.values():
        if re.match(pattern, url):
            return True

    host = parsed.hostname or ""
    for domains in PLATFORM_DOMAINS.values():
        if _host_matches(host, domains):
            return True

    # 兜底：检查用户自定义的平台
    try:
        from app.services.custom_platform_manager import match_custom_platform
        if match_custom_platform(url):
            return True
    except Exception:
        pass

    return False


class VideoRequest(BaseModel):
    url: AnyUrl
    platform: str

    @field_validator("url")
    def validate_video_url(cls, v):
        if not is_supported_video_url(str(v)):
            raise ValueError("暂不支持该视频平台或链接格式无效")
        return v
