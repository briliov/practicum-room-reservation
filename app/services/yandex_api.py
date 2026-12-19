"""Service layer for generating Excel reports and uploading to Yandex Disk."""

from collections.abc import Mapping, Sequence
from datetime import datetime
import io
from typing import Any

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient

HEADERS_ROW_INDEX: int = 2
DATA_START_ROW_INDEX: int = 3
ROOM_ID_COL_WIDTH: int = 20
COUNT_COL_WIDTH: int = 25


async def set_user_permissions(
    file_path: str,
    yandex_client: YandexDiskClient,
) -> str:
    """Publish the uploaded file on Yandex Disk and return its public URL."""
    return await yandex_client.publish_file(file_path)


async def spreadsheets_create(
    yandex_client: YandexDiskClient,
    folder: str = 'Reports',
) -> tuple[str, str]:
    """Request an upload slot on Yandex Disk for a timestamped Excel report."""
    now_date_time: str = datetime.now().strftime(settings.report_format)
    safe_filename: str = f'Отчет_{now_date_time}'.replace(':', '-').replace(
        ' ', '_'
    )
    upload_url, file_path = await yandex_client.create_spreadsheet(
        safe_filename,
        folder=folder,
    )
    return upload_url, file_path


def _build_excel_report(
    reservations: Sequence[Mapping[str, Any]],
    report_timestamp: str,
) -> bytes:
    """Build an in-memory Excel workbook with reservation statistics."""
    output: io.BytesIO = io.BytesIO()
    workbook: xlsxwriter.Workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Отчет')

    title_format = workbook.add_format({'bold': True, 'font_size': 14})
    header_format = workbook.add_format(
        {
            'bold': True,
            'border': 1,
            'align': 'center',
        }
    )
    cell_format = workbook.add_format({'border': 1, 'align': 'center'})

    worksheet.merge_range(
        'A1:B1',
        f'Отчет от {report_timestamp}',
        title_format,
    )
    worksheet.merge_range(
        'A2:B2',
        'Количество регистраций переговорок',
        header_format,
    )

    headers: list[str] = ['ID переговорки', 'Кол-во бронирований']
    for col, header in enumerate(headers):
        worksheet.write(HEADERS_ROW_INDEX, col, header, header_format)

    for row, res in enumerate(reservations, start=DATA_START_ROW_INDEX):
        worksheet.write(row, 0, str(res['meetingroom_id']), cell_format)
        worksheet.write(row, 1, str(res['count']), cell_format)

    worksheet.set_column('A:A', ROOM_ID_COL_WIDTH)
    worksheet.set_column('B:B', COUNT_COL_WIDTH)

    workbook.close()
    output.seek(0)
    return output.getvalue()


async def spreadsheets_update_value(
    upload_url: str,
    reservations: Sequence[Mapping[str, Any]],
    yandex_client: YandexDiskClient,
) -> None:
    """Generate an Excel report in memory and upload it to Yandex Disk."""
    now_date_time: str = datetime.now().strftime(settings.report_format)
    report_bytes: bytes = _build_excel_report(reservations, now_date_time)
    await yandex_client.upload_file(upload_url, report_bytes)
