from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError


class AiModeratorProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        # This plugin runs local models and does not require API credentials.
        # `credentials_for_provider` in the yaml is intentionally empty.
        try:
            return None
        except Exception as e:
            raise ToolProviderCredentialValidationError(str(e))
