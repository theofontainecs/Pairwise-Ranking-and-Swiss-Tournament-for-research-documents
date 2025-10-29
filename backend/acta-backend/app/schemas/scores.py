from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.schemas.criterion import CriterionShort


class Scores(BaseModel):
    """
    Model for storing scores.
    """
    document_id: int
    score: Optional[float]
    criterion: CriterionShort

    model_config = ConfigDict(from_attributes=True)


class ScorePonderation(BaseModel):
    """
    Request model for searching documents with ponderation.
    """

    etape_marquante_ita: int
    impact_social: int
    impact_economique: int
    effet_large_acteurs: int
    reponse_enjeux_acta: int
    mise_en_oeuvre_locale: int
    accessible_non_experts: int
    impact_environnemental: int
    ancien_pertinent_actuel: int
    exemplarite_valeur_technique: int
