from __future__ import annotations
import os
import click
import uvicorn


@click.command()
@click.option('-q', '--questionnaire_name', default='test', help='The name of the questionnaire file to use')
@click.option('-r', '--results_dir', default='results', help='The directory to save the results to')
@click.option('-h', '--host', default='127.0.0.1', help='The host to run the server on')
@click.option('-p', '--port', default=8000, help='The port to run the server on')
def main(questionnaire_name: str, results_dir: str, host: str, port: int):
    os.environ['QUESTIONNAIRE_NAME'] = questionnaire_name
    os.environ['RESULTS_DIR'] = results_dir
    from api import app
    uvicorn.run(app, host=host, port=port)

    
if __name__ == '__main__':
    main()
