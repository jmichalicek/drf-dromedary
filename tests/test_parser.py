import importlib
import io
import json

import pytest
from django.core.files.uploadedfile import InMemoryUploadedFile
from rest_framework.parsers import JSONParser
from rest_framework.test import APIRequestFactory

from drf_dromedary import parser
from tests.parser import AddsFooCustomParser


@pytest.fixture
def reload_parser(request):
    """
    Exists to provide a finalizer which reloads the parser library to allow for
    changing settings which affect the CamelCaseJSONParser class' parent class.

    This fixture should be listed before the settings fixture.
    """

    def reload():
        importlib.reload(parser)

    request.addfinalizer(reload)


def test_parser_default_parent_class():
    assert issubclass(parser.CamelCaseJSONParser, JSONParser)
    p = parser.CamelCaseJSONParser()
    input = {
        "aKey": "foo",
        "aBiggerKey": "Bar",
        "keyAndVal4Int": 1,
        "keyAndVal4AFloat": 2.345,
        "dictKey": {"innerKey": "val"},
    }
    input_stream = io.BytesIO(json.dumps(input).encode("utf-8"))
    result = p.parse(input_stream)
    assert {
        "a_key": "foo",
        "a_bigger_key": "Bar",
        "key_and_val_4_int": 1,
        "key_and_val_4a_float": 2.345,
        "dict_key": {"inner_key": "val"},
    } == result


def test_parser_custom_parent_class(reload_parser, settings):
    settings.JSON_CAMEL_CASE = {
        "PARSER_CLASS": "tests.parser.AddsFooCustomParser",
    }

    importlib.reload(parser)
    assert issubclass(parser.CamelCaseJSONParser, AddsFooCustomParser)

    p = parser.CamelCaseJSONParser()

    input = {
        "aKey": "foo",
        "aBiggerKey": "Bar",
        "keyAndVal4Int": 1,
        "keyAndVal4AFloat": 2.345,
        "dictKey": {"innerKey": "val"},
    }
    input_stream = io.BytesIO(json.dumps(input).encode("utf-8"))
    result = p.parse(input_stream)
    assert result == {
        "foo_a_key": "foo",
        "foo_a_bigger_key": "Bar",
        "foo_key_and_val_4_int": 1,
        "foo_key_and_val_4a_float": 2.345,
        "foo_dict_key": {"inner_key": "val"},
    }


def test_multipart_parser_underscoreize():
    p = parser.CamelCaseMultiPartParser()
    request = APIRequestFactory().post(
        "/", data={"textData": "some text", "anUploadedFile": io.BytesIO(b"")}, format="multipart"
    )
    data_and_files = p.parse(
        io.BytesIO(request.body), request.headers["content-type"], parser_context={"request": request}
    )

    assert data_and_files.data.dict() == {"text_data": "some text"}
    assert "an_uploaded_file" in data_and_files.files
    assert isinstance(data_and_files.files["an_uploaded_file"], InMemoryUploadedFile)
