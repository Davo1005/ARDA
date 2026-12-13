using System.Runtime.InteropServices;

namespace PrismYard.Server.Social;

// The Windows game host provides GDI+. Repaint decoded pixels into a new image so original metadata is never served.
internal static class AvatarDecoder
{
    private static readonly Guid Png = new("b96b3caf-0728-11d3-9d7b-0000f81ef32e");
    private static readonly Guid Jpeg = new("b96b3cae-0728-11d3-9d7b-0000f81ef32e");
    private static readonly Guid PngEncoder = new("557cf406-1a04-11d3-9a73-0000f81ef32e");

    internal static void WritePreview(string input, string media, string output)
    {
        var startup = new Startup { Version = 1 };
        Check(GdiplusStartup(out var session, in startup, 0));
        nint source = 0, preview = 0, canvas = 0;
        try
        {
            Check(GdipLoadImageFromFile(input, out source));
            Check(GdipGetImageRawFormat(source, out var format));
            Check(GdipGetImageWidth(source, out var width));
            Check(GdipGetImageHeight(source, out var height));
            if (format != (media == "image/png" ? Png : Jpeg) || width is < 1 or > 2048 || height is < 1 or > 2048)
            {
                throw new InvalidDataException("Unsupported picture format or dimensions.");
            }
            var scale = Math.Min(1d, 256d / Math.Max(width, height));
            var targetWidth = Math.Max(1, (int)Math.Round(width * scale));
            var targetHeight = Math.Max(1, (int)Math.Round(height * scale));
            Check(GdipCreateBitmapFromScan0(targetWidth, targetHeight, 0, 0x26200A, 0, out preview));
            Check(GdipGetImageGraphicsContext(preview, out canvas));
            Check(GdipDrawImageRectI(canvas, source, 0, 0, targetWidth, targetHeight));
            GdipDeleteGraphics(canvas);
            canvas = 0;
            Check(GdipSaveImageToFile(preview, output, in PngEncoder, 0));
        }
        finally
        {
            if (canvas != 0) GdipDeleteGraphics(canvas);
            if (preview != 0) GdipDisposeImage(preview);
            if (source != 0) GdipDisposeImage(source);
            GdiplusShutdown(session);
        }
    }

    private static void Check(int status)
    {
        if (status != 0)
        {
            throw new InvalidDataException($"Decoding the profile picture failed with image status {status}.");
        }
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct Startup
    {
        public uint Version;
        public nint DebugCallback;
        public int SuppressThread;
        public int SuppressCodecs;
    }

    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdiplusStartup(out nint token, in Startup setup, nint output);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern void GdiplusShutdown(nint token);
    [DllImport("gdiplus", ExactSpelling = true, CharSet = CharSet.Unicode)] private static extern int GdipLoadImageFromFile(string path, out nint image);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipGetImageRawFormat(nint image, out Guid format);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipGetImageWidth(nint image, out uint width);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipGetImageHeight(nint image, out uint height);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipCreateBitmapFromScan0(int width, int height, int stride, int format, nint scan, out nint image);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipGetImageGraphicsContext(nint image, out nint graphics);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipDrawImageRectI(nint graphics, nint image, int x, int y, int width, int height);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipDeleteGraphics(nint graphics);
    [DllImport("gdiplus", ExactSpelling = true)] private static extern int GdipDisposeImage(nint image);
    [DllImport("gdiplus", ExactSpelling = true, CharSet = CharSet.Unicode)] private static extern int GdipSaveImageToFile(nint image, string file, in Guid encoder, nint parameters);
}
