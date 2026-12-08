"""Adaptadores de fontes de vagas. Cada fonte devolve uma lista de VagaNova."""

from farol.fontes.greenhouse import coletar_greenhouse
from farol.fontes.remotive import coletar_remotive

__all__ = ["coletar_greenhouse", "coletar_remotive"]
