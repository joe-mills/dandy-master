"""API routes for campaigns, modules, and locations."""

import logging
import shutil
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, BackgroundTasks, File, HTTPException, UploadFile

from app.core.config import get_settings
from app.models.schemas import (
    Campaign,
    CampaignCreate,
    Module,
    ModuleCreate,
    ModuleParseResult,
)
from app.services.graph_service import GraphService
from app.services.location_extractor import LocationExtractorService
from app.services.pdf_parser import PDFParserService

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter()

# Service instances
graph_service = GraphService()
pdf_parser = PDFParserService()
location_extractor = LocationExtractorService()


# --- Campaign Endpoints ---


@router.post("/campaigns", response_model=Campaign, status_code=201)
async def create_campaign(campaign_data: CampaignCreate) -> Campaign:
    """Create a new campaign."""
    campaign = Campaign(
        id=uuid4(),
        **campaign_data.model_dump(),
    )
    await graph_service.create_campaign(campaign)
    return campaign


@router.get("/campaigns")
async def list_campaigns() -> list[dict]:
    """List all campaigns."""
    return await graph_service.list_campaigns()


@router.get("/campaigns/{campaign_id}")
async def get_campaign(campaign_id: UUID) -> dict:
    """Get a campaign by ID."""
    campaign = await graph_service.get_campaign(campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


# --- Module Endpoints ---


@router.post("/campaigns/{campaign_id}/modules", response_model=Module, status_code=201)
async def create_module(campaign_id: UUID, module_data: ModuleCreate) -> Module:
    """Create a new module within a campaign."""
    # Verify campaign exists
    campaign = await graph_service.get_campaign(campaign_id)
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    module = Module(
        id=uuid4(),
        campaign_id=campaign_id,
        **module_data.model_dump(),
    )
    await graph_service.create_module(module)
    return module


@router.get("/modules/{module_id}")
async def get_module(module_id: UUID) -> dict:
    """Get a module by ID."""
    module = await graph_service.get_module(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    return module


@router.post("/modules/{module_id}/upload")
async def upload_module_pdf(
    module_id: UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
) -> dict:
    """
    Upload a PDF file for a module and trigger parsing.

    The PDF will be parsed in the background to extract locations and connections.
    """
    # Verify module exists
    module = await graph_service.get_module(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    # Validate file type
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # Check file size
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {settings.max_upload_size_mb}MB",
        )

    # Save file
    upload_path = settings.upload_path / f"{module_id}.pdf"
    with open(upload_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    logger.info(f"Saved PDF for module {module_id} to {upload_path}")

    # Update module status
    await graph_service.update_module_status(module_id, "processing")

    # Trigger background parsing
    background_tasks.add_task(parse_module_pdf, module_id, upload_path)

    return {
        "message": "PDF uploaded successfully. Parsing started.",
        "module_id": str(module_id),
        "status": "processing",
    }


async def parse_module_pdf(module_id: UUID, file_path: Path) -> None:
    """Background task to parse a module PDF."""
    try:
        logger.info(f"Starting PDF parsing for module {module_id}")

        # Parse PDF
        parsed_pdf = pdf_parser.parse_pdf(file_path)

        # Extract locations and connections
        result = location_extractor.extract_from_pdf(parsed_pdf, module_id)

        # Store in graph database
        await graph_service.create_locations_batch(result.locations)
        await graph_service.create_connections_batch(result.connections)

        # Update module status
        await graph_service.update_module_status(
            module_id,
            "completed",
            location_count=len(result.locations),
            connection_count=len(result.connections),
        )

        logger.info(
            f"Completed parsing module {module_id}: "
            f"{len(result.locations)} locations, {len(result.connections)} connections"
        )

    except Exception as e:
        logger.error(f"Failed to parse module {module_id}: {e}")
        await graph_service.update_module_status(module_id, "failed")


# --- Location Endpoints ---


@router.get("/modules/{module_id}/locations")
async def get_module_locations(module_id: UUID) -> list[dict]:
    """Get all locations for a module."""
    return await graph_service.get_module_locations(module_id)


@router.get("/modules/{module_id}/connections")
async def get_module_connections(module_id: UUID) -> list[dict]:
    """Get all connections for a module."""
    return await graph_service.get_module_connections(module_id)


@router.get("/modules/{module_id}/graph")
async def get_module_graph(module_id: UUID) -> dict:
    """
    Get the location graph for visualization.

    Returns nodes (locations) and edges (connections) in a format
    suitable for graph visualization libraries.
    """
    return await graph_service.get_location_graph(module_id)


@router.get("/locations/{from_id}/path/{to_id}")
async def find_path(
    from_id: UUID,
    to_id: UUID,
    avoid_hidden: bool = True,
) -> dict:
    """
    Find the shortest path between two locations.

    Args:
        from_id: Starting location UUID
        to_id: Destination location UUID
        avoid_hidden: If true, avoid secret doors and hidden passages
    """
    return await graph_service.find_path(from_id, to_id, avoid_hidden)


# --- Health Check ---


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}
