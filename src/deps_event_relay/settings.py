from typing import Any, Type, Union

from deps_asb import ASBSettings
from deps_kafka import KafkaSettings
from deps_message_flow import MessagingDriverEnum
from deps_rabbitmq import RabbitMQTLSSettings
from pydantic import BaseModel, Field, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from deps_event_relay.extras import ServiceInfoSettings


class CustomEventConfigSchema(BaseModel):
    name: str
    type: type[int | float | bool | str | list | dict]

    @field_validator("type", mode="before")
    @classmethod
    def convert_type(cls, v: str):  # noqa: N805
        type_mapper = {"str": str, "int": int, "float": float, "bool": bool, "list": list, "dict": dict}
        if v not in type_mapper:
            raise ValueError(f"Invalid type: {v}")
        return type_mapper[v]


class CustomEventConfig(BaseModel):
    exchange: str
    type: str
    fields_schema: list[CustomEventConfigSchema] = Field(alias="schema")  # pydantic has schema as a reserved word


class Settings(BaseSettings):
    env: str = "development"
    version: str = "1.0"

    logger_level: str = Field("INFO", validation_alias="LOG_LEVEL")

    info: ServiceInfoSettings = ServiceInfoSettings()

    messaging_driver: MessagingDriverEnum = Field(default=MessagingDriverEnum.RABBITMQ)
    messaging_driver_settings: Any = Field(default=None)
    message_broker_connection_string: str
    custom_events: list[CustomEventConfig] = Field(default_factory=list, validation_alias="CUSTOM_EVENTS")

    documentation_enabled: bool = True
    instrumentation_enabled: bool = False

    model_config = SettingsConfigDict(use_enum_values=True)

    @field_validator("messaging_driver_settings")
    @classmethod
    def validate_messaging_driver_settings(cls, v: Any, info: ValidationInfo) -> Any:  # noqa: N805
        messaging_driver = info.data.get("messaging_driver")
        if not messaging_driver:
            raise ValueError("Invalid messaging driver")

        driver = MessagingDriverEnum(messaging_driver)
        if driver == MessagingDriverEnum.ASB:
            return ASBSettings()
        elif driver == MessagingDriverEnum.KAFKA:
            return KafkaSettings()
        elif driver == MessagingDriverEnum.RABBITMQ:
            return RabbitMQTLSSettings().model_dump()  # TODO: use BaseSettings

        raise ValueError(f"Driver {driver} is not implemented")
