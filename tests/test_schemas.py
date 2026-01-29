"""Tests for Pydantic schemas."""

from uuid import uuid4

import pytest

from app.models.schemas import (
    Campaign,
    CampaignCreate,
    Connection,
    ConnectionType,
    Location,
    LocationCreate,
    Module,
    ModuleCreate,
)


class TestLocationSchemas:
    """Tests for Location schemas."""

    def test_location_create_minimal(self):
        """Test LocationCreate with minimal required fields."""
        location = LocationCreate(
            name="Room 1",
            description="A small chamber",
        )

        assert location.name == "Room 1"
        assert location.description == "A small chamber"
        assert location.features == []
        assert location.monsters == []

    def test_location_create_full(self):
        """Test LocationCreate with all fields."""
        location = LocationCreate(
            name="1. Entry Hall",
            number="1",
            description="A grand entry hall with marble floors",
            features=["Chandelier", "Marble floor"],
            monsters=["2 Skeletons"],
            treasure=["50 gp", "Ruby ring"],
            traps=["Pit trap"],
            npcs=["Ghost of Lord Pemberton"],
            read_aloud_text="You enter a magnificent hall...",
        )

        assert location.number == "1"
        assert len(location.features) == 2
        assert "Ruby ring" in location.treasure

    def test_location_with_module_id(self):
        """Test Location with database fields."""
        module_id = uuid4()

        location = Location(
            module_id=module_id,
            name="Test Room",
            description="Test description",
        )

        assert location.module_id == module_id
        assert location.id is not None


class TestConnectionSchemas:
    """Tests for Connection schemas."""

    def test_connection_defaults(self):
        """Test Connection default values."""
        conn = Connection(
            from_location_id=uuid4(),
            to_location_id=uuid4(),
        )

        assert conn.connection_type == ConnectionType.DOOR
        assert conn.is_locked is False
        assert conn.is_hidden is False
        assert conn.is_one_way is False

    def test_connection_types(self):
        """Test all connection types."""
        types = [
            ConnectionType.DOOR,
            ConnectionType.PASSAGE,
            ConnectionType.STAIRS,
            ConnectionType.SECRET_DOOR,
            ConnectionType.PORTAL,
        ]

        for conn_type in types:
            conn = Connection(
                from_location_id=uuid4(),
                to_location_id=uuid4(),
                connection_type=conn_type,
            )
            assert conn.connection_type == conn_type


class TestCampaignSchemas:
    """Tests for Campaign schemas."""

    def test_campaign_create(self):
        """Test CampaignCreate schema."""
        campaign = CampaignCreate(
            name="Curse of Strahd",
            description="Gothic horror campaign",
        )

        assert campaign.name == "Curse of Strahd"
        assert campaign.system == "D&D 5e"  # Default

    def test_campaign_full(self):
        """Test Campaign with all fields."""
        campaign = Campaign(
            name="Test Campaign",
        )

        assert campaign.id is not None
        assert campaign.created_at is not None


class TestModuleSchemas:
    """Tests for Module schemas."""

    def test_module_create(self):
        """Test ModuleCreate schema."""
        module = ModuleCreate(
            name="Death House",
            description="Introductory adventure",
        )

        assert module.name == "Death House"

    def test_module_default_status(self):
        """Test Module default parse status."""
        module = Module(
            name="Test",
            campaign_id=uuid4(),
        )

        assert module.parse_status == "pending"
        assert module.location_count == 0
