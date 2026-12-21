using PrismYard.Server;
using PrismYard.Server.Economy;
using PrismYard.Server.Identity;
using PrismYard.Server.Moderation;
using PrismYard.Server.Pass;
using PrismYard.Server.Social;

var builder = WebApplication.CreateBuilder(args);
// Request start and finish events include the room path and the player's name in the query.
builder.Logging.AddFilter("Microsoft.AspNetCore.Hosting.Diagnostics", LogLevel.Warning);
if (string.IsNullOrWhiteSpace(builder.Configuration["urls"]))
{
    builder.WebHost.UseUrls("http://127.0.0.1:5201");
}

builder.Services.AddSingleton(new WorldCatalog(builder.Environment.WebRootPath));
builder.Services.AddSingleton(_ => new EconomyStore());
builder.Services.AddSingleton<EconomyService>();
builder.Services.AddSingleton<LocalProfiles>();
PlayerIdentity.AddPlayerIdentity(builder.Services);
builder.Services.AddSingleton<ModerationStore>();
builder.Services.AddSingleton<RankedService>();
builder.Services.AddSingleton<WebPassService>();
builder.Services.AddHostedService<RankedPassRecovery>();
builder.Services.AddSingleton(services =>
{
    var economy = services.GetRequiredService<EconomyService>();
    var moderation = services.GetRequiredService<ModerationStore>();
    var ranked = services.GetRequiredService<RankedService>();
    var pass = services.GetRequiredService<WebPassService>();
    return new RoomDirectory(economy.Read, moderation.IsBanned, moderation.RecordSignal, ranked, pass.RecordCompletedMatch);
});
builder.Services.AddHostedService(services => services.GetRequiredService<RoomDirectory>());

var app = builder.Build();
app.BootstrapConfiguredOwner();
app.UseDefaultFiles();
app.UseStaticFiles();
app.UseWebSockets();
app.UseAuthentication();
app.UseRateLimiter();
app.MapPlayerIdentity();
app.MapAdminEndpoints();
app.MapSocialEndpoints();
app.MapGet("/health", () => Results.Ok(new { status = "ok" }));
app.MapEconomyEndpoints();
app.MapRankedEndpoints();
app.MapWebPass();
app.MapGet("/api/modes", () => Results.Ok(new { platform = MatchPlatforms.Web, modes = ModeCatalog.Modes }));
app.MapGet("/api/worlds", (WorldCatalog catalog) => Results.Ok(new
{
    worlds = catalog.Worlds.Select(world => new
    {
        world.Key, world.Name, world.MapId, world.MapRevision, zone = ZoneCatalog.ForWorld(world.Key), relay = RelayCatalog.ForWorld(world.Key)
    })
}));
app.MapGet("/api/arena", (string? world, WorldCatalog catalog) =>
{
    var layout = catalog.Worlds.FirstOrDefault(candidate => candidate.Key == (world ?? "depot"));
    return layout is null
        ? Results.BadRequest("Unknown world.")
        : Results.Ok(new
        {
            world = layout.Key, layout.Name, layout.HalfSize, layout.Blocks, layout.WalkSurfaces, layout.Rooms, layout.MapId, layout.MapRevision,
            zone = ZoneCatalog.ForWorld(layout.Key), relay = RelayCatalog.ForWorld(layout.Key)
        });
});
// Browsers use extended CONNECT when the secure connection negotiates HTTP/2.
// Both transports enter the same WebSocket, origin and verified-session checks.
string[] socketMethods = [HttpMethods.Get, HttpMethods.Connect];
app.MapMethods("/ws/{room}", socketMethods, GameConnection.HandleAsync);
app.MapMethods("/ws/queue/join", socketMethods, GameConnection.HandleQueueAsync);
app.Run();
