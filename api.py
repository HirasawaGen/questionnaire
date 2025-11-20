from __future__ import annotations
from pathlib import Path
import csv
import os
import time
from typing import cast
import yaml

from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates


from models import load_questionnaire_model, BaseQuestionnaire


__all__ = ['app']


try:
    questionnaire_name = os.environ['QUESTIONNAIRE_NAME']
    results_dir = os.environ['RESULTS_DIR']
except KeyError:
    raise EnvironmentError('Run main.py to set environment variables first.')

file_path = Path() / 'questionnaires' / f'{questionnaire_name}.yaml'
results = Path() / 'results' / questionnaire_name

Questionnaire: type[BaseQuestionnaire] = load_questionnaire_model(file_path)


app = FastAPI()
templates = Jinja2Templates(directory='templates')


@app.get('/', response_class=HTMLResponse)
def index(req: Request) -> HTMLResponse:
    return templates.TemplateResponse('index.html', {
        'questionnaire': Questionnaire.get_list(),
        'request': req
    })


@app.post('/submit', response_class=JSONResponse)
async def submit(questionnaire: Questionnaire) -> JSONResponse:  # type: ignore[valid-type]
    results.mkdir(exist_ok=True)
    time_str = time.strftime('%Y%m%d_%H%M%S')
    submit_path = results / f'{time_str}.yaml'
    yaml.safe_dump(questionnaire.dict(), submit_path.open('w', encoding='utf-8'))  # type: ignore[attr-defined]
    return JSONResponse({'ok': True})


@app.get('/success', response_class=HTMLResponse)
def success(req: Request) -> HTMLResponse:
    return templates.TemplateResponse('success.html', {'request': req})


@app.get('/stats', response_class=FileResponse)
async def stats(req: Request) -> FileResponse:
    stats_data: dict[str, dict[str, int]] = {}
    for submit_file in results.glob('*.yaml'):
        data = yaml.safe_load(submit_file.read_text(encoding='utf-8'))
        for q_id, q_results in data.items():
            if q_id not in stats_data:
                stats_data[q_id] = {}
            for result in q_results:
                stats_data[q_id][result] = stats_data[q_id].get(result, 0) + 1
    csv_file = results / 'result.csv'
    csv_file.unlink(missing_ok=True)
    csv_file.touch()
    with csv_file.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        for q_id, q_stats in stats_data.items():
            for option, count in q_stats.items():
                writer.writerow([q_id, option, count])
    return FileResponse(csv_file, media_type='text/csv', filename='result.csv')