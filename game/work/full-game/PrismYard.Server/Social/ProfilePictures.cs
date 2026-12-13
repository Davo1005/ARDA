namespace PrismYard.Server.Social;

internal static class ProfilePictures
{
    private const int MaxUploadSize = 2 * 1024 * 1024;

    internal static void Map(RouteGroupBuilder social, SocialStore store)
    {
        Directory.CreateDirectory(store.AvatarDirectory);
        social.MapPut("/me/avatar", (HttpContext context, CancellationToken token) => UploadAsync(context, store, token));
        social.MapDelete("/me/avatar", (HttpContext context) => Replace(context, store, null));
        social.MapGet("/profiles/{target}/avatar/{version}", (HttpContext context, string target, string version) =>
        {
            var state = store.Read();
            var caller = ProfileEndpoints.Identity(context);
            var picture = state.Card(target);
            if (picture.Avatar != "custom" || picture.ImageVersion != version ||
                (caller != target && (!picture.AvatarPublic || state.Blocked(caller, target))))
            {
                return Results.NotFound();
            }
            try
            {
                context.Response.Headers.XContentTypeOptions = "nosniff";
                // A concurrent replacement may unlink the previous file while an authorized response is streaming it.
                var stream = new FileStream(ImagePath(store, picture.ImageVersion), FileMode.Open, FileAccess.Read,
                    FileShare.Read | FileShare.Delete);
                return Results.File(stream, "image/png");
            }
            catch (FileNotFoundException)
            {
                return Results.NotFound();
            }
        });
    }

    private static async Task<IResult> UploadAsync(HttpContext context, SocialStore store, CancellationToken token)
    {
        var media = context.Request.ContentType?.Split(';')[0].Trim().ToLowerInvariant();
        if (media is not ("image/png" or "image/jpeg"))
        {
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);
        }
        if (context.Request.ContentLength > MaxUploadSize)
        {
            return Results.StatusCode(StatusCodes.Status413PayloadTooLarge);
        }
        var version = Guid.NewGuid().ToString("N");
        var destination = ImagePath(store, version);
        var input = Path.Combine(store.AvatarDirectory, version + ".upload");
        try
        {
            await using (var stream = new FileStream(input, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            {
                var buffer = new byte[16384];
                int received;
                while ((received = await context.Request.Body.ReadAsync(buffer, token)) > 0)
                {
                    if (stream.Length + received > MaxUploadSize)
                    {
                        return Results.StatusCode(StatusCodes.Status413PayloadTooLarge);
                    }
                    await stream.WriteAsync(buffer.AsMemory(0, received), token);
                }
            }
            try
            {
                AvatarDecoder.WritePreview(input, media, destination);
            }
            catch (InvalidDataException)
            {
                return Results.BadRequest(new { error = "Choose a valid PNG or JPEG of up to 2048 pixels per side." });
            }
            return Replace(context, store, version);
        }
        finally
        {
            File.Delete(input);
            // Remove an incomplete preview if decoding or the profile update failed.
            if (store.Read().Card(ProfileEndpoints.Identity(context)).ImageVersion != version)
            {
                File.Delete(destination);
            }
        }
    }

    private static IResult Replace(HttpContext context, SocialStore store, string? version)
    {
        var id = ProfileEndpoints.Identity(context);
        string? previous = null;
        var result = store.Update(state =>
        {
            var profile = state.Card(id);
            previous = profile.ImageVersion;
            state.Profiles[id] = profile with
            {
                Avatar = version is null ? "none" : "custom",
                AvatarPublic = version != null && profile.AvatarPublic && ProfileEndpoints.Verified(context),
                ImageVersion = version
            };
            return ProfileEndpoints.Self(state, id);
        });
        if (previous != null)
        {
            File.Delete(ImagePath(store, previous));
        }
        return result;
    }

    private static string ImagePath(SocialStore store, string version) => Path.Combine(store.AvatarDirectory, version + ".png");
}
