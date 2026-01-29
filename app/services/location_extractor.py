"""AI-powered location extraction service using configurable LLM providers."""

import json
import logging
import time
from uuid import UUID, uuid4

from app.llm import BaseLLMProvider, get_llm_provider
from app.models.schemas import (
    Connection,
    ConnectionType,
    Location,
    ModuleParseResult,
)
from app.services.pdf_parser import ParsedPDF

logger = logging.getLogger(__name__)

EXTRACTION_SYSTEM_PROMPT = """You are an expert D&D module parser. Your task is to extract locations
and their connections from D&D module text.

For each location, extract:
- name: The location name (e.g., "1. Entry Chamber", "The Great Hall")
- number: The location number if present (e.g., "1", "2a", "A1")
- description: Full description for the DM
- features: Notable features (furniture, decorations, etc.)
- monsters: Any monsters or creatures present
- treasure: Any treasure or valuables
- traps: Any traps present
- npcs: Any NPCs present
- read_aloud_text: Any boxed/italicized text meant to be read to players

For connections between locations, identify:
- from_location: The source location number/name
- to_location: The destination location number/name
- type: door, passage, stairs, ladder, secret_door, trap_door, portal, window, or other
- description: Details about the connection
- is_locked: Whether it's locked
- is_hidden: Whether it's secret/hidden
- is_one_way: Whether travel is only one direction

Return ONLY valid JSON in this exact format:
{
    "locations": [
        {
            "name": "string",
            "number": "string or null",
            "description": "string",
            "features": ["string"],
            "monsters": ["string"],
            "treasure": ["string"],
            "traps": ["string"],
            "npcs": ["string"],
            "read_aloud_text": "string or null"
        }
    ],
    "connections": [
        {
            "from_location": "string (number or name)",
            "to_location": "string (number or name)",
            "type": "door|passage|stairs|ladder|secret_door|trap_door|portal|window|other",
            "description": "string or null",
            "is_locked": false,
            "is_hidden": false,
            "is_one_way": false
        }
    ]
}

Important:
- Extract ALL locations mentioned in the text
- Identify connections from phrases like "door to room 2", "passage leads to", "stairs descend to"
- If a location mentions multiple exits, create a connection for each
- Preserve the original numbering scheme from the module
- Include ALL details from the source text in descriptions"""


class LocationExtractorService:
    """Service for extracting locations and connections from module text using AI."""

    def __init__(self, llm_provider: BaseLLMProvider | None = None) -> None:
        """
        Initialize the location extractor.

        Args:
            llm_provider: Optional LLM provider instance. If not provided,
                         will use the default configured provider.
        """
        self._llm_provider = llm_provider

    @property
    def llm(self) -> BaseLLMProvider:
        """Lazy-load the LLM provider."""
        if self._llm_provider is None:
            self._llm_provider = get_llm_provider()
        return self._llm_provider

    def _call_llm(self, text: str, chunk_info: str = "") -> dict:
        """
        Call the LLM provider to extract locations from text.

        Args:
            text: The module text to parse
            chunk_info: Optional info about which chunk this is

        Returns:
            Parsed JSON response with locations and connections
        """
        user_prompt = f"""Parse the following D&D module text and extract all locations and their connections.
{chunk_info}

MODULE TEXT:
{text}

Remember to return ONLY valid JSON with "locations" and "connections" arrays."""

        logger.info(f"Calling {self.llm.get_model_name()} for extraction{chunk_info}")

        response = self.llm.complete(
            prompt=user_prompt,
            system_prompt=EXTRACTION_SYSTEM_PROMPT,
            max_tokens=8192,
        )

        # Parse JSON from response (handle potential markdown code blocks)
        json_text = response.content
        if "```json" in json_text:
            json_text = json_text.split("```json")[1].split("```")[0]
        elif "```" in json_text:
            json_text = json_text.split("```")[1].split("```")[0]

        try:
            return json.loads(json_text.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"Response text: {response.content}")
            return {"locations": [], "connections": []}

    def _chunk_text(self, text: str, max_chars: int = 30000) -> list[str]:
        """
        Split text into chunks that fit within token limits.

        Args:
            text: Full module text
            max_chars: Maximum characters per chunk

        Returns:
            List of text chunks
        """
        if len(text) <= max_chars:
            return [text]

        chunks = []
        lines = text.split("\n")
        current_chunk = ""

        for line in lines:
            if len(current_chunk) + len(line) + 1 > max_chars:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = line
            else:
                current_chunk += "\n" + line if current_chunk else line

        if current_chunk:
            chunks.append(current_chunk)

        return chunks

    def extract_from_pdf(
        self,
        parsed_pdf: ParsedPDF,
        module_id: UUID,
    ) -> ModuleParseResult:
        """
        Extract locations and connections from a parsed PDF.

        Args:
            parsed_pdf: The parsed PDF content
            module_id: UUID of the module being parsed

        Returns:
            ModuleParseResult with extracted locations and connections
        """
        start_time = time.time()
        errors: list[str] = []

        full_text = parsed_pdf.full_text
        chunks = self._chunk_text(full_text)

        logger.info(f"Processing {len(chunks)} chunks from PDF using {self.llm.get_model_name()}")

        all_raw_locations: list[dict] = []
        all_raw_connections: list[dict] = []

        for i, chunk in enumerate(chunks):
            chunk_info = f" (chunk {i + 1}/{len(chunks)})" if len(chunks) > 1 else ""
            try:
                result = self._call_llm(chunk, chunk_info)
                all_raw_locations.extend(result.get("locations", []))
                all_raw_connections.extend(result.get("connections", []))
            except Exception as e:
                error_msg = f"Error processing chunk {i + 1}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)

        # Convert raw data to proper models
        locations = self._build_locations(all_raw_locations, module_id)
        connections = self._build_connections(all_raw_connections, locations)

        duration = time.time() - start_time

        return ModuleParseResult(
            module_id=module_id,
            locations=locations,
            connections=connections,
            raw_text_length=len(full_text),
            pages_processed=parsed_pdf.total_pages,
            parse_duration_seconds=round(duration, 2),
            errors=errors,
        )

    def _build_locations(
        self,
        raw_locations: list[dict],
        module_id: UUID,
    ) -> list[Location]:
        """Convert raw location dicts to Location models."""
        locations = []
        seen_numbers: set[str] = set()

        for raw in raw_locations:
            # Deduplicate by location number
            loc_number = raw.get("number", "")
            if loc_number and loc_number in seen_numbers:
                continue
            if loc_number:
                seen_numbers.add(loc_number)

            location = Location(
                id=uuid4(),
                module_id=module_id,
                name=raw.get("name", "Unknown Location"),
                number=raw.get("number"),
                description=raw.get("description", ""),
                features=raw.get("features", []),
                monsters=raw.get("monsters", []),
                treasure=raw.get("treasure", []),
                traps=raw.get("traps", []),
                npcs=raw.get("npcs", []),
                read_aloud_text=raw.get("read_aloud_text"),
            )
            locations.append(location)

        return locations

    def _build_connections(
        self,
        raw_connections: list[dict],
        locations: list[Location],
    ) -> list[Connection]:
        """Convert raw connection dicts to Connection models."""
        # Build lookup by number and name
        loc_by_number: dict[str, UUID] = {}
        loc_by_name: dict[str, UUID] = {}

        for loc in locations:
            if loc.number:
                loc_by_number[loc.number.lower()] = loc.id
            loc_by_name[loc.name.lower()] = loc.id

        def find_location_id(ref: str) -> UUID | None:
            """Find location ID by number or name reference."""
            ref_lower = ref.lower().strip()
            # Try number first
            if ref_lower in loc_by_number:
                return loc_by_number[ref_lower]
            # Try name
            if ref_lower in loc_by_name:
                return loc_by_name[ref_lower]
            # Try partial match on name
            for name, loc_id in loc_by_name.items():
                if ref_lower in name or name in ref_lower:
                    return loc_id
            return None

        connections = []
        seen: set[tuple[UUID, UUID]] = set()

        for raw in raw_connections:
            from_ref = raw.get("from_location", "")
            to_ref = raw.get("to_location", "")

            from_id = find_location_id(from_ref)
            to_id = find_location_id(to_ref)

            if not from_id or not to_id:
                logger.warning(f"Could not resolve connection: {from_ref} -> {to_ref}")
                continue

            # Deduplicate connections
            key = (from_id, to_id)
            if key in seen:
                continue
            seen.add(key)

            # Parse connection type
            conn_type_str = raw.get("type", "door").lower()
            try:
                conn_type = ConnectionType(conn_type_str)
            except ValueError:
                conn_type = ConnectionType.OTHER

            connection = Connection(
                id=uuid4(),
                from_location_id=from_id,
                to_location_id=to_id,
                connection_type=conn_type,
                description=raw.get("description"),
                is_locked=raw.get("is_locked", False),
                is_hidden=raw.get("is_hidden", False),
                is_one_way=raw.get("is_one_way", False),
            )
            connections.append(connection)

        return connections
