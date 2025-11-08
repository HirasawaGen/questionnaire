import yaml
from pathlib import Path
from typing import TypedDict, Literal
import click
from fastapi.responses import HTMLResponse, FileResponse
from fastapi import FastAPI, Request, Response
from fastapi.templating import Jinja2Templates
import uvicorn
import time
import csv


app = FastAPI()
templates = Jinja2Templates(directory='templates')

Question = TypedDict('Question', {
    'type': Literal['radio', 'checkbox', 'text'],
    'question': str,
    'options': list[str],
})


# initialized in main()
questionnaire: list[Question]
results: Path


@app.get('/', response_class=HTMLResponse)
def index(req: Request) -> HTMLResponse:
    return templates.TemplateResponse('index.html', {
        'questionnaire': questionnaire,
        'request': req
    })


@app.post('/submit', response_class=HTMLResponse)
async def submit(req: Request) -> HTMLResponse:
    form = await req.form()
    items = form.multi_items()
    data: dict[str, list[str]] = {}
    for key, value in items:
        if not isinstance(value, str): continue
        _value = data.get(key, [])
        _value.append(value)
        data[key] = _value
    results.mkdir(exist_ok=True)
    time_str = time.strftime('%Y%m%d_%H%M%S')
    submit_path = results / f'{time_str}.yaml'
    yaml.safe_dump(data, submit_path.open('w', encoding='utf-8'))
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



@click.command()
@click.option('-q', '--questionnaire_name', default='default', help='The name of the questionnaire file to use')
@click.option('-r', '--results_dir', default='results', help='The directory to save the results to')
@click.option('-h', '--host', default='127.0.0.1', help='The host to run the server on')
@click.option('-p', '--port', default=8000, help='The port to run the server on')
def main(questionnaire_name: str, results_dir: str, host: str, port: int):
    global questionnaire, results
    questionnaire = yaml.safe_load(
        (Path() / "questionnaires" / f'{questionnaire_name}.yaml').read_text(encoding='utf-8')
    )
    results = Path() / results_dir / questionnaire_name
    uvicorn.run(app, host=host, port=port)
    
    
if __name__ == '__main__':
    main()
