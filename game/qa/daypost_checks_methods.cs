// Compare the methods in two .NET 10 publications without loading either server.
using System;
using System.IO;
using System.Reflection.Metadata;
using System.Reflection.PortableExecutable;
using System.Security.Cryptography;

if (args.Length != 2) throw new ArgumentException("Supply the before and after publication folders.");
var first = Methods(args[0]);
var last = Methods(args[1]);
if (first != last || first.bodies == 0)
    throw new InvalidDataException($"Different method records {first} / {last}");
Console.WriteLine($"{last.bodies} method bodies matched, SHA256 {last.digest}");

static (int bodies, string digest) Methods(string folder)
{
    using var input = File.OpenRead(Path.Combine(folder, "PrismYard.Server.dll"));
    using var image = new PEReader(input);
    var metadata = image.GetMetadataReader();
    using var bytes = new MemoryStream();
    using var output = new BinaryWriter(bytes);
    int bodies = 0;
    foreach (var handle in metadata.MethodDefinitions)
    {
        var method = metadata.GetMethodDefinition(handle);
        var owner = metadata.GetTypeDefinition(method.GetDeclaringType());
        output.Write(metadata.GetString(owner.Namespace));
        output.Write(metadata.GetString(owner.Name));
        output.Write(metadata.GetString(method.Name));
        var signature = metadata.GetBlobBytes(method.Signature);
        output.Write(signature.Length);
        output.Write(signature);
        int address = method.RelativeVirtualAddress;
        int length = address == 0 ? 0 : image.GetMethodBody(address).Size;
        output.Write(length);
        if (length == 0) continue;
        output.Write(image.GetSectionData(address).GetContent(0, length).AsSpan());
        bodies++;
    }
    output.Flush();
    return (bodies, Convert.ToHexString(SHA256.HashData(bytes.ToArray())).ToLowerInvariant());
}
