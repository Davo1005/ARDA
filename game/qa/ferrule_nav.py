"""Scratch-only Frostwheel route experiments. See ferrule/routes for the reproduction."""
import argparse
import gzip
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

QA = Path(__file__).resolve().parent
ROOT = QA.parents[1]
SOURCE = ROOT / "game/work/full-game/PrismYard.Server"
ARCHIVE = ROOT / "game/verification/arda-worlds"
WORK = ROOT / ".local-check/ferrule-nav"


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Review changed probe anchor " + old)
    return text.replace(old, new)


def variant(text):
    text = replace(text, "private bool reuseAnchor;", """private bool reuseAnchor;
    private int firstRun;""")
    text = replace(text, "turnTarget = null;\n        Cursor = 0;", """turnTarget = null;
        firstRun = 0;
        Cursor = 0;""")
    text = replace(text, "if (offset == 0 || mesh.CanWalk(position, end)) continue;", """firstRun = Cursor;
            if (offset == 0 || mesh.CanWalk(position, end)) continue;""")
    text = replace(text, """Cursor = first;
            var next = mesh.Point(Cells[first]);""", """var next = mesh.Point(Cells[first]);
            if (Cursor + 1 < Cells.Count && !mesh.CanWalk(position, next))
            {
                var parallel = alongX ? end with { Z = position.Z } : end with { X = position.X };
                if (parallel.Distance(end) < ArrivalRadius && mesh.CanWalk(position, parallel)
                    && mesh.CanWalk(parallel, end) && mesh.CanWalk(parallel, mesh.Point(Cells[Cursor+1])))
                    continue;
            }
            firstRun = 0;
            Cursor = first;""")
    return replace(text, "var waypoint = turnTarget ?? mesh.Point(Cells[Cursor]);", """var waypoint = turnTarget ?? mesh.Point(Cells[Cursor]);
        // Re-evaluate from actual feet while the first run is blocked. The
        // waypoint used for cursor advancement is always the real grid cell.
        if (firstRun != 0 && Cursor == firstRun && Cursor + 1 < Cells.Count)
        {
            var alongX = Math.Abs(Cells[Cursor] - Cells[Cursor-1]) == 1;
            var inward = alongX ? position with { Z = waypoint.Z } : position with { X = waypoint.X };
            var parallel = alongX ? waypoint with { Z = position.Z } : waypoint with { X = position.X };
            if (position != inward && !mesh.CanWalk(position, inward)
                && mesh.CanWalk(position, parallel) && mesh.CanWalk(parallel, waypoint)
                && mesh.CanWalk(parallel, mesh.Point(Cells[Cursor+1])))
                waypoint = parallel;
        }""")


def run(*args):
    subprocess.run([str(x) for x in args], check=True, cwd=ROOT)


def build(publication):
    src = WORK / "src"
    target = WORK / "variant"
    shutil.copytree(SOURCE, src, ignore=shutil.ignore_patterns("bin", "obj", "wwwroot"), dirs_exist_ok=True)
    shutil.copytree(publication, target, ignore=shutil.ignore_patterns("*.br", "*.gz"), dirs_exist_ok=True)
    code = src / "BotRoute.cs"
    text = variant(code.read_text(encoding="utf-8-sig"))
    code.write_text(text,encoding="utf-8")
    run("dotnet","build",src/"PrismYard.Server.csproj","-c","Release","-o",target,
        "--artifacts-path",WORK/"obj","-p:CheckoutPricingFile="+str(ROOT/"finance/shop-usd-v1.json"),"-v:q")


def driver():
    # Keep the original axis fixture as the source of movement, deck and grid.
    code=(QA/'spokeguard_axis.cs').read_text()
    code=replace(code,'foreach (var hz', '''foreach (string look in new[]{"travel","fixed","back","swing"})
    foreach (var hz''')
    code=replace(code,'int cursor=0, tick=0, contacts=bot.WallContactSequence;', '''int cursor=0, tick=0, contacts=bot.WallContactSequence;
        int turn=-1, wall=-1;
        double maxSpeed=0, maxOffset=0;
        var trace=new List<object>();''')
    code=replace(code,'route.Steer(bot,mesh,TimeSpan.FromSeconds((double)tick/hz),null);','''double? yaw=look switch {
                "fixed"=>Math.PI/4, "back"=>(swap?-Math.PI/2:Math.PI),
                "swing"=>Math.Sin((double)tick/hz*6)*Math.PI, _=>(double?)null };
            var before=BotPoint.At(bot);
            route.Steer(bot,mesh,TimeSpan.FromSeconds((double)tick/hz),yaw);
            if(yaw.HasValue&&bot.Yaw!=yaw)throw new Exception("Look direction");
            if(route.Cells.Count>0&&!route.Cells.SequenceEqual(cells))throw new Exception("Unexpected plan change");
            if(route.Cursor==cells.Length-1&&turn==-1)turn=tick;''')
    code=replace(code,'bot.Move(1d/hz,world);','''bot.Move(1d/hz,world);
            var current=BotPoint.At(bot);
            maxSpeed=Math.Max(maxSpeed,current.Distance(before)*hz);
            if(turn<0)maxOffset=Math.Max(maxOffset,Math.Abs((swap?bot.Z:bot.X)-17.2));
            if(wall<0&&bot.WallContactSequence!=contacts)wall=tick;
            if(look=="travel"&&mm==74&&drift==1)
                trace.Add(new {tick,route.Cursor,bot.X,bot.Z,bot.Yaw,bot.WallContactSequence});''')
    code=replace(code,'axis=swap?', 'look,cells,trace,turn,wall,maxSpeed,maxOffset,axis=swap?')
    tmp=WORK/'probe'
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp/'spokeguard_axis.cs').write_text(code)
    shutil.copy2(QA/'spokeguard_axis.csproj',tmp)
    return tmp/'spokeguard_axis.csproj'


def compile_runner(project, name, publication):
    folder=WORK/name
    run("dotnet","build",project,"-c","Release","-o",folder/"bin",
        "--artifacts-path",folder/"obj","-p:GameDir="+str(publication),"-v:q")


def probe(label, publication):
    # The runner is linked to the DLL inside this exact publication.
    for name, project in [('seats',QA/'goldspoke_nav.csproj'), ('facing',driver())]:
        folder=WORK/name/'bin'
        if not (folder/'BotNavigationChecks.dll').is_file():
            compile_runner(project,name,publication)
        shutil.copy2(publication/'PrismYard.Server.dll',folder)
        args=['normal'] if name=='seats' else []
        run('dotnet',folder/'BotNavigationChecks.dll',publication,WORK/(label+'-'+name+'.json'),*args)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=("build","original","live","experimental"))
    parser.add_argument("game",type=Path)
    options=parser.parse_args()
    if options.mode=='build':
        build(options.game.resolve())
    else:
        probe(options.mode,options.game.resolve())
