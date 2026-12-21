"""Build the rejected crossing in a fresh scratch directory, without starting a host."""
from pathlib import Path
import shutil
import subprocess


def insert(source, anchor, extra):
    if source.count(anchor) != 1:
        raise ValueError('The steering source has changed. Use the Claylight checkout for this comparison.')
    return source.replace(anchor, extra+anchor)


def build(folder, publication):
    game = Path(__file__).resolve().parents[1]
    source = game/'work/full-game/PrismYard.Server'
    scratch = folder/'apron-src'
    output = folder/'apron-build'
    output.mkdir()
    scratch.mkdir()
    # Keep all edits in new files, on copies of C# and project inputs only.
    for file in source.rglob('*'):
        rel=file.relative_to(source)
        if rel.parts[0] in ('wwwroot','bin','obj') or file.suffix not in ('.cs','.csproj'):
            continue
        (scratch/rel).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(file,scratch/rel)
    path = scratch/'BotRoute.cs'
    text = path.read_text(encoding='utf8')
    text = insert(text, "    private int brakeAt = -1;\n",
                  """    private int apronStart, apronEnd;
""")
    text = insert(text, "        progressAt = now;\n        progressPosition = position;\n",
                  """        apronStart = -1;
        if (avoid < 0)for(int i = 1; i < Cells.Count - 1; i++)
        {
            apronEnd = mesh.ApronExit(Cells, i, busy);
            if (apronEnd > i) { apronStart = i; break; }
        }
""")
    text = insert(text, "            brakeAt = TurnsIntoRun(step) && BlockedAhead(mesh, mesh.Point(Cells[Cursor]), step, ArrivalRadius / 2)\n",
                  """            // Match only an open crossing already in the planned path.
            if (first > 1 && !leavingTurn.HasValue && bot.Grounded &&
                first - 1 == apronStart && apronEnd > Cursor &&
                mesh.CanWalk(position, mesh.Point(Cells[apronEnd])))
            {
                Cursor = apronEnd;
                step = Cells[Cursor] - Cells[Cursor - 1];
            }
""")
    path.write_text(text,encoding='utf8')
    path = scratch/'BotNavigationMesh.cs'
    text = path.read_text(encoding='utf8')
    text = insert(text, "    internal bool CanWalk(BotPoint a, BotPoint b)\n",
                  """    // The open apron at Breakwater has a diagonal crossing between two grid
    // anchors. Keep the planner's cells for reservations and only smooth a
    // route which crosses the full apron without a detour.
    internal int ApronExit(List<int> cells, int start, IReadOnlySet<int> busy)
    {
        if (world.Key != "harbor") return -1;
        var entry = new BotPoint(-10.8, 10);
        var exit = new BotPoint(-8.4, 7.6);
        var from = Point(cells[start]);
        if (from.Distance(exit) < LimitTolerance) (entry, exit) = (exit, entry);
        if (from.Distance(entry) >= LimitTolerance) return -1;
        for (var i = start + 1; i < cells.Count - 1; i++)
        {
            var p = Point(cells[i]);
            var prev = Point(cells[i - 1]);
            if (p.Distance(exit) >= prev.Distance(exit) ||
                Math.Abs((p.X - entry.X) + (p.Z - entry.Z)) > 2 * Cell + LimitTolerance) break;
            if (p.Distance(exit) >= LimitTolerance) continue;
            if (!CanWalk(entry, exit)) break;
            foreach (var other in busy)
            {
                var b = Point(other);
                if (b.X is >= -11.6 and <= -7.6 && b.Z is >= 6.8 and <= 10.8) return -1;
            }
            return i;
        }
        return -1;
    }

""")
    path.write_text(text,encoding='utf8')
    project=scratch/'PrismYard.Server.csproj'
    pricing=game.parent/'finance/shop-usd-v1.json'
    subprocess.run(['dotnet','build',project,'-c','Release','-o',output,
                    f'-p:CheckoutPricingFile={pricing}','-v:q'],check=True)
    shutil.copytree(publication/'wwwroot',output/'wwwroot',ignore=shutil.ignore_patterns('*.br','*.gz'))
    return output
