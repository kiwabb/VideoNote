from app.downloaders.bilibili_downloader import BilibiliDownloader
from app.downloaders.douyin_downloader import DouyinDownloader
from app.downloaders.kuaishou_downloader import KuaiShouDownloader
from app.downloaders.local_downloader import LocalDownloader
from app.downloaders.xiaohongshu_downloader import XiaohongshuDownloader
from app.downloaders.youtube_downloader import YoutubeDownloader

# 注意：这里存类而不是实例。下载器在 __init__ 里读取 Cookie，
# 如果 import 时就实例化成单例，用户在运行中更新的 Cookie 要重启进程才生效。
SUPPORT_PLATFORM_MAP = {
    'youtube': YoutubeDownloader,
    'bilibili': BilibiliDownloader,
    'tiktok': DouyinDownloader,
    'kuaishou': KuaiShouDownloader,
    'douyin': DouyinDownloader,
    'xiaohongshu': XiaohongshuDownloader,
    'local': LocalDownloader,
}
