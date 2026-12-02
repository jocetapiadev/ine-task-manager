import os
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate


class UnemploymentTaskAnalysis(BaseModel):
    is_consistent_with_unemployment: bool = Field(
        description="True solo si trata sobre desempleo, empleo, fuerza laboral o ENE; False si es 'completo', vacío o de otro tema."
    )
    reason: str = Field(
        description="Explicación breve en español de por qué corresponde o no al dominio laboral ENE."
    )
    category: str = Field(
        description="Categoría laboral: 'Tasa de Desocupación', 'Empleo e Informalidad', 'Variación Regional' o 'No corresponde'."
    )


KEYWORDS_ENE = {
    "desempleo", "desocupacion", "desocupación", "empleo", "ocupados",
    "informalidad", "informal", "laboral", "ene", "ine", "fuerza de trabajo",
    "tasa", "region", "región", "trimestre", "cesantia", "cesantía"
}


def fallback_analysis(title: str, description: str) -> dict:
    text = f"{title} {description}".lower().strip()
    if len(description.strip()) < 6 or text in {"completo", "ok", "listo", "revisado"}:
        return {
            "is_consistent_with_unemployment": False,
            "reason": "La descripción es demasiado breve o genérica y no contiene un indicador de desempleo (ENE).",
            "category": "No corresponde",
        }

    if any(kw in text for kw in KEYWORDS_ENE):
        category = "Tasa de Desocupación"
        if "informal" in text:
            category = "Empleo e Informalidad"
        elif "region" in text or "región" in text:
            category = "Variación Regional"

        return {
            "is_consistent_with_unemployment": True,
            "reason": "Contenido válido asociado a indicadores laborales ENE.",
            "category": category,
        }

    return {
        "is_consistent_with_unemployment": False,
        "reason": "El texto ingresado no corresponde a empleo, desocupación ni mercado laboral (ENE).",
        "category": "No corresponde",
    }


def analyze_unemployment_task(title: str, description: str) -> dict:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key.startswith("sk-tu-api"):
        return fallback_analysis(title, description)

    try:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, timeout=10)
        structured_llm = llm.with_structured_output(UnemploymentTaskAnalysis)

        prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                "Eres un analista senior de la Encuesta Nacional de Empleo (ENE - INE Chile). "
                "Evalúa si la tarea ingresada corresponde realmente a desempleo, empleo o mercado laboral. "
                "Si el usuario escribió palabras genéricas como 'completo', 'ok', 'listo' o un tema ajeno (ej. compras, clima, IPC), "
                "marca is_consistent_with_unemployment como False."
            ),
            ("human", "Título: {title}\nDescripción: {description}"),
        ])

        chain = prompt | structured_llm
        result = chain.invoke({"title": title, "description": description})
        return result.model_dump()
    except Exception:
        return fallback_analysis(title, description)
