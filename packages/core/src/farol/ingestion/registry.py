from farol.config import Settings
from farol.ingestion.sources import Source
from farol.ingestion.sources.greenhouse import greenhouse_source
from farol.ingestion.sources.remotive import remotive_source


def configured_sources(settings: Settings) -> list[Source]:
    sources = []
    if settings.remotive_category:
        sources.append(remotive_source(settings.remotive_category))
    sources.extend(greenhouse_source(board) for board in settings.greenhouse_board_list)
    return sources
