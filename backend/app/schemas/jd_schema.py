from typing import List
from pydantic import BaseModel, Field


class JobDescriptionSchema(BaseModel):
    job_title: str = ""

    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)

    programming_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)

    responsibilities: List[str] = Field(default_factory=list)

    experience_required: str = ""
    education_required: str = ""

    keywords: List[str] = Field(default_factory=list)