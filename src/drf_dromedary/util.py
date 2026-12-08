from __future__ import annotations

import re
from collections import OrderedDict
from collections.abc import Iterable
from typing import Any, TypeGuard, Unpack

from django.core.files import File
from django.http import QueryDict
from django.utils.datastructures import MultiValueDict
from django.utils.encoding import force_str
from django.utils.functional import Promise
from rest_framework.utils.serializer_helpers import ReturnDict

from drf_dromedary.settings import UnderscoreizeSettings

camelize_re = re.compile(r"[a-z0-9]?_[a-z0-9]")
underscoreize_no_underscore_before_number_re = re.compile(r"([a-z0-9]|[A-Z]?(?=[A-Z](?=[a-z])))([A-Z])")
underscoreize_underscore_before_number_re = re.compile(
    r"([a-z0-9]|[A-Z]?(?=[A-Z0-9](?=[a-z0-9]|(?<![A-Z])$)))([A-Z]|(?<=[a-z])[0-9](?=[0-9A-Z]|$)|(?<=[A-Z])[0-9](?=[0-9]|$))"
)


def _underscore_to_camel(match: re.Match[str]) -> str:
    """
    Convert <character>_<character> to camelCase <character><CHARACTER>"

    Args:
        match: An re.Match object. The matched groups will be combined to make a camelCase string.

    Returns:
        The camelCase string
    """
    group = match.group()
    if len(group) == 3:
        return group[0] + group[2].upper()
    else:
        return group[1].upper()


def camelize(
    data: str | bytes | int | Promise | dict[Any, Any] | Iterable[Any], **options: Unpack[UnderscoreizeSettings]
) -> Any:
    """
    Convert a string or complex data structure from snake_case to camelCase

    Args:
        data: The data to be converted
        options: The underscoreize settings to use when converting from snake_case to camel_case. Only ignore_fields
            and ignore_keys have any effect.

    Returns:
        The passed in data structure with dict keys or the string itself if a str/bytes is passed in converted to camelCase.
    """
    # Handle lazy translated strings.
    ignore_fields = options.get("ignore_fields") or ()
    ignore_keys = options.get("ignore_keys") or ()
    if isinstance(data, Promise):
        data = force_str(data)
    if isinstance(data, dict):
        if isinstance(data, ReturnDict):
            new_dict: ReturnDict[Any, Any] | OrderedDict[Any, Any] = ReturnDict(serializer=data.serializer)
        else:
            new_dict = OrderedDict()
        for key, value in data.items():
            if isinstance(key, Promise):
                key = force_str(key)
            if isinstance(key, str) and "_" in key:
                new_key = re.sub(camelize_re, _underscore_to_camel, key)
            else:
                new_key = key

            if key not in ignore_fields and new_key not in ignore_fields:
                result = camelize(value, **options)
            else:
                result = value
            if key in ignore_keys or new_key in ignore_keys:
                new_dict[key] = result
            else:
                new_dict[new_key] = result
        return new_dict
    if is_iterable(data) and not isinstance(data, str):
        return [camelize(item, **options) for item in data]
    return data


def get_underscoreize_re(options: UnderscoreizeSettings) -> re.Pattern[str]:
    if options.get("no_underscore_before_number"):
        return underscoreize_no_underscore_before_number_re
    else:
        return underscoreize_underscore_before_number_re


def camel_to_underscore(name: str, **options: Unpack[UnderscoreizeSettings]) -> str:
    underscoreize_re = get_underscoreize_re(options)
    return underscoreize_re.sub(r"\1_\2", name).lower().lstrip("_")


def _get_iterable(data: dict[Any, Any]) -> Iterable[Any]:
    if isinstance(data, QueryDict):
        return data.lists()
    else:
        return data.items()


def underscoreize(
    data: str | bytes | int | Promise | dict[Any, Any] | Iterable[Any], **options: Unpack[UnderscoreizeSettings]
) -> Any:
    """
    Converts a string or keys of a complex data structure from camelCase to snake_case

    Args:
        data: The string, bytes, dict or Iterable to be converted
        options: The underscoreize settings to use when converting from snake_case to camel_case.

    Returns:
        The same data structure with data converted

    """
    ignore_fields = options.get("ignore_fields") or ()
    ignore_keys = options.get("ignore_keys") or ()
    if isinstance(data, dict):
        new_dict = {}
        if type(data) == MultiValueDict:
            new_data: MultiValueDict[Any, Any] = MultiValueDict()
            for key, value in data.items():
                new_data.setlist(camel_to_underscore(key, **options), data.getlist(key))
            return new_data
        for key, value in _get_iterable(data):
            if isinstance(key, str):
                new_key = camel_to_underscore(key, **options)
            else:
                new_key = key

            if key not in ignore_fields and new_key not in ignore_fields:
                result = underscoreize(value, **options)
            else:
                result = value
            if key in ignore_keys or new_key in ignore_keys:
                new_dict[key] = result
            else:
                new_dict[new_key] = result

        if isinstance(data, QueryDict):
            new_query = QueryDict(mutable=True)
            for key, value in new_dict.items():
                new_query.setlist(key, value)
            return new_query
        return new_dict
    if is_iterable(data) and not isinstance(data, (str, File)):
        return [underscoreize(item, **options) for item in data]

    return data


def is_iterable(obj: Any) -> TypeGuard[Iterable[Any]]:
    try:
        iter(obj)
    except TypeError:
        return False
    else:
        return True
