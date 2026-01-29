using Aspire.Hosting;

var builder = DistributedApplication.CreateBuilder(args);

// ===========================================
// Infrastructure Services
// ===========================================

// Neo4j Graph Database
var neo4j = builder.AddContainer("neo4j", "neo4j", "5-community")
    .WithEnvironment("NEO4J_AUTH", "neo4j/password")
    .WithEnvironment("NEO4J_PLUGINS", "[\"apoc\"]")
    .WithHttpEndpoint(port: 7474, targetPort: 7474, name: "browser")
    .WithEndpoint(port: 7687, targetPort: 7687, name: "bolt")
    .WithLifetime(ContainerLifetime.Persistent);

// PostgreSQL Database
var postgres = builder.AddPostgres("postgres")
    .WithDataVolume("dandy-postgres-data")
    .WithLifetime(ContainerLifetime.Persistent);

var postgresDb = postgres.AddDatabase("dandy");

// Redis Cache
var redis = builder.AddRedis("redis")
    .WithDataVolume("dandy-redis-data")
    .WithLifetime(ContainerLifetime.Persistent);

// Ollama Local LLM
var ollama = builder.AddContainer("ollama", "ollama/ollama", "latest")
    .WithDataVolume("dandy-ollama-data", "/root/.ollama")
    .WithHttpEndpoint(port: 11434, targetPort: 11434, name: "api")
    .WithLifetime(ContainerLifetime.Persistent);

// ===========================================
// Application Services
// ===========================================

// Python FastAPI Backend (using Aspire 13.1 AddUvicornApp)
var backend = builder.AddUvicornApp("backend", "../../", "app.main:app")
    .WithHttpEndpoint(port: 8000, name: "http")
    .WithUv()  // Use uv for fast dependency management
    .WithEnvironment("NEO4J_URI", neo4j.GetEndpoint("bolt"))
    .WithEnvironment("NEO4J_USER", "neo4j")
    .WithEnvironment("NEO4J_PASSWORD", "password")
    .WithEnvironment("POSTGRES_URI", postgresDb.Resource.ConnectionStringExpression)
    .WithEnvironment("REDIS_URL", redis.Resource.ConnectionStringExpression)
    .WithEnvironment("LLM_PROVIDER", "ollama")
    .WithEnvironment("OLLAMA_BASE_URL", ollama.GetEndpoint("api"))
    .WithEnvironment("OLLAMA_MODEL", "llama3.1")
    .WithReference(postgresDb)
    .WithReference(redis)
    .WaitFor(neo4j)
    .WaitFor(postgresDb)
    .WaitFor(redis)
    .WaitFor(ollama);

// Nuxt Frontend (using Aspire 13.1 Node.js hosting)
var frontend = builder.AddNpmApp("frontend", "../../frontend", "dev")
    .WithHttpEndpoint(port: 3000, name: "http", env: "PORT")
    .WithEnvironment("NUXT_PUBLIC_API_BASE", backend.GetEndpoint("http"))
    .WaitFor(backend);

// ===========================================
// Build and Run
// ===========================================

builder.Build().Run();
