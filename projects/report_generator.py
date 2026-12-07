import asyncio
import json
from pathlib import Path

from django.conf import settings
from django.utils import timezone


async def _prepare_components_data(components):
    await asyncio.sleep(0.05)
    return {
        'total_components': len(components),
        'components': components
    }

async def _prepare_logs_data(logs):
    await asyncio.sleep(0.05)
    return {
        'total_logs': len(logs),
        'logs': logs
    }

async def _write_project_report(project_id, project_name, components_data, logs_data):
    reports_dir = Path(settings.MEDIA_ROOT) / 'project_reports'
    await asyncio.to_thread(reports_dir.mkdir, parents=True, exist_ok=True)

    filename = f'project_{project_id}_report.json'
    file_path = reports_dir / filename

    payload = {
        'report_type': 'full_engineering_report',
        'generated_at': timezone.now().isoformat(),
        'project': {
            'project_id': project_id,
            'name': project_name,
        },
        'project_components': components_data,
        'build_logs': logs_data
    }

    content = json.dumps(payload, indent=4, ensure_ascii=False)
    await asyncio.to_thread(file_path.write_text, content, encoding='utf-8')

    return f'project_reports/{filename}'

def generate_project_report(project_id, project_name, components, logs):
    async def _runner():
        components_data, logs_data = await asyncio.gather(
            _prepare_components_data(components),
            _prepare_logs_data(logs)
        )
        return await _write_project_report(project_id, project_name, components_data, logs_data)

    return asyncio.run(_runner())