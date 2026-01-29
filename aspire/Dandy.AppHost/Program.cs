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
    .WithEndpoint(port: 7687, targetPort: 7687, name: "bolt");

// PostgreSQL Database
var postgres = builder.AddPostgres("postgres")
    .WithDataVolume("dandy-postgres-data")
    .AddDatabase("dandy");

// Redis Cache
var redis = builder.AddRedis("redis")
    .WithDataVolume("dandy-redis-data");

// Ollama Local LLM (optional - comment out if not using)
var ollama = builder.AddContainer("ollama", "ollama/ollama", "latest")
    .WithDataVolume("dandy-ollama-data", "/root/.ollama")
    .WithEndpoint(port: 11434, targetPort: 11434, name: "api");

// ===========================================
// Application Services
// ===========================================

// Python FastAPI Backend
var backend = builder.AddPythonApp("backend", "../../", "app.main:app")
    .WithHttpEndpoint(port: 8000, env: "PORT")
    .WithEnvironment("NEO4J_URI", neo4j.GetEndpoint("bolt"))
    .WithEnvironment("NEO4J_USER", "neo4j")
    .WithEnvironment("NEO4J_PASSWORD", "password")
    .WithEnvironment("REDIS_URL", redis.GetConnectionString())
    .WithEnvironment("LLM_PROVIDER", "ollama")
    .WithEnvironment("OLLAMA_BASE_URL", ollama.GetEndpoint("api"))
    .WithEnvironment("OLLAMA_MODEL", "llama3.1")
    .WithReference(postgres)
    .WithReference(redis)
    .WaitFor(neo4j)
    .WaitFor(postgres)
    .WaitFor(redis);

// Nuxt Frontend
var frontend = builder.AddNpmApp("frontend", "../../frontend", "dev")
    .WithHttpEndpoint(port: 3000, env: "PORT")
    .WithEnvironment("NUXT_PUBLIC_API_BASE", backend.GetEndpoint("http"))
    .WaitFor(backend);

// ===========================================
// Build and Run
// ===========================================

builder.Build().Run();
