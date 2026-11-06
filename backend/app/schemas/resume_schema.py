from typing import List
from pydantic import BaseModel, Field


class ResumeSchema(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""

    skills: List[str] = Field(default_factory=list)
    programming_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    databases: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)

    experience: str = ""
    education: str = ""

    certifications: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)