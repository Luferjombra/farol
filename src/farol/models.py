from datetime import datetime

from pydantic import BaseModel


class VagaNova(BaseModel):
    """Vaga normalizada, independente da fonte."""

    fonte: str
    id_externo: str
    titulo: str
    empresa: str
    local: str | None = None
    url: str
    descricao: str
    publicada_em: datetime | None = None


class Vaga(VagaNova):
    id: int
    coletada_em: datetime
