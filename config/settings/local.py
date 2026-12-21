from .base import *  # noqa: F401, F403

DEBUG = config("DEBUG", default=True, cast=bool)  # noqa: F405

CORS_ALLOWED_ORIGINS = config(  # noqa: F405
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:5173",
    cast=Csv(),  # noqa: F405
)
