"""Shared contracts for future multimodal teacher/student adapters.

The alpha API currently sends text prompts only. These contracts intentionally
store references to media rather than fetching arbitrary user-supplied URLs.
"""
from __future__ import annotations
from enum import StrEnum
from pydantic import BaseModel, Field, HttpUrl

class Modality(StrEnum):
    TEXT = "text"
    IMAGE = "image"
    AUDIO = "audio"
    VIDEO = "video"
    CODE = "code"
    TOOL = "tool"

class MediaAsset(BaseModel):
    asset_id: str = Field(min_length=1, max_length=160)
    modality: Modality
    mime_type: str = Field(min_length=3, max_length=120)
    sha256: str = Field(pattern="^[a-fA-F0-9]{64}$")
    storage_uri: str = Field(min_length=1, max_length=2048)
    source_license_reference: HttpUrl | None = None
    consent_recorded: bool = False

class ModalityCapability(BaseModel):
    input_modalities: list[Modality] = [Modality.TEXT]
    output_modalities: list[Modality] = [Modality.TEXT]
    supports_streaming: bool = False
    supports_tool_calls: bool = False

class CapabilityAdapter:
    """Extension protocol placeholder; modality-specific execution is not in v0.1."""
    capability: ModalityCapability
