using System.Diagnostics;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;
using System.Security.Cryptography;
using System.Text.Json;

// Include method headers, locals tokens, IL and exception handlers together.
static object Measure(string filename)
{
    using var stream = File.OpenRead(filename);
    var assembly = Convert.ToHexStringLower(SHA256.HashData(stream));
    stream.Position = 0;
    using var pe = new PEReader(stream);
    var metadata = pe.GetMetadataReader();
    using var digest = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
    int bodies = 0;
    int bytes = 0;
    foreach (var handle in metadata.MethodDefinitions)
    {
        var method = metadata.GetMethodDefinition(handle);
        digest.AppendData(BitConverter.GetBytes(MetadataTokens.GetToken(handle)));
        digest.AppendData(BitConverter.GetBytes(MetadataTokens.GetToken(method.GetDeclaringType())));
        digest.AppendData(BitConverter.GetBytes((int)method.Attributes));
        digest.AppendData(BitConverter.GetBytes((int)method.ImplAttributes));
        digest.AppendData(metadata.GetBlobBytes(method.Signature));
        digest.AppendData(System.Text.Encoding.UTF8.GetBytes(metadata.GetString(method.Name)));
        var rva = method.RelativeVirtualAddress;
        if (rva == 0) continue;
        var size = pe.GetMethodBody(rva).Size;
        digest.AppendData(BitConverter.GetBytes(size));
        digest.AppendData(pe.GetSectionData(rva).GetContent(0, size).AsSpan());
        bodies++;
        bytes += size;
    }
    var directory = pe.PEHeaders.CorHeader!.ResourcesDirectory;
    var resources = pe.GetSectionData(directory.RelativeVirtualAddress).GetContent(0, directory.Size);
    return new {
        assembly,
        version = FileVersionInfo.GetVersionInfo(filename).ProductVersion,
        definitions = metadata.MethodDefinitions.Count,
        bodies, bytes,
        methods = Convert.ToHexStringLower(digest.GetHashAndReset()),
        resources = Convert.ToHexStringLower(SHA256.HashData(resources.AsSpan()))
    };
}

File.WriteAllBytes(args[2], JsonSerializer.SerializeToUtf8Bytes(new[] { Measure(args[0]), Measure(args[1]) }));
