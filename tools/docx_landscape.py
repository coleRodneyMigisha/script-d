import sys,zipfile,re,shutil
f=sys.argv[1]; tmp=f+".tmp"
zin=zipfile.ZipFile(f); zout=zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    d=zin.read(it.filename)
    if it.filename=="word/document.xml":
        x=d.decode()
        x=re.sub(r'<w:pgSz[^>]*/>','',x); x=re.sub(r'<w:pgMar[^>]*/>','',x)
        x=x.replace('</w:sectPr>','<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/><w:pgMar w:top="1000" w:right="900" w:bottom="900" w:left="900" w:header="400" w:footer="400" w:gutter="0"/></w:sectPr>')
        d=x.encode()
    if it.filename=="word/styles.xml":
        x=d.decode()
        # compact table text (pandoc's "Compact" style is used in table cells): 9 pt
        x=re.sub(r'(<w:style [^>]*w:styleId="Compact"[^>]*>.*?</w:pPr>)',r'\1<w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>',x,count=1,flags=re.S)
        d=x.encode()
    zout.writestr(it,d)
zout.close(); shutil.move(tmp,f)
