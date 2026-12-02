using Rhino;
using Rhino.Commands;
using Rhino.Input;
using Rhino.Input.Custom;

namespace RhinoMcpBridge.Commands;

#if NET8_0_OR_GREATER
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
#endif
public sealed class OdStartCommand : Command
{
    public override string EnglishName => "odstart";

    protected override Result RunCommand(RhinoDoc doc, RunMode mode)
    {
        int port = 0;
        var option = new OptionInteger(0, 0, 65535);
        using var input = new GetOption();
        input.SetCommandPrompt("OpenDesign bridge port (0 = automatic)");
        input.AcceptNothing(true);
        input.AcceptNumber(true, true);
        input.AddOptionInteger("Port", ref option);
        while (true)
        {
            var result = input.Get();
            if (result == GetResult.Option)
                continue;
            if (result == GetResult.Number)
            {
                var number = input.Number();
                if (number < 0 || number > 65535 || number != Math.Floor(number))
                {
                    RhinoApp.WriteLine($"{number} is not a valid port.");
                    return Result.Failure;
                }
                port = (int)number;
                break;
            }
            if (result == GetResult.Nothing)
            {
                port = option.CurrentValue;
                break;
            }
            return Result.Cancel;
        }

        return BridgeOperations.Print(new(EnglishName, port), doc);
    }
}

#if NET8_0_OR_GREATER
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
#endif
public sealed class OdStopCommand : Command
{
    public override string EnglishName => "odstop";

    protected override Result RunCommand(RhinoDoc doc, RunMode mode) => BridgeOperations.Print(new(EnglishName), doc);
}

#if NET8_0_OR_GREATER
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
#endif
public sealed class OdStatusCommand : Command
{
    public override string EnglishName => "odstatus";
    protected override Result RunCommand(RhinoDoc doc, RunMode mode) => BridgeOperations.Print(new(EnglishName), doc);
}

#if NET8_0_OR_GREATER
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
#endif
public sealed class OdVersionCommand : Command
{
    public override string EnglishName => "odversion";
    protected override Result RunCommand(RhinoDoc doc, RunMode mode) => BridgeOperations.Print(new(EnglishName), doc);
}
