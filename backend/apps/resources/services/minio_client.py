"""MinIO 客户端封装。

设计目标：
- 配置以 DB 中的 MinioConfig 单例为主，缺失字段回退到 backend/.env 同名 MINIO_* 变量。
- 视频走前端直传：后端只签 PUT 预签名 URL；上传完成后由前端把 objectKey 回传给业务接口落库。
- 视频回放 URL "永不过期"：通过给 bucket 设公开只读策略 + 拼 anonymous GET URL 实现，避免预签名 GET 过期问题。
- 删除 Resource 时同步删 MinIO 对象（在 view / serializer 调用 delete_object）。

外部接口：
    get_minio_settings()        -> MinioSettings
    build_video_object_key()    -> str
    presign_video_put_url()     -> dict[str, Any]
    build_public_object_url()   -> str
    delete_object()             -> None
"""

from __future__ import annotations

import logging
import os
import uuid
from dataclasses import dataclass
from datetime import timedelta
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from minio import Minio


logger = logging.getLogger(__name__)


_VIDEO_OBJECT_PREFIX = 'videos'
_DEFAULT_REGION = 'us-east-1'
# 预签名 PUT URL 的有效期：固定为 S3 协议允许的最大值 7 天。
# 这个值只影响"上传窗口"（用户点选择文件到完成上传的时长），不影响视频播放。
# 视频回放走 bucket 公开只读策略 + 匿名 GET URL，本身没有签名也不会过期。
_PRESIGNED_PUT_TTL_SECONDS = 7 * 24 * 3600


class MinioConfigError(RuntimeError):
    """MinIO 配置不完整或不可用时抛出。"""


@dataclass(frozen=True)
class MinioSettings:
    endpoint: str
    access_key: str
    secret_key: str
    bucket_name: str
    secure: bool
    region: str
    public_base_url: str
    video_max_size_bytes: int
    is_active: bool


def _strip(value: object) -> str:
    return str(value).strip() if value is not None else ''


def _bool_from_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {'1', 'true', 'yes', 'on'}


def _int_from_env(name: str, default: int) -> int:
    raw = os.getenv(name, '').strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def get_minio_settings() -> MinioSettings:
    """读取 MinIO 配置：优先 DB MinioConfig 单例，缺失字段回退 .env。"""
    # 局部导入，避免迁移阶段 model 还没就绪时 import 失败。
    from apps.resources.models import MinioConfig

    try:
        cfg = MinioConfig.load()
    except Exception:  # 数据库未迁移或表不存在时容错
        logger.warning('MinioConfig 表不可用，全部回退 .env 配置')
        cfg = None

    endpoint = _strip(getattr(cfg, 'endpoint', '')) or _strip(os.getenv('MINIO_ENDPOINT', ''))
    access_key = _strip(getattr(cfg, 'access_key', '')) or _strip(os.getenv('MINIO_ACCESS_KEY', ''))
    secret_key = _strip(getattr(cfg, 'secret_key', '')) or _strip(os.getenv('MINIO_SECRET_KEY', ''))
    bucket_name = _strip(getattr(cfg, 'bucket_name', '')) or _strip(os.getenv('MINIO_BUCKET_NAME', ''))
    region = _strip(getattr(cfg, 'region', '')) or _strip(os.getenv('MINIO_REGION', '')) or _DEFAULT_REGION
    public_base_url = _strip(getattr(cfg, 'public_base_url', '')) or _strip(os.getenv('MINIO_PUBLIC_BASE_URL', ''))

    if cfg is not None:
        secure = bool(cfg.secure)
        is_active = bool(cfg.is_active)
        video_max_mb = int(cfg.video_max_size_mb or 0) or _int_from_env('MINIO_VIDEO_MAX_SIZE_MB', 1024)
    else:
        secure = _bool_from_env('MINIO_SECURE', False)
        is_active = _bool_from_env('MINIO_ENABLED', True)
        video_max_mb = _int_from_env('MINIO_VIDEO_MAX_SIZE_MB', 1024)

    return MinioSettings(
        endpoint=endpoint,
        access_key=access_key,
        secret_key=secret_key,
        bucket_name=bucket_name,
        secure=secure,
        region=region,
        public_base_url=public_base_url.rstrip('/'),
        video_max_size_bytes=max(1, video_max_mb) * 1024 * 1024,
        is_active=is_active,
    )


def _require_complete(settings: MinioSettings) -> None:
    missing = [
        name
        for name, value in (
            ('endpoint', settings.endpoint),
            ('access_key', settings.access_key),
            ('secret_key', settings.secret_key),
            ('bucket_name', settings.bucket_name),
        )
        if not value
    ]
    if missing:
        # 内部记录详细缺失字段便于排障；对外只透出温和提示，避免暴露存储实现细节。
        logger.error('视频上传配置不完整，缺少字段：%s', ', '.join(missing))
        raise MinioConfigError('视频上传服务暂不可用，请稍后重试')


def _build_client(settings: MinioSettings) -> 'Minio':
    from minio import Minio  # 局部导入，避免在尚未安装时影响 Django 启动

    return Minio(
        endpoint=settings.endpoint,
        access_key=settings.access_key,
        secret_key=settings.secret_key,
        secure=settings.secure,
        region=settings.region,
    )


def _ensure_bucket(client: 'Minio', settings: MinioSettings) -> None:
    """确保 bucket 存在并对匿名用户可读，以保证视频回放 URL "永不过期"。"""
    import json as _json

    from minio.error import S3Error

    bucket = settings.bucket_name
    try:
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket, location=settings.region)
    except S3Error as exc:  # pragma: no cover - 由实际 MinIO 状态驱动
        raise MinioConfigError(f'检查/创建 bucket {bucket} 失败：{exc}') from exc

    public_read_policy = {
        'Version': '2012-10-17',
        'Statement': [
            {
                'Effect': 'Allow',
                'Principal': {'AWS': ['*']},
                'Action': ['s3:GetObject'],
                'Resource': [f'arn:aws:s3:::{bucket}/*'],
            }
        ],
    }
    try:
        client.set_bucket_policy(bucket, _json.dumps(public_read_policy))
    except S3Error:  # pragma: no cover - 已设过策略时静默
        logger.debug('set_bucket_policy 已存在或被忽略，bucket=%s', bucket, exc_info=True)


def build_video_object_key(filename: str) -> str:
    """生成 videos/YYYY/MM/DD/<uuid>.<ext> 形式的对象键。

    保留原始扩展名（如 .mp4），不带空格、奇怪字符的 uuid 保证全局唯一。
    """
    from datetime import datetime

    name = (filename or '').strip().replace('\\', '/')
    ext = PurePosixPath(name).suffix.lower() if name else ''
    if not ext:
        ext = '.mp4'

    today = datetime.utcnow()
    return f'{_VIDEO_OBJECT_PREFIX}/{today:%Y/%m/%d}/{uuid.uuid4().hex}{ext}'


def build_public_object_url(object_key: str, settings: Optional[MinioSettings] = None) -> str:
    """根据配置拼出对象的对外可访问 URL（不带签名，不会过期）。"""
    if not object_key:
        return ''
    cfg = settings or get_minio_settings()
    if not cfg.bucket_name:
        return ''

    if cfg.public_base_url:
        return f'{cfg.public_base_url}/{object_key.lstrip("/")}'

    if not cfg.endpoint:
        return ''
    scheme = 'https' if cfg.secure else 'http'
    return f'{scheme}://{cfg.endpoint}/{cfg.bucket_name}/{object_key.lstrip("/")}'


def presign_video_put_url(
    *,
    filename: str,
    content_type: str,
    file_size: int,
) -> dict:
    """为视频上传签发一个 PUT 预签名 URL。

    会做的事：
    1. 校验配置完整 + 大小不超限
    2. 必要时创建 bucket 并设公开只读策略
    3. 生成 objectKey + 预签名 URL + 公共播放 URL

    返回 dict 字段：
        uploadUrl: 预签名 PUT URL（前端 axios.put 用）
        objectKey: 对象键（前端在创建资源接口里回传）
        publicUrl: 上传完成后视频的可播放 URL（不会过期）
        bucket: bucket 名称（仅作前端展示）
        expiresIn: URL 过期秒数
        maxSizeBytes: 视频大小上限（字节）
        headers: 前端 PUT 时需要带的请求头
    """
    settings = get_minio_settings()
    if not settings.is_active:
        raise MinioConfigError('视频上传暂不可用，请稍后再试或填写已有的视频链接。')
    _require_complete(settings)

    if file_size <= 0:
        raise MinioConfigError('文件大小必须大于 0')
    if file_size > settings.video_max_size_bytes:
        max_mb = settings.video_max_size_bytes // (1024 * 1024)
        raise MinioConfigError(f'视频大小超出限制（最多 {max_mb}MB）')

    object_key = build_video_object_key(filename)
    safe_content_type = (content_type or '').strip() or 'application/octet-stream'

    client = _build_client(settings)
    _ensure_bucket(client, settings)

    upload_url = client.presigned_put_object(
        bucket_name=settings.bucket_name,
        object_name=object_key,
        expires=timedelta(seconds=_PRESIGNED_PUT_TTL_SECONDS),
    )

    return {
        'uploadUrl': upload_url,
        'objectKey': object_key,
        'publicUrl': build_public_object_url(object_key, settings),
        'bucket': settings.bucket_name,
        'expiresIn': _PRESIGNED_PUT_TTL_SECONDS,
        'maxSizeBytes': settings.video_max_size_bytes,
        'headers': {
            'Content-Type': safe_content_type,
        },
    }


def delete_object(object_key: str) -> bool:
    """删除 MinIO 中的对象；找不到对象或配置缺失时不抛错，只记录日志。"""
    if not object_key:
        return False
    try:
        settings = get_minio_settings()
        _require_complete(settings)
    except MinioConfigError as exc:
        logger.warning('删除 MinIO 对象失败：配置不完整 %s', exc)
        return False

    try:
        client = _build_client(settings)
        client.remove_object(settings.bucket_name, object_key)
        return True
    except Exception as exc:  # pragma: no cover - 网络/权限问题
        logger.warning('删除 MinIO 对象 %s 失败：%s', object_key, exc)
        return False


def get_video_upload_config() -> dict:
    """返回前端需要的上传约束（大小上限、是否可用等），不暴露密钥。"""
    settings = get_minio_settings()
    return {
        'enabled': settings.is_active and bool(settings.endpoint) and bool(settings.bucket_name),
        'maxSizeBytes': settings.video_max_size_bytes,
        'maxSizeMb': settings.video_max_size_bytes // (1024 * 1024),
        'bucket': settings.bucket_name,
        'expiresIn': _PRESIGNED_PUT_TTL_SECONDS,
    }
