"""Pydantic schemas for API requests and responses."""

from datetime import datetime
from enum import Enum
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ConnectionType(str, Enum):
    """Types of connections between locations."""

    DOOR = "door"
    PASSAGE = "passage"
    STAIRS = "stairs"
    LADDER = "ladder"
    SECRET_DOOR = "secret_door"
    TRAP_DOOR = "trap_door"
    PORTAL = "portal"
    WINDOW = "window"
    OTHER = "other"


class LocationCreate(BaseModel):
    """Schema for creating a new location."""

    name: str = Field(..., description="Location name (e.g., 'Room 1', 'Great Hall')")
    number: str | None = Field(None, description="Location number from module (e.g., '1', '2a')")
    description: str = Field(..., description="Full description of the location")
    features: list[str] = Field(default_factory=list, description="Notable features")
    monsters: list[str] = Field(default_factory=list, description="Monsters present")
    treasure: list[str] = Field(default_factory=list, description="Treasure items")
    traps: list[str] = Field(default_factory=list, description="Traps in location")
    npcs: list[str] = Field(default_factory=list, description="NPCs present")
    read_aloud_text: str | None = Field(None, description="Boxed/read-aloud text for players")


class Location(LocationCreate):
    """Location with database fields."""

    id: UUID = Field(default_factory=uuid4)
    module_id: UUID
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class Connection(BaseModel):
    """Connection between two locations."""

    id: UUID = Field(default_factory=uuid4)
    from_location_id: UUID
    to_location_id: UUID
    connection_type: ConnectionType = ConnectionType.DOOR
    description: str | None = Field(None, description="Description of the connection")
    is_locked: bool = False
    is_hidden: bool = False
    is_one_way: bool = False
    notes: str | None = Field(None, description="DM notes about the connection")


class ModuleCreate(BaseModel):
    """Schema for creating a new module."""

    name: str = Field(..., description="Module name")
    description: str | None = Field(None, description="Module description")


class Module(ModuleCreate):
    """Module with database fields."""

    id: UUID = Field(default_factory=uuid4)
    campaign_id: UUID
    file_path: str | None = None
    parse_status: str = "pending"  # pending, processing, completed, failed
    created_at: datetime = Field(default_factory=datetime.utcnow)
    location_count: int = 0
    connection_count: int = 0

    class Config:
        from_attributes = True


class CampaignCreate(BaseModel):
    """Schema for creating a new campaign."""

    name: str = Field(..., description="Campaign name")
    description: str | None = Field(None, description="Campaign description")
    system: str = Field(default="D&D 5e", description="Game system")


class Campaign(CampaignCreate):
    """Campaign with database fields."""

    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True


class ModuleParseResult(BaseModel):
    """Result of parsing a module PDF."""

    module_id: UUID
    locations: list[Location]
    connections: list[Connection]
    raw_text_length: int
    pages_processed: int
    parse_duration_seconds: float
    errors: list[str] = Field(default_factory=list)
