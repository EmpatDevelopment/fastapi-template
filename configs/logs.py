import logging.config
from logging import Logger
from typing import Any, Dict

from pydantic.fields import Field

from .base import Config


class Logs(Config):
    """Logs settings."""

    logger: Logger | None = None
    level: str = Field(
        description='logging severity level', default='INFO', alias='LOG_LEVEL'
    )

    def get_logger(self) -> Logger:
        if not self.logger:
            self.logger = logging.getLogger('app')
            logging.config.dictConfig(self.config)
        return self.logger

    @property
    def log_level(self) -> int:
        return logging.getLevelName(self.level)

    @property
    def config(self) -> Dict[str, Any]:
        return {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'colored': {
                    '()': 'colorlog.ColoredFormatter',
                    'format': '%(asctime)s - %(name)s - %(log_color)s'
                    ' %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',  # noqa: WPS326
                    'datefmt': '[%H:%M:%S]',
                    'log_colors': {
                        'DEBUG': 'white',
                        'INFO': 'blue',
                        'WARNING': 'yellow',
                        'ERROR': 'red',
                        'CRITICAL': 'bg_red',
                    },
                },
                'standard': {
                    'format': '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] -'
                    ' %(message)s',  # noqa: WPS326
                    'datefmt': '[%H:%M:%S]',
                },
            },
            'handlers': {
                'default': {
                    'level': self.log_level,
                    'formatter': 'colored',
                    'class': 'logging.StreamHandler',
                    'stream': 'ext://sys.stdout',
                },
            },
            'loggers': {
                'core': {
                    'handlers': ['default'],
                    'level': self.log_level,
                    'propagate': False,
                },
                'httpx': {
                    'handlers': ['default'],
                    'level': 'WARNING',
                },
                'httpcore': {
                    'handlers': ['default'],
                    'level': 'WARNING',
                },
            },
        }
