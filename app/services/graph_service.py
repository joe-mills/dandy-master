"""Neo4j graph database service for managing locations and connections."""

import logging
from uuid import UUID

from neo4j import AsyncSession

from app.core.database import get_neo4j_session
from app.models.schemas import Campaign, Connection, Location, Module

logger = logging.getLogger(__name__)


class GraphService:
    """Service for managing the location graph in Neo4j."""

    async def create_campaign(self, campaign: Campaign) -> Campaign:
        """Create a campaign node in the graph."""
        async with get_neo4j_session() as session:
            await session.run(
                """
                CREATE (c:Campaign {
                    id: $id,
                    name: $name,
                    description: $description,
                    system: $system,
                    created_at: datetime($created_at)
                })
                """,
                id=str(campaign.id),
                name=campaign.name,
                description=campaign.description,
                system=campaign.system,
                created_at=campaign.created_at.isoformat(),
            )
        return campaign

    async def get_campaign(self, campaign_id: UUID) -> dict | None:
        """Get a campaign by ID."""
        async with get_neo4j_session() as session:
            result = await session.run(
                """
                MATCH (c:Campaign {id: $id})
                RETURN c
                """,
                id=str(campaign_id),
            )
            record = await result.single()
            if record:
                return dict(record["c"])
            return None

    async def list_campaigns(self) -> list[dict]:
        """List all campaigns."""
        async with get_neo4j_session() as session:
            result = await session.run(
                """
                MATCH (c:Campaign)
                RETURN c
                ORDER BY c.created_at DESC
                """
            )
            records = await result.data()
            return [dict(r["c"]) for r in records]

    async def create_module(self, module: Module) -> Module:
        """Create a module node linked to a campaign."""
        async with get_neo4j_session() as session:
            await session.run(
                """
                MATCH (c:Campaign {id: $campaign_id})
                CREATE (m:Module {
                    id: $id,
                    name: $name,
                    description: $description,
                    file_path: $file_path,
                    parse_status: $parse_status,
                    created_at: datetime($created_at),
                    campaign_id: $campaign_id
                })
                CREATE (c)-[:HAS_MODULE]->(m)
                """,
                id=str(module.id),
                campaign_id=str(module.campaign_id),
                name=module.name,
                description=module.description,
                file_path=module.file_path,
                parse_status=module.parse_status,
                created_at=module.created_at.isoformat(),
            )
        return module

    async def update_module_status(
        self,
        module_id: UUID,
        status: str,
        location_count: int = 0,
        connection_count: int = 0,
    ) -> None:
        """Update module parsing status."""
        async with get_neo4j_session() as session:
            await session.run(
                """
                MATCH (m:Module {id: $id})
                SET m.parse_status = $status,
                    m.location_count = $location_count,
                    m.connection_count = $connection_count
                """,
                id=str(module_id),
                status=status,
                location_count=location_count,
                connection_count=connection_count,
            )

    async def get_module(self, module_id: UUID) -> dict | None:
        """Get a module by ID."""
        async with get_neo4j_session() as session:
            result = await session.run(
                """
                MATCH (m:Module {id: $id})
                RETURN m
                """,
                id=str(module_id),
            )
            record = await result.single()
            if record:
                return dict(record["m"])
            return None

    async def create_location(self, location: Location) -> Location:
        """Create a location node linked to a module."""
        async with get_neo4j_session() as session:
            await session.run(
                """
                MATCH (m:Module {id: $module_id})
                CREATE (l:Location {
                    id: $id,
                    module_id: $module_id,
                    name: $name,
                    number: $number,
                    description: $description,
                    features: $features,
                    monsters: $monsters,
                    treasure: $treasure,
                    traps: $traps,
                    npcs: $npcs,
                    read_aloud_text: $read_aloud_text,
                    created_at: datetime($created_at)
                })
                CREATE (m)-[:HAS_LOCATION]->(l)
                """,
                id=str(location.id),
                module_id=str(location.module_id),
                name=location.name,
                number=location.number,
                description=location.description,
                features=location.features,
                monsters=location.monsters,
                treasure=location.treasure,
                traps=location.traps,
                npcs=location.npcs,
                read_aloud_text=location.read_aloud_text,
                created_at=location.created_at.isoformat(),
            )
        return location

    async def create_locations_batch(self, locations: list[Location]) -> None:
        """Create multiple location nodes in a single transaction."""
        async with get_neo4j_session() as session:
            for location in locations:
                await session.run(
                    """
                    MATCH (m:Module {id: $module_id})
                    CREATE (l:Location {
                        id: $id,
                        module_id: $module_id,
                        name: $name,
                        number: $number,
                        description: $description,
                        features: $features,
                        monsters: $monsters,
                        treasure: $treasure,
                        traps: $traps,
                        npcs: $npcs,
                        read_aloud_text: $read_aloud_text,
                        created_at: datetime()
                    })
                    CREATE (m)-[:HAS_LOCATION]->(l)
                    """,
                    id=str(location.id),
                    module_id=str(location.module_id),
                    name=location.name,
                    number=location.number,
                    description=location.description,
                    features=location.features,
                    monsters=location.monsters,
                    treasure=location.treasure,
                    traps=location.traps,
                    npcs=location.npcs,
                    read_aloud_text=location.read_aloud_text,
                )

    async def create_connection(self, connection: Connection) -> Connection:
        """Create a connection (edge) between two locations."""
        async with get_neo4j_session() as session:
            await session.run(
                """
                MATCH (from:Location {id: $from_id})
                MATCH (to:Location {id: $to_id})
                CREATE (from)-[c:CONNECTS_TO {
                    id: $id,
                    connection_type: $connection_type,
                    description: $description,
                    is_locked: $is_locked,
                    is_hidden: $is_hidden,
                    is_one_way: $is_one_way,
                    notes: $notes
                }]->(to)
                """,
                id=str(connection.id),
                from_id=str(connection.from_location_id),
                to_id=str(connection.to_location_id),
                connection_type=connection.connection_type.value,
                description=connection.description,
                is_locked=connection.is_locked,
                is_hidden=connection.is_hidden,
                is_one_way=connection.is_one_way,
                notes=connection.notes,
            )

            # If not one-way, create reverse connection
            if not connection.is_one_way:
                await session.run(
                    """
                    MATCH (from:Location {id: $from_id})
                    MATCH (to:Location {id: $to_id})
                    CREATE (to)-[c:CONNECTS_TO {
                        id: $id,
                        connection_type: $connection_type,
                        description: $description,
                        is_locked: $is_locked,
                        is_hidden: $is_hidden,
                        is_one_way: false,
                        notes: $notes
                    }]->(from)
                    """,
                    id=str(connection.id) + "-reverse",
                    from_id=str(connection.from_location_id),
                    to_id=str(connection.to_location_id),
                    connection_type=connection.connection_type.value,
                    description=connection.description,
                    is_locked=connection.is_locked,
                    is_hidden=connection.is_hidden,
                    notes=connection.notes,
                )

        return connection

    async def create_connections_batch(self, connections: list[Connection]) -> None:
        """Create multiple connections in a single transaction."""
        for connection in connections:
            await self.create_connection(connection)

    async def get_module_locations(self, module_id: UUID) -> list[dict]:
        """Get all locations for a module."""
        async with get_neo4j_session() as session:
            result = await session.run(
                """
                MATCH (m:Module {id: $module_id})-[:HAS_LOCATION]->(l:Location)
                RETURN l
                ORDER BY l.number, l.name
                """,
                module_id=str(module_id),
            )
            records = await result.data()
            return [dict(r["l"]) for r in records]

    async def get_module_connections(self, module_id: UUID) -> list[dict]:
        """Get all connections for a module."""
        async with get_neo4j_session() as session:
            result = await session.run(
                """
                MATCH (m:Module {id: $module_id})-[:HAS_LOCATION]->(from:Location)
                MATCH (from)-[c:CONNECTS_TO]->(to:Location)
                WHERE to.module_id = $module_id
                RETURN from.name as from_name, from.number as from_number,
                       to.name as to_name, to.number as to_number,
                       c.connection_type as type, c.is_locked as is_locked,
                       c.is_hidden as is_hidden
                """,
                module_id=str(module_id),
            )
            records = await result.data()
            return records

    async def get_location_graph(self, module_id: UUID) -> dict:
        """
        Get the full location graph for visualization.

        Returns nodes and edges in a format suitable for graph visualization.
        """
        async with get_neo4j_session() as session:
            # Get all locations as nodes
            nodes_result = await session.run(
                """
                MATCH (m:Module {id: $module_id})-[:HAS_LOCATION]->(l:Location)
                RETURN l.id as id, l.name as label, l.number as number,
                       l.description as description,
                       size(l.monsters) > 0 as has_monsters,
                       size(l.treasure) > 0 as has_treasure,
                       size(l.traps) > 0 as has_traps
                """,
                module_id=str(module_id),
            )
            nodes = await nodes_result.data()

            # Get all connections as edges
            edges_result = await session.run(
                """
                MATCH (m:Module {id: $module_id})-[:HAS_LOCATION]->(from:Location)
                MATCH (from)-[c:CONNECTS_TO]->(to:Location)
                WHERE to.module_id = $module_id AND NOT c.is_one_way
                RETURN DISTINCT
                    from.id as source,
                    to.id as target,
                    c.connection_type as type,
                    c.is_locked as is_locked,
                    c.is_hidden as is_hidden
                """,
                module_id=str(module_id),
            )
            edges = await edges_result.data()

        return {
            "nodes": nodes,
            "edges": edges,
        }

    async def find_path(
        self,
        from_location_id: UUID,
        to_location_id: UUID,
        avoid_hidden: bool = True,
    ) -> list[dict]:
        """Find shortest path between two locations."""
        async with get_neo4j_session() as session:
            where_clause = "WHERE NOT r.is_hidden" if avoid_hidden else ""

            result = await session.run(
                f"""
                MATCH path = shortestPath(
                    (from:Location {{id: $from_id}})-[r:CONNECTS_TO*]-(to:Location {{id: $to_id}})
                )
                {where_clause}
                RETURN [n IN nodes(path) | {{id: n.id, name: n.name, number: n.number}}] as locations,
                       [r IN relationships(path) | {{type: r.connection_type, is_locked: r.is_locked}}] as connections
                """,
                from_id=str(from_location_id),
                to_id=str(to_location_id),
            )
            record = await result.single()
            if record:
                return {
                    "locations": record["locations"],
                    "connections": record["connections"],
                }
            return {"locations": [], "connections": []}
