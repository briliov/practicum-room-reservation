"""API endpoints for generating and uploading reservation reports to Yandex Disk."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import SessionDep
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClientDep
from app.crud.reservation import reservation_crud
from app.services.yandex_api import (
    set_user_permissions,
    spreadsheets_create,
    spreadsheets_update_value,
)

REPORT_START_DATE: datetime = datetime(2000, 1, 1)
REPORT_FUTURE_YEARS: int = 100
DAYS_PER_YEAR: int = 365

router: APIRouter = APIRouter()


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать Excel-отчёт на Яндекс Диске',
    description=(
        'Создаёт Excel-файл с отчётом по бронированиям переговорок. '
        'Файл сохраняется на Яндекс Диске в папке "Reports" '
        'и становится доступен по публичной ссылке.\n\n'
        'Требуются права суперпользователя.'
    ),
)
async def get_report(
    session: SessionDep,
    yandex_client: YandexDiskClientDep,
) -> str:
    """Generate a reservation Excel report on Yandex Disk and return its URL."""
    to_date: datetime = datetime.now() + timedelta(
        days=DAYS_PER_YEAR * REPORT_FUTURE_YEARS
    )
    reservations = await reservation_crud.get_count_res_at_the_same_time(
        from_reserve=REPORT_START_DATE,
        to_reserve=to_date,
        session=session,
    )

    if not reservations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Нет данных для формирования отчёта',
        )

    try:
        upload_url, file_path = await spreadsheets_create(yandex_client)
        await spreadsheets_update_value(
            upload_url, reservations, yandex_client
        )
        public_url: str = await set_user_permissions(file_path, yandex_client)
        return public_url
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f'Ошибка при создании отчёта: {exc!s}',
        ) from exc
