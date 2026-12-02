"""Package-owned ordinary preferences read from the host's plugin data directory."""

import json
import os
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConfigurationV1(BaseModel):
    model_config = ConfigDict(title="Rhino", strict=True, extra="forbid", frozen=True)

    timeout: float = Field(15.0, ge=0.1, le=120, title="响应超时（秒）")
    validation: Literal["off", "warn", "strict"] = Field("warn", title="工具参数和结果校验")
    logLevel: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field("INFO", title="日志级别")
    perception: bool = Field(False, title="记录对象变化和几何检查")

    @classmethod
    def read(cls) -> "ConfigurationV1":
        return cls.model_validate(json.loads(os.environ.get("PLUGIN_CONFIGURATION", "{}")))
