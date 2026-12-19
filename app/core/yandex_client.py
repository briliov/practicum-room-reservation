"""Asynchronous Yandex Disk API client and FastAPI dependency."""

from collections.abc import AsyncGenerator
from types import TracebackType
from typing import Annotated, Self

from fastapi import Depends, HTTPException, status
import httpx

from app.core.config import settings


class BaseAsyncHTTPClient:
    """Base asynchronous HTTP client managing httpx.AsyncClient lifecycle."""

    def __init__(self, timeout: float = 30.0) -> None:
        self._timeout: float = timeout
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self) -> Self:
        """Open the asynchronous HTTP client session."""
        self._client = httpx.AsyncClient(timeout=self._timeout)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Close the asynchronous HTTP client session."""
        if self._client is not None:
            await self._client.aclose()

    @property
    def client(self) -> httpx.AsyncClient:
        """Return active HTTP client or raise an error if uninitialized."""
        if self._client is None:
            raise RuntimeError(
                f'{self.__class__.__name__} must be used inside an async '
                'with block.',
            )
        return self._client


class YandexDiskClient(BaseAsyncHTTPClient):
    """Asynchronous client for interacting with Yandex Disk REST API."""

    def __init__(self, token: str, timeout: float = 30.0) -> None:
        super().__init__(timeout=timeout)
        self.token: str = token
        self.base_url = 'https://cloud-api.yandex.net/v1/disk'
        self.headers: dict[str, str] = {'Authorization': f'OAuth {token}'}

    async def get_upload_url(
        self,
        title: str,
        folder: str = 'Reports',
    ) -> tuple[str, str]:
        """Create folder if missing and fetch a pre-signed upload URL."""
        await self._create_folder(folder)

        safe_title = title.replace('/', '-')
        file_path: str = f'app:/{folder}/{safe_title}.xlsx'
        response: httpx.Response = await self.client.get(
            f'{self.base_url}/resources/upload',
            headers=self.headers,
            params={'path': file_path, 'overwrite': 'true'},
        )
        response.raise_for_status()

        data: dict[str, object] = response.json()
        upload_url: object = data.get('href')

        if not isinstance(upload_url, str) or not upload_url:
            raise ValueError('Failed to obtain upload URL from Yandex Disk.')

        return upload_url, file_path

    async def upload_file(self, upload_url: str, content: bytes) -> None:
        """Upload binary Excel data to Yandex Disk via pre-signed URL."""
        response: httpx.Response = await self.client.put(
            upload_url,
            content=content,
            headers={
                'Content-Type': (
                    'application/vnd.openxmlformats-officedocument.'
                    'spreadsheetml.sheet'
                ),
            },
        )
        response.raise_for_status()

    async def publish_file(self, file_path: str) -> str:
        """Publish a file on Yandex Disk and return its public URL."""
        params: dict[str, str] = {'path': file_path}

        publish_response: httpx.Response = await self.client.put(
            f'{self.base_url}/resources/publish',
            headers=self.headers,
            params=params,
        )
        publish_response.raise_for_status()

        meta_response: httpx.Response = await self.client.get(
            f'{self.base_url}/resources',
            headers=self.headers,
            params=params,
        )
        meta_response.raise_for_status()

        data: dict[str, object] = meta_response.json()
        public_url: object = data.get('public_url')

        if not isinstance(public_url, str) or not public_url:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail='Public URL was not returned by Yandex Disk.',
            )

        return public_url

    async def _create_folder(self, folder: str) -> None:
        """Create a folder on Yandex Disk if it does not already exist."""
        try:
            response: httpx.Response = await self.client.put(
                f'{self.base_url}/resources',
                headers=self.headers,
                params={'path': f'app:/{folder}'},
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 409:
                raise


async def get_yandex_client() -> AsyncGenerator[YandexDiskClient]:
    """Provide an initialized YandexDiskClient dependency."""
    if settings.yandex_disk_token is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                'Yandex Disk is not configured. Please add'
                ' YANDEX_DISK_TOKEN to .env.'
            ),
        )

    async with YandexDiskClient(settings.yandex_disk_token) as client:
        yield client


YandexDiskClientDep = Annotated[YandexDiskClient, Depends(get_yandex_client)]
