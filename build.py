from _build_support import *
import xml.etree.ElementTree as ET

android = SDK/'platforms/android-36/android.jar'
version = '37.0.0'
api = xposed()
classes, dex = BUILD/'classes', BUILD/'dex'
for folder in (classes, dex):
    if folder.exists(): shutil.rmtree(folder)
    folder.mkdir()
sources = list(ROOT.glob('*.java'))
run(java_tool('javac'), '--release', '8', '-encoding', 'UTF-8', '-cp', str(android)+os.pathsep+str(api), '-d', classes, *sources)
compiled = BUILD/'classes.jar'
with zipfile.ZipFile(compiled,'w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(classes.rglob('*.class')): z.write(file, file.relative_to(classes).as_posix())
run(tool(version,'d8'), '--lib', android, '--lib', api, '--min-api', '26', '--output', dex, compiled)
run(tool(version,'aapt2'), 'compile', '--dir', ROOT/'res', '-o', BUILD/'resources.zip')
unsigned=BUILD/'unsigned.apk'
run(tool(version,'aapt2'), 'link', '-I', android, '--manifest', ROOT/'AndroidManifest.xml', '-A', ROOT/'assets', '-o', unsigned, BUILD/'resources.zip')
with zipfile.ZipFile(unsigned,'a') as z:
    z.write(dex/'classes.dex','classes.dex')
    z.write(ROOT/'LICENSE','assets/LICENSE')
    z.write(ROOT/'THIRD_PARTY.md','assets/THIRD_PARTY.md')
release=ET.parse(ROOT/'AndroidManifest.xml').getroot().attrib['{http://schemas.android.com/apk/res/android}versionName']
sign(unsigned,version,'douyin-background-play-'+release+'.apk')
