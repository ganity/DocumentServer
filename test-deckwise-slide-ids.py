"""Run with docker exec -i <test-server> python3 - < test-deckwise-slide-ids.py after font generation."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

converter = Path('/var/www/onlyoffice/documentserver/server/FileConverter/bin')
page = 'ppt/slides/slide1.xml'


def slide(template, ids):
    def shape(i):
        return f'''<p:sp><p:nvSpPr><p:cNvPr id="{ids[i]}" name="shape{i}"/>
        <p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="0" y="0"/>
        <a:ext cx="1000" cy="1000"/></a:xfrm><a:prstGeom prst="rect">
        <a:avLst/></a:prstGeom></p:spPr></p:sp>'''

    group = f'''<p:grpSp><p:nvGrpSpPr><p:cNvPr id="{ids[2]}" name="group"/>
    <p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>{shape(3)}{shape(4)}</p:grpSp>'''
    return template[:template.index('<p:sp>')] + shape(0) + shape(1) + group + shape(5) + template[template.index('</p:spTree>'):]


def replay(folder, ids):
    with ZipFile(converter / 'empty/new.pptx') as src, ZipFile(folder / 'input.pptx', 'w') as out:
        for name in src.namelist():
            data = src.read(name)
            out.writestr(name, slide(data.decode(), ids) if name == page else data)
    run([converter / 'x2t', folder / 'input.pptx', folder / 'Editor.bin'], check=True)
    # The ordinary .bin to PPTX conversion bypasses the collaboration loader.
    (folder / 'changes').mkdir()
    (folder / 'changes/changes0.json').write_text('[]')
    config = folder / 'params.xml'
    config.write_text(f'''<TaskQueueDataConvert>
      <m_sKey>test</m_sKey><m_sFileFrom>{folder}/Editor.bin</m_sFileFrom>
      <m_sFileTo>{folder}/saved.pptx</m_sFileTo><m_nFormatTo>129</m_nFormatTo>
      <m_bFromChanges>true</m_bFromChanges></TaskQueueDataConvert>''')
    run([converter / 'x2t', config], check=True)
    with ZipFile(folder / 'saved.pptx') as result:
        return [int(n.get('id')) for n in ET.fromstring(result.read(page)).findall('.//{*}cNvPr')]


for original, expected in [
    ([100, 2, 73, 12, 11, 3], [1, 100, 2, 73, 12, 11, 3]),
    ([2, 2, 73, 2, 1, 3], [1, 2, 4, 73, 5, 6, 3]),
]:
    with TemporaryDirectory() as folder:
        actual = replay(Path(folder), original)
        assert actual == expected, (actual, expected)
        print('Saved IDs', actual)
