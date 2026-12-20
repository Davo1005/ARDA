"""Apply the existing occupied Kestrel shot matrix to the two Cloudbell builds."""
import json
from pathlib import Path
import subprocess
import sys

QA = Path(__file__).resolve().parent
WORLD = 'cloudbell-conservatory'


def test(before, after, work):
    # Keep the original C# controls, reference types and isolated package loader.
    # Only substitute the world constant in the scratch copy of the QA fixture.
    runner = work / 'shots'
    runner.mkdir(parents=True, exist_ok=True)
    source = (QA/'BotNavigationChecks/KestrelRoomDamage.cs').read_text('utf-8-sig')
    key = 'const string WorldKey = "kestrel-cableway";'
    assert source.count(key) == 1
    code = source.replace(key, f'const string WorldKey = "{WORLD}";')
    (runner/'Matrix.cs').write_text(code, encoding='utf-8')
    (runner/'Program.cs').write_text('return KestrelRoomDamage.Write(args[0],args[1],args[2]) ? 0 : 1;\n',
                                     encoding='utf-8')
    template = (QA/'fernspring_edges.csproj').read_text('utf-8-sig')
    project = runner/'Matrix.csproj'
    project.write_text(template.replace('fernspring_edges.cs', 'Program.cs;Matrix.cs'), encoding='utf-8')
    subprocess.run(['dotnet', 'build', project, '-c', 'Release', '--artifacts-path', runner/'artifacts',
                    '-o', runner/'bin', f'-p:GameDir={before}', '-v:q'], check=True)
    output = work/'damage.json'
    subprocess.run(['dotnet', runner/'bin/BotNavigationChecks.dll', before, after, output], check=True)
    data = json.loads(output.read_bytes())
    a, b = data['before'], data['after']
    assert data['world'] == WORLD and a['acceptedShots'] == b['acceptedShots'] == 55_808
    assert a['damage'] == b['damage'] and a['byShooterAndVictim'] == b['byShooterAndVictim']
    print('All 55,808 shots paired,', a['damagingShots'], 'damage events per build')


if __name__ == '__main__':
    if len(sys.argv) != 4 or not __debug__:
        raise SystemExit('python game/qa/frond_regression_shots.py BEFORE AFTER SCRATCH')
    test(*(Path(name).resolve() for name in sys.argv[1:]))
