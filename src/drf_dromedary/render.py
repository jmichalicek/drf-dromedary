from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from rest_framework.renderers import BrowsableAPIRenderer

from drf_dromedary.settings import api_settings
from drf_dromedary.util import camelize


# This works as expected but every type checker really does not like it
# I suspect due to how DRF's APISettings class works and that this is a dynamically created attribute
class CamelCaseJSONRenderer(api_settings.RENDERER_CLASS):  # type: ignore[misc, name-defined]
    """
    Converts snake_case response keys to camelCase before rendering with the parent renderer class.
    """

    json_underscoreize: Mapping[str, Any] = api_settings.JSON_UNDERSCOREIZE

    def render(
        self, data: Any, accepted_media_type: str | None = None, renderer_context: Mapping[str, Any] | None = None
    ) -> bytes:
        """
        Render `data` into JSON, first converting all property names to camelCase, returning a bytestring.
        """
        return super().render(camelize(data, **self.json_underscoreize), accepted_media_type, renderer_context)  # type: ignore[no-any-return]


class CamelCaseBrowsableAPIRenderer(BrowsableAPIRenderer):
    """
    Converts snake_case response keys to camelCase before rendering with the parent `BrowsableAPIRenderer` class.

    This is primarily useful if CamelCaseJSONRenderer is not the first renderer in settings.REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]
    """

    def render(
        self, data: Any, accepted_media_type: str | None = None, renderer_context: Mapping[str, Any] | None = None
    ) -> str:
        """
        Render the HTML for the browsable API representation with all properties converted to camelCase.
        """
        return super().render(camelize(data, **api_settings.JSON_UNDERSCOREIZE), accepted_media_type, renderer_context)
