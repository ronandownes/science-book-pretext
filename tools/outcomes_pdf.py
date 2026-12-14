"""Generate one A4 page per strand directly from the published outcomes text."""
from pathlib import Path
import xml.etree.ElementTree as ET
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit

root = Path(__file__).resolve().parents[1]
html = (root / 'specification/index.html').read_text(encoding='utf-8')
doc = ET.fromstring('<main>' + html.split('<main id="outcomes">')[1].split('</main>')[0] + '</main>')
strands = doc.findall('section')
assert [len(x.findall('.//div')) for x in strands] == [10, 8, 10, 8, 10]
width, height = A4
c = Canvas(str(root / 'assets/Junior-Cycle-Science-Learning-Outcomes.pdf'), pagesize=A4, invariant=True)
c.setTitle('Junior Cycle Science · Learning outcomes')
c.setAuthor('Ronan Downes · Well Connected Science')
ink, teal, grey, light = '#162933', '#105e54', '#536269', '#c4cfd0'
url = 'https://www.curriculumonline.ie/getmedia/f668d804-6283-4d4a-84ab-c71e5b37d198/Specification-for-Junior-Cycle-Science.pdf'

def label(x, y, value, font='Helvetica', size=10, colour=ink):
    c.setFillColor(HexColor(colour))
    c.setFont(font, size)
    c.drawString(x, height-y, value)

def rule(y):
    c.setStrokeColor(HexColor(light))
    c.setLineWidth(0.55)
    c.line(42, height-y, width-42, height-y)

def mark():
    c.setLineWidth(1.05)
    c.setStrokeColor(HexColor('#888888'))
    for x1,y1,x2,y2 in [(44,34,44,50),(60,34,60,50),(44,34,60,50),(60,34,44,50)]:
        c.line(x1,height-y1,x2,height-y2)
    for x,y,col in [(44,34,'#e63329'),(60,34,'#3fae49'),(44,50,'#2d7dd2'),(60,50,'#1a1a1a'),(52,42,'#858585')]:
        c.setFillColor(HexColor(col))
        c.circle(x,height-y,3.8,stroke=0,fill=1)

for page, strand in enumerate(strands, 1):
    title = strand.findtext('h2')
    c.bookmarkPage(strand.get('id'))
    c.addOutlineEntry(title, strand.get('id'))
    mark()
    label(75,46,'WELL CONNECTED    /    JUNIOR CYCLE SCIENCE','Helvetica-Bold',9.5,teal)
    label(444,46,'LEARNING OUTCOMES','Helvetica-Bold',9,grey)
    rule(66)
    label(42,105,title,'Times-Bold',28)
    label(499,102,'Strand '+str(page),'Helvetica-Bold',12,teal)
    label(42,133,strand.findtext('p'),'Times-Italic',14)
    # Choose the largest type that keeps all of this strand together.
    for fs in (13.5,13,12.5,12,11.5):
        rows=[]
        for topic in strand.findall('section'):
            rows.append((topic.findtext('h3'),None))
            for item in topic.findall('div'):
                rows.append((item.findtext('strong'),simpleSplit(item.findtext('p'),'Times-Roman',fs,width-135)))
        leading=fs*1.24
        content=sum(33 if lines is None else len(lines)*leading+8 for _,lines in rows)
        if content<=615: break
    assert content<=615
    gap=min(7,(615-content)/len(rows))
    y=145
    for name,lines in rows:
        if lines is None:
            y+=20
            label(42,y,name,'Helvetica-Bold',12.5,teal)
            y+=8
            rule(y)
            y+=5
        else:
            label(42,y+leading-1,name,'Helvetica-Bold',10.7,teal)
            for line in lines:
                y+=leading
                label(90,y,line,'Times-Roman',fs)
            y+=8
        y+=gap
    assert y<774
    rule(779)
    label(42,799,'NCCA  /  Junior Cycle Science specification, p. '+str(15+page),'Helvetica',9,teal)
    c.linkURL(url+'#page='+str(15+page),(42,height-803,289,height-786),relative=0)
    label(42,815,'Independent reference   ·   Ronan Downes','Helvetica',9,grey)
    label(463,808,'V1     /     '+str(page)+' of 5','Helvetica-Bold',10,grey)
    c.showPage()
c.save()
