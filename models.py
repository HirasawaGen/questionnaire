from pathlib import Path
from typing import ClassVar, Any, Collection
from abc import ABC

import yaml

from pydantic import BaseModel, field_validator, Field, create_model
from pydantic.fields import FieldInfo

__all__ = ['BaseQuestionnaire', 'load_questionnaire_model']

class BaseQuestionnaire(BaseModel, ABC):
    '''
    !!! almost all the field of this Model is dynamically inject in.
    So the code will be difficult to read.
    '''
    _options: ClassVar[list[tuple[str]]]
    _data: list[dict[str, Any]]
    _question_count: ClassVar[int] = 0

    def __getitem__(self, index: int) -> Any:
        return getattr(self, f'q{index}')
    
    def __setitem__(self, index: int, answers: str | list[str]):
        setattr(self, f'q{index}', [answers] if isinstance(answers, str) else answers)
    
    def __len__(self) -> int:
        return self._question_count
    
    def __init__(self, *data: str | list[str], **kwargs):
        questions = {f'q{i}': [data[i]] if isinstance(data[i], str) else data[i] for i in range(len(data))}
        return super().__init__(**questions, **kwargs)
    
    @classmethod
    def get_list(cls) -> list[dict[str, Any]]:
        return cls._data
    
    @classmethod
    def get_options(cls) -> list[tuple[str]]:
        return cls._options


def load_questionnaire_model(file_path: Path) -> type[BaseQuestionnaire]:
    suffix = file_path.suffix
    data: list[dict]
    if suffix == '.yaml':
        data = yaml.safe_load(file_path.read_text(encoding='utf-8'))
    else:
        # TODO: support other file types, like `.json` `.toml`
        raise ValueError(f'Unsupported file type: {suffix}')
    
    _data = data
    _question_count = len(data)
    _options: list[tuple[str]] = [tuple(data[i].get('options', [])) for i in range(_question_count)]
    
    field_mapping: dict[str, Any] = {
        'radio': Field([], min_length=1, max_length=1),
        'checkbox': Field([], min_length=1),
        'text': Field([], min_length=1, max_length=1)
    }
    
    model_fields: dict[str, tuple[type, Any]] = {
        f'q{i}': (list[str], field_mapping[data[i]['type']])
        for i in range(_question_count)
    }
    
    @field_validator(*model_fields.keys())  # type: ignore
    @classmethod  # type: ignore
    def validate_method(cls: BaseQuestionnaire, v: Collection[str], values):
        index = int(values.field_name[1:])
        options: tuple[str] = cls._options[index]
        if len(options) == 0:
            return v
        diff_set = set(v) - set(options)
        if len(diff_set) > 0:
            raise ValueError(f'Answers {diff_set} are not in options {options}')
        return v
    
    return create_model(  # type: ignore
        'Questionnaire',
        **model_fields,
        _question_count=(ClassVar[int], _question_count),
        _options=(ClassVar[list[set[str]]], _options),
        _data = (ClassVar[list[dict[str, Any]]], _data),
        __validators__ = {'validate_method': validate_method},
        __base__ = BaseQuestionnaire
    )
    

if __name__ == '__main__':
    file_path = Path() / 'questionnaires' / 'test.yaml'
    Questionnaire = load_questionnaire_model(file_path)
    print(Questionnaire.get_list())
    q = Questionnaire('其他', 'Bilibili', 'c')
    print(q)
