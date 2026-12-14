"""Escala lineal común desde cero. El PDF y el SVG comparten el dibujo."""
import csv,json
from pathlib import Path
from reportlab.graphics.shapes import Drawing,Line,Rect,String
from reportlab.lib.colors import HexColor
root=Path(__file__).resolve().parents[1]
def graph():
    data=json.loads((root/'study/ampliacion/proyectos.json').read_bytes())
    folder=root/'output/figures'
    rows=[('Todos',data['total'])]+[('Sin '+name,data['sin'][name.lower()]) for name in ['ClamAV','curl','Nmap','OpenSSL','UnRAR','Z3','zlib']]
    d=Drawing(462,214)
    x=91
    for i in range(6):
        d.add(Line(x+68*i,23,x+68*i,210,strokeColor=HexColor('#DAE3E4'),strokeWidth=.5))
        d.add(String(x+68*i,8,str(i),fontName='Helvetica',fontSize=9,fillColor=HexColor('#405765'),textAnchor='middle'))
    with (folder/'sensibilidad.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['conjunto','iguales','posibles','por_millon'])
        for i,(label,r) in enumerate(rows):
            rate=1_000_000*r['iguales']/r['posibles']
            assert 0<rate<5
            out.writerow([label,r['iguales'],r['posibles'],f'{rate:.3f}'])
            y=195-i*23
            col=HexColor('#183c52' if not i else '#246b73')
            d.add(String(0,y+1,label,fontName='Helvetica-Bold' if not i else 'Helvetica',fontSize=10,fillColor=col))
            d.add(Rect(x,y,68*rate,10,fillColor=col,strokeColor=None))
            d.add(String(x+68*rate+6,y+1,f'{rate:.3f}'.replace('.',','),fontName='Helvetica-Bold',fontSize=9,fillColor=col))
    d.save(formats=['svg'],outDir=str(folder),fnRoot='sensibilidad')
    return d
