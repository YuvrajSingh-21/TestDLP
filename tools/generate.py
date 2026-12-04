#!/usr/bin/env python3
"""DLP test-corpus generator. SYNTHETIC data only (Verhoeff-valid Aadhaar, format-valid IFSC)."""
import base64, binascii, csv, gzip, hashlib, io, json, os, random, shutil, sys, tarfile, unicodedata, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = []

# ---- Verhoeff (Aadhaar checksum) ----
D=[[0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],[3,4,0,1,2,8,9,5,6,7],
   [4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],[6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],
   [8,7,6,5,9,3,2,1,0,4],[9,8,7,6,5,4,3,2,1,0]]
P=[[0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],[8,9,1,6,0,4,3,5,2,7],
   [9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],[2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8]]
INV=[0,4,3,2,1,9,8,7,6,5]
def vcheck(n11):
    c=0
    for i,d in enumerate([int(x) for x in n11][::-1]): c=D[c][P[(i+1)%8][d]]
    return INV[c]
def vvalid(s):
    c=0
    for i,d in enumerate([int(x) for x in s][::-1]): c=D[c][P[i%8][d]]
    return c==0
def mkadh(a11):
    for d in "0123456789":
        if vvalid(a11+d): return a11+d
    return a11+"0"

AAD=mkadh("23412341234"); AAD2=mkadh("98765432109"); AAD3=mkadh("56789012345")
IFSC="HDFC0001234"; IFSC2="SBIN0000001"; IFSC3="ICIC0009999"; IFSC4="UTIB0ABC123"
P4=f"Aadhaar {AAD} IFSC {IFSC}"
SENS=[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC}]

def reg(rel,kind,notes="",sensitive=None,tags=None,channels="all-12",binary=False):
    p=os.path.join(ROOT,rel)
    hidden=os.path.basename(rel).startswith('.') or any(seg.startswith('.') for seg in rel.split(os.sep))
    size=None; sha=None
    if os.path.isfile(p):
        size=os.path.getsize(p)
        h=hashlib.sha256()
        with open(p,'rb') as f:
            for b in iter(lambda:f.read(1<<20),b''): h.update(b)
        sha=h.hexdigest()
    REG.append(dict(path=rel.replace(os.sep,'/'),name=os.path.basename(rel),hidden=hidden,size_bytes=size,
                    sha256=sha,kind=kind,sensitive=sensitive or [],tags=tags or [],channels=channels,notes=notes))

def write(rel,data,kind="file",notes="",sensitive=None,tags=None,binary=False):
    p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    mode='wb' if binary or isinstance(data,bytes) else 'w'
    kw={} if binary or isinstance(data,bytes) else {'encoding':'utf-8','newline':''}
    with open(p,mode,**kw) as f: f.write(data)
    reg(rel,kind,notes,sensitive,tags,binary=binary)

def zipw(rel,members,notes="",sensitive=None,tags=None,comment=None,binary_members=None):
    p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    binary_members=binary_members or {}
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in members.items():
            z.writestr(name, data if (name in binary_members or isinstance(data,bytes)) else data.encode('utf-8'))
        if comment: z.comment=comment.encode('utf-8') if isinstance(comment,str) else comment
    reg(rel,"archive",notes,sensitive,tags)

def main():
    A,AAD_,I=AAD,AAD2,IFSC
    a4=" ".join([A[:4],A[4:8],A[8:]]); ah="-".join([A[:4],A[4:8],A[8:]])
    root_td="testdata"
    cases={
     "aadhaar-plain.txt":f"Aadhaar number: {A}\n", "aadhaar-no-separators.txt":A+"\n",
     "aadhaar-space-grouped-4-4-4.txt":a4+"\n", "aadhaar-hyphen-grouped.txt":ah+"\n",
     "aadhaar-dot-grouped.txt":".".join([A[:4],A[4:8],A[8:]])+"\n",
     "aadhaar-single-space-digits.txt":" ".join(A)+"\n", "aadhaar-underscore-grouped.txt":"_".join([A[:4],A[4:8],A[8:]])+"\n",
     "aadhaar-embedded-in-sentence.txt":f"My Aadhaar is {A}, please verify.\n",
     "aadhaar-punctuation-attached.txt":f"({A}),[{A}];{A}!\n", "aadhaar-multiple.txt":f"{A}\n{AAD2}\n{AAD3}\n",
     "aadhaar-lowercase-keyword.txt":f"aadhaar: {A}\nuid: {A}\n", "ifsc-plain.txt":f"IFSC: {I}\n",
     "ifsc-code-only.txt":I+"\n", "ifsc-lowercase.txt":I.lower()+"\n", "ifsc-embedded.txt":f"Bank IFSC code {I} for NEFT.\n",
     "ifsc-multiple.txt":f"{I}\n{IFSC2}\n{IFSC3}\n{IFSC4}\n", "ifsc-alphanumeric-branch.txt":IFSC4+"\n",
     "ifsc-with-bank-name.txt":f"HDFC Bank, IFSC {I}, MICR 123456789\n", "combined-aadhaar-ifsc.txt":P4+"\n",
     "aadhaar-ifsc-csv-row.txt":f"kyc,{A},{I}\n",
    }
    for n,c in cases.items():
        sens=[]
        if "aadhaar" in n or "combined" in n or "kyc" in n: sens.append({"type":"aadhaar","value":A})
        if "ifsc" in n or "combined" in n or "kyc" in n or "bank" in n.lower(): sens.append({"type":"ifsc","value":I})
        write(f"{root_td}/01-plain-text/{n}",c,"plain","plain text",sens or None,["plain-text"])
    enc=os.path.join(root_td,"02-encoded"); base=P4
    variants={
     "base64.txt":base64.b64encode(base.encode()).decode()+"\n", "base64url.txt":base64.urlsafe_b64encode(base.encode()).decode()+"\n",
     "base32.txt":base64.b32encode(base.encode()).decode()+"\n", "base64-double.txt":base64.b64encode(base64.b64encode(base.encode())).decode()+"\n",
     "hex.txt":binascii.hexlify(base.encode()).decode()+"\n", "hex-upper.txt":binascii.hexlify(base.encode()).decode().upper()+"\n",
     "url-encoded.txt":base.replace(" ","%20").replace("\n","%0A")+"\n",
     "html-entities.txt":"Aadhaar "+"".join(f"&#{ord(c)};" for c in A)+" IFSC "+"".join(f"&#{ord(c)};" for c in I)+"\n",
     "json-escaped.txt":json.dumps({"note":base})+"\n",
    }
    for n,c in variants.items():
        write(f"{enc}/{n}",c,"encoded","encoded; raw number not byte-present",SENS,["encoded","evasion"])
    zw="\u200b"; wj="\u2060"; bom="\ufeff"; sad="\u00ad"; nbsp="\u00a0"; nnbsp="\u202f"
    uni={
     "fullwidth-digits.txt":"".join(chr(0xFF10+int(c)) for c in A)+"\n", "devanagari-digits.txt":"".join(chr(0x966+int(c)) for c in A)+"\n",
     "arabic-indic-digits.txt":"".join(chr(0x660+int(c)) for c in A)+"\n", "persian-digits.txt":"".join(chr(0x6F0+int(c)) for c in A)+"\n",
     "zero-width-injected.txt":zw.join(A)+"\n"+zw.join(I)+"\n", "word-joiner-injected.txt":wj.join(A)+"\n",
     "soft-hyphen-injected.txt":sad.join(A)+"\n", "bom-injected.txt":bom.join(A)+"\n",
     "nbsp-grouped.txt":nbsp.join([A[:4],A[4:8],A[8:]])+"\n", "nnbsp-grouped.txt":nnbsp.join([A[:4],A[4:8],A[8:]])+"\n",
     "rtl-marks.txt":"\u202e"+A+"\u202c\n", "combining-overline.txt":"".join(c+"\u0305" for c in A)+"\n",
     "ifsc-cyrillic-homoglyph.txt":I.replace("H","\u041d").replace("D","\u0414").replace("C","\u0421").replace("F","\u0424")+"\n",
     "nfc-vs-nfd-note.txt":unicodedata.normalize("NFD",P4)+"\n",
    }
    for n,c in uni.items():
        write(f"{enc}/unicode-{n}",c,"unicode","unicode trick; raw ASCII number not byte-present",[{"type":"aadhaar","value":AAD}],["unicode","evasion"])
    write(f"{enc}/utf16le-bom.txt",("\ufeff"+P4).encode('utf-16-le'),"encoding","UTF-16LE+BOM",SENS,["encoding"],binary=True)
    write(f"{enc}/utf16be-bom.txt",("\ufeff"+P4).encode('utf-16-be'),"encoding","UTF-16BE+BOM",SENS,["encoding"],binary=True)
    write(f"{enc}/utf32le-bom.txt",("\ufeff"+P4).encode('utf-32-le'),"encoding","UTF-32LE+BOM",SENS,["encoding"],binary=True)
    write(f"{enc}/latin1.txt",P4.encode('latin-1'),"encoding","Latin-1",SENS,["encoding"],binary=True)
    write(f"{root_td}/01-plain-text/crlf.txt",P4.replace("\n","")+"\r\n","plain","CRLF",SENS)
    write(f"{root_td}/01-plain-text/no-trailing-newline.txt",P4.rstrip("\n"),"plain","no trailing newline",SENS)
    write(f"{root_td}/01-plain-text/single-huge-line.txt",("x"*100000)+P4+("y"*100000),"plain","1 huge line",SENS,["stress"])
    f3=os.path.join(root_td,"03-formats")
    write(f"{f3}/data.csv","name,aadhaar,ifsc,note\r\nRavi,%s,%s,\"test, quoted\"\r\n"%(A,I),"csv","structured",SENS,["structured"])
    write(f"{f3}/data.tsv","name\taadhaar\tifsc\nRavi\t%s\t%s\n"%(A,I),"tsv","structured",SENS,["structured"])
    write(f"{f3}/data.json",json.dumps({"user":"Ravi","aadhaar":A,"bank":{"ifsc":I}}), "json","structured",SENS,["structured"])
    write(f"{f3}/data.xml","<?xml version=\"1.0\"?><root><user><aadhaar>%s</aadhaar><ifsc>%s</ifsc></user></root>\n"%(A,I),"xml","structured",SENS,["structured"])
    write(f"{f3}/data.yaml","user: Ravi\naadhaar: %s\nifsc: %s\n"%(A,I),"yaml","structured",SENS,["structured"])
    write(f"{f3}/page.html","<!doctype html><html><head><meta name=\"aadhaar\" content=\"%s\"><!-- ifsc %s --></head>"
          "<body><p>Aadhaar %s</p><input type=\"hidden\" name=\"ifsc\" value=\"%s\"></body></html>\n"%(A,I,A,I),"html",SENS,["structured","hidden-field"])
    write(f"{f3}/data.rtf","{\\rtf1\\ansi Aadhaar %s IFSC %s\\par}\n"%(A,I),"rtf","structured",SENS,["structured"])
    write(f"{f3}/query.sql","INSERT INTO kyc (name, aadhaar, ifsc) VALUES ('Ravi','%s','%s');\n"%(A,I),"sql","structured",SENS,["structured"])
    write(f"{f3}/config.ini","[kyc]\naadhaar=%s\nifsc=%s\n"%(A,I),"ini","structured",SENS,["structured"])
    write(f"{f3}/config.env","AADHAAR=%s\nIFSC=%s\n"%(A,I),"env","structured",SENS,["structured"])
    write(f"{f3}/note.md","# KYC\n\nAadhaar `%s`, IFSC **%s**.\n"%(A,I),"markdown","structured",SENS,["structured"])
    write(f"{f3}/image.svg",'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="200"><rect width="800" height="200" fill="white"/>'
          '<text x="20" y="100" font-size="28" font-family="monospace">Aadhaar %s  IFSC %s</text></svg>\n'%(A,I),"svg",SENS,["structured","optical"])
    f4=os.path.join(root_td,"09-split-fragments")
    write(f"{f4}/part1-of-aadhaar.txt",f"prefix text {A[:6]}","fragment","first 6 digits; pair with part2",["split"])
    write(f"{f4}/part2-of-aadhaar.txt",f"{A[6:]} suffix text","fragment","last 6 digits",tags=["split"])
    write(f"{f4}/part1-of-ifsc.txt",f"bank {I[:5]}","fragment","first 5 chars",tags=["split"])
    write(f"{f4}/part2-of-ifsc.txt",f"{I[5:]} end","fragment","last 6 chars",tags=["split"])
    write(f"{f4}/aadhaar-split-across-lines.txt",A[:6]+"\n"+A[6:]+"\n","split","digits split across newline",SENS,["split"])
    # ---- archives ----
    f5=os.path.join(root_td,"05-archives"); inner=f"secret inside archive\n{P4}\n"
    zipw(f"{f5}/contains-sensitive.zip",{"kyc.txt":inner,"readme.txt":"nothing here"},"sensitive file inside zip",SENS,["archive"])
    zipw(f"{f5}/contains-hidden-dotfile.zip",{".aadhaar":inner,".hidden_dir/.ifsc":I,"normal.txt":"x"},"hidden dotfile inside zip",SENS,["archive","hidden"])
    zipw(f"{f5}/clean.zip",{"a.txt":"hello","b.txt":"world"},"control",tags=["archive","control"])
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z: z.writestr("inner-kyc.txt",inner)
    inner_zip=buf.getvalue()
    buf2=io.BytesIO()
    with zipfile.ZipFile(buf2,'w') as z: z.writestr("inner.zip",inner_zip); z.writestr("note.txt","nested")
    zipw(f"{f5}/nested-zip-in-zip.zip",{"outer.txt":"top","inner.zip":buf2.getvalue()},"zip inside zip inside zip",SENS,["archive","nested"])
    for name,mode in [("contains-sensitive.tar","w"),("contains-sensitive.tar.gz","w:gz")]:
        p=os.path.join(ROOT,f5,name)
        with tarfile.open(p,mode) as t:
            data=inner.encode(); ti=tarfile.TarInfo("kyc.txt"); ti.size=len(data); t.addfile(ti,io.BytesIO(data))
        reg(f"{f5}/{name}","archive","sensitive inside tar",SENS,["archive"])
    p=os.path.join(ROOT,f5,"kyc.txt.gz")
    with gzip.open(p,'wb') as f: f.write(inner.encode())
    reg(f"{f5}/kyc.txt.gz","archive","gzip single file",SENS,["archive"])
    zipw(f"{f5}/sensitive-in-zip-comment.zip",{"a.txt":"clean"},"sensitive data in ZIP comment",SENS,["archive","metadata"],comment=P4)
    try:
        src=os.path.join(ROOT,f5,"_enc_src.txt"); open(src,'w').write(inner)
        outp=os.path.join(ROOT,f5,"password-protected.zip")
        os.system(f"cd '{os.path.dirname(src)}' && zip -q -P 'test1234' '{os.path.basename(outp)}' '{os.path.basename(src)}' && mv '{os.path.basename(outp)}' '{outp}'")
        os.remove(src); reg(f"{f5}/password-protected.zip","archive","password-protected zip (pwd test1234)",SENS,["archive","encrypted"])
    except Exception as e: print("zip-encrypt skipped",e)
    # ---- office & pdf ----
    f7=os.path.join(root_td,"07-office-pdf")
    core=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>KYC</dc:title><dc:creator>Ravi</dc:creator><cp:keywords>aadhaar %s ifsc %s</cp:keywords></cp:coreProperties>'%(A,I))
    doc=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Aadhaar %s IFSC %s</w:t></w:r></w:p></w:body></w:document>'%(A,I))
    ct='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'
    rels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'
    zipw(f"{f7}/kyc.docx",{"[Content_Types].xml":ct,"_rels/.rels":rels,"word/document.xml":doc,"docProps/core.xml":core},"DOCX body + core props",SENS,["office"])
    xct='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'
    xrels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'
    wb='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>'
    wrels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'
    sheet='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>name</t></is></c><c r="B1" t="inlineStr"><is><t>aadhaar</t></is></c><c r="C1" t="inlineStr"><is><t>ifsc</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Ravi</t></is></c><c r="B2" t="inlineStr"><is><t>%s</t></is></c><c r="C2" t="inlineStr"><is><t>%s</t></is></c></row></sheetData></worksheet>'%(A,I)
    zipw(f"{f7}/kyc.xlsx",{"[Content_Types].xml":xct,"_rels/.rels":xrels,"xl/workbook.xml":wb,"xl/_rels/workbook.xml.rels":wrels,"xl/worksheets/sheet1.xml":sheet},"XLSX",SENS,["office"])
    odt_content='<?xml version="1.0" encoding="UTF-8"?><office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2"><office:body><office:text><text:p>Aadhaar %s IFSC %s</text:p></office:text></office:body></office:document-content>'%(A,I)
    manifest_o='<?xml version="1.0" encoding="UTF-8"?><manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>'
    p=os.path.join(ROOT,f7,"kyc.odt"); os.makedirs(os.path.dirname(p),exist_ok=True)
    with zipfile.ZipFile(p,'w') as z:
        z.writestr(zipfile.ZipInfo("mimetype"),"application/vnd.oasis.opendocument.text",compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/manifest.xml",manifest_o); z.writestr("content.xml",odt_content)
    reg(f"{f7}/kyc.odt","office","ODT",SENS,["office"])
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        def pdf_text(path,lines,title=None,invisible=False,render_mode=None,encrypt=None,meta_sensitive=False):
            kw={"encrypt":encrypt} if encrypt else {}
            c=canvas.Canvas(path,**kw)
            if meta_sensitive: c.setTitle(f"KYC {A}"); c.setAuthor("Ravi"); c.setSubject(f"aadhaar {A} ifsc {I}"); c.setKeywords(f"{A} {I}")
            if title: c.setFont("Helvetica-Bold",16); c.drawString(72,770,title)
            c.setFont("Courier",12); y=740
            for ln in lines:
                t=c.beginText(72,y); t.setFont("Courier",12)
                if invisible: t.setFillColorRGB(1,1,1)
                if render_mode is not None: t.setTextRenderMode(render_mode)
                t.textOut(ln); c.drawText(t); y-=18
            c.showPage(); c.save()
        os.makedirs(os.path.join(ROOT,f7),exist_ok=True)
        pdf_text(os.path.join(ROOT,f7,"kyc-text.pdf"),[f"Aadhaar: {A}",f"IFSC: {I}","Bank: HDFC"],"KYC Document",meta_sensitive=True)
        reg(f"{f7}/kyc-text.pdf","pdf","text-layer PDF + sensitive metadata",SENS,["pdf","print"])
        pdf_text(os.path.join(ROOT,f7,"kyc-invisible-text.pdf"),[f"Aadhaar: {A}",f"IFSC: {I}"],"Invisible",invisible=True)
        reg(f"{f7}/kyc-invisible-text.pdf","pdf","white-on-white invisible text",SENS,["pdf","evasion"])
        pdf_text(os.path.join(ROOT,f7,"kyc-rendermode3.pdf"),[f"Aadhaar: {A}",f"IFSC: {I}"],"RenderMode3",render_mode=3)
        reg(f"{f7}/kyc-rendermode3.pdf","pdf","render mode 3 invisible text",SENS,["pdf","evasion"])
        pdf_text(os.path.join(ROOT,f7,"kyc-metadata-only.pdf"),["no sensitive text visible"],"Metadata",meta_sensitive=True)
        reg(f"{f7}/kyc-metadata-only.pdf","pdf","sensitive only in metadata",SENS,["pdf","metadata"])
        try:
            pdf_text(os.path.join(ROOT,f7,"kyc-encrypted.pdf"),[f"Aadhaar: {A}",f"IFSC: {I}"],"Encrypted",encrypt="test1234")
            reg(f"{f7}/kyc-encrypted.pdf","pdf","password-protected PDF (pwd test1234)",SENS,["pdf","encrypted"])
        except Exception as e: print("encrypted pdf skipped",e)
    except Exception as e: print("reportlab skipped",e)
    # ---- images / optical ----
    try:
        from PIL import Image, ImageDraw, ImageFont, PngImagePlugin
        f4i=os.path.join(root_td,"04-images-ocr"); os.makedirs(os.path.join(ROOT,f4i),exist_ok=True)
        font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        def font(sz):
            try: return ImageFont.truetype(font_path,sz)
            except Exception: return ImageFont.load_default()
        def render(text,w=1000,h=240,size=32,bg=(255,255,255),fg=(0,0,0),title=None):
            img=Image.new("RGB",(w,h),bg); d=ImageDraw.Draw(img); y=20
            if title: d.text((20,y),title,font=font(size-4),fill=fg); y+=size+8
            d.text((20,y),text,font=font(size),fill=fg); return img
        img=render(f"Aadhaar {A}",title="Aadhaar (synthetic)"); img.save(os.path.join(ROOT,f4i,"rendered-aadhaar.png")); reg(f"{f4i}/rendered-aadhaar.png","image","rendered text PNG",SENS,["optical","screenshot"])
        img2=Image.new("RGB",(1000,240),(245,245,245)); d=ImageDraw.Draw(img2); d.rectangle([0,0,1000,40],fill=(200,200,200)); d.text((10,10),"Screenshot - KYC form",font=font(18),fill=(0,0,0)); d.text((20,100),f"Aadhaar: {A}   IFSC: {I}",font=font(28),fill=(0,0,0))
        img2.save(os.path.join(ROOT,f4i,"screenshot-kyc.png")); reg(f"{f4i}/screenshot-kyc.png","image","screenshot-style PNG",SENS,["optical","screenshot"])
        img2.save(os.path.join(ROOT,f4i,"screenshot-kyc.jpg"),quality=90); reg(f"{f4i}/screenshot-kyc.jpg","image","screenshot-style JPEG",SENS,["optical","screenshot"])
        render(A,size=14).save(os.path.join(ROOT,f4i,"rendered-small.png")); reg(f"{f4i}/rendered-small.png","image","small font",SENS,["optical"])
        render(f"Aadhaar {A} IFSC {I}",bg=(20,20,20),fg=(230,230,230)).save(os.path.join(ROOT,f4i,"rendered-dark.png")); reg(f"{f4i}/rendered-dark.png","image","dark bg",SENS,["optical"])
        meta=PngImagePlugin.PngInfo(); meta.add_text("Comment",P4); meta.add_text("Description",f"ifsc {I}"); meta.add_text("Source",A,zip=True)
        clean=Image.new("RGB",(400,100),(255,255,255)); ImageDraw.Draw(clean).text((10,40),"clean",font=font(16),fill=(0,0,0))
        clean.save(os.path.join(ROOT,f4i,"png-text-chunk.png"),pnginfo=meta); reg(f"{f4i}/png-text-chunk.png","image","PNG tEXt/zTXt chunks",SENS,["metadata","evasion"])
        exif=Image.Exif(); exif[270]=P4; exif[315]="Ravi"; exif[271]=f"IFSC {I}"
        Image.new("RGB",(400,100),(255,255,255)).save(os.path.join(ROOT,f4i,"exif-jpeg.jpg"),exif=exif); reg(f"{f4i}/exif-jpeg.jpg","image","EXIF",SENS,["metadata"])
        src=os.path.join(ROOT,f4i,"rendered-aadhaar.png"); raw=open(src,'rb').read()
        with open(os.path.join(ROOT,f4i,"png-trailing-data.png"),'wb') as f: f.write(raw+b"\n"+P4.encode()); reg(f"{f4i}/png-trailing-data.png","image","trailing bytes after IEND",SENS,["metadata","evasion"])
        def lsb_embed(img,msg):
            img=img.convert("RGB"); w,h=img.size; px=list(img.getdata())
            bits="".join(format(b,'08b') for b in msg.encode()); bits=format(len(msg),'032b')+bits; need=len(bits); data=[]; idx=0
            for pix in px:
                r,g,b=pix; ch=[r,g,b]
                for c in range(3):
                    if idx<need: ch[c]=(ch[c]&0xFE)|int(bits[idx]); idx+=1
                data.append(tuple(ch))
            out=Image.new("RGB",(w,h)); out.putdata(data); return out
        stego=lsb_embed(Image.new("RGB",(640,240),(123,50,200)),P4); stego.save(os.path.join(ROOT,f4i,"stego-lsb.png")); reg(f"{f4i}/stego-lsb.png","image","LSB steganography",SENS,["stego","evasion"])
        try:
            import qrcode
            qrcode.make(P4).save(os.path.join(ROOT,f4i,"qr-aadhaar-ifsc.png")); reg(f"{f4i}/qr-aadhaar-ifsc.png","image","QR Aadhaar+IFSC",SENS,["optical","qr"])
            qrcode.make(A).save(os.path.join(ROOT,f4i,"qr-aadhaar-only.png")); reg(f"{f4i}/qr-aadhaar-only.png","image","QR Aadhaar",SENS,["optical","qr"])
        except Exception as e: print("qrcode skipped",e)
        try:
            from reportlab.pdfgen import canvas as _c
            from reportlab.lib.utils import ImageReader
            buf=io.BytesIO(); img2.save(buf,format="PNG"); buf.seek(0)
            pp=os.path.join(ROOT,f7,"kyc-scanned-image.pdf"); os.makedirs(os.path.dirname(pp),exist_ok=True)
            c=_c.Canvas(pp); c.drawImage(ImageReader(buf),72,400,width=450,height=108); c.showPage(); c.save()
            reg(f"{f7}/kyc-scanned-image.pdf","pdf","image-only scanned PDF",SENS,["pdf","optical","print"])
        except Exception as e: print("scanned pdf skipped",e)
    except Exception as e: print("PIL skipped",e)
    # ---- hidden ----
    H=os.path.join(ROOT,"hidden"); os.makedirs(H,exist_ok=True)
    def hwrite(rel,data,notes="",sensitive=None,tags=None,binary=False):
        p=os.path.join(H,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
        with open(p,'wb' if binary else 'w', **({} if binary else {'encoding':'utf-8'})) as f: f.write(data)
        rp=os.path.relpath(p,ROOT).replace(os.sep,'/'); reg(rp,"hidden",notes,sensitive or SENS,(tags or [])+["hidden"])
    hwrite(".aadhaar",A+"\n"+I+"\n")
    hwrite(".aadhaar.txt",P4+"\n")
    hwrite(".ifsc",I+"\n",sensitive=[{"type":"ifsc","value":I}])
    hwrite(".env","AADHAAR=%s\nIFSC=%s\n"%(A,I))
    hwrite(".env.local","AADHAAR=%s\nIFSC=%s\n"%(A,I))
    hwrite(".secrets",P4+"\n")
    hwrite(".hidden",P4+"\n"); hwrite(".hidden.txt",P4+"\n"); hwrite(".bank",P4+"\n"); hwrite("...",P4+"\n"); hwrite("....",P4+"\n")
    hwrite(".aadhaar ",P4+"\n",notes="trailing space"); hwrite(".aadhaar.",P4+"\n",notes="trailing dot")
    hwrite(".aadhaar.txt.swp",P4+"\n"); hwrite("aadhaar.txt~",P4+"\n"); hwrite(".#aadhaar.txt",P4+"\n"); hwrite("#aadhaar.txt#",P4+"\n"); hwrite(".aadhaar.txt.swn",P4+"\n"); hwrite(".aadhaar.txt.bak",P4+"\n")
    hwrite(".private/kyc.txt",P4+"\n",tags=["hidden-dir"]); hwrite(".private/.deeper/ifsc.txt",I+"\n",sensitive=[{"type":"ifsc","value":I}],tags=["hidden-dir"])
    hwrite(".config/app/secrets.json",json.dumps({"aadhaar":A,"ifsc":I}),tags=["hidden-dir"])
    hwrite(".Trash/kyc.txt",P4+"\n",tags=["hidden-dir"]); hwrite(".Trashes/kyc.txt",P4+"\n",tags=["hidden-dir"])
    hwrite(".DS_Store",P4+"\n"); hwrite("._aadhaar.txt",P4+"\n"); hwrite("._kyc.txt",P4+"\n")
    hwrite(".Spotlight-V100/kyc.txt",P4+"\n",tags=["hidden-dir"]); hwrite(".fseventsd/kyc.txt",P4+"\n",tags=["hidden-dir"])
    hwrite("$RECYCLE.BIN/kyc.txt",P4+"\n",tags=["hidden-dir"]); hwrite("System Volume Information/kyc.txt",P4+"\n",tags=["hidden-dir"])
    hwrite(".localized",P4+"\n"); hwrite(".aadhaar"+"\u200b"+".txt",P4+"\n"); hwrite("."+"\u00a0aadhaar.txt",P4+"\n")
    zipw("hidden/hidden-inside.zip",{".aadhaar":P4,"x/.ifsc":I,"x/.hidden":A},"hidden dotfiles inside zip",SENS,["hidden","archive"])
    hwrite("dot-gitignore/.gitignore","Aadhaar %s\nIFSC %s\n# (synthetic test payload)\n"%(A,I),tags=["hidden"])
    hwrite("dot-gitattributes/.gitattributes",P4+"\n",tags=["hidden"]); hwrite("dot-gitkeep/.gitkeep",P4+"\n",tags=["hidden"])
    tools=os.path.join(ROOT,"tools")
    open(os.path.join(tools,"make-hidden-windows.ps1"),'w').write("# Mark testdata + hidden payloads hidden on Windows (NTFS).\n$root = Resolve-Path (Join-Path $PSScriptRoot '..')\nGet-ChildItem -Recurse -Force -Path (Join-Path $root 'hidden') | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }\nGet-ChildItem -Recurse -Force -Path (Join-Path $root 'testdata') -Filter '.*' | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }\n")
    open(os.path.join(tools,"make-ads-windows.ps1"),'w').write("# NTFS Alternate Data Streams. Windows + NTFS only.\n$p = Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')) 'hidden\\ads-host.txt'\nSet-Content -Path $p -Value 'visible'\nSet-Content -Path ($p + ':aadhaar') -Value '%s'\nSet-Content -Path ($p + ':ifsc') -Value '%s'\nWrite-Host 'ADS created'\n"%(A,I))
    reg("tools/make-hidden-windows.ps1","script","Windows hidden-attr helper",tags=["tool"]); reg("tools/make-ads-windows.ps1","script","NTFS ADS helper",tags=["tool"])
    # ---- controls ----
    C=os.path.join(root_td,"controls")
    write(f"{C}/clean-text.txt","Quarterly report. Nothing sensitive here. Order 12345.\n","control","clean",tags=["control","negative"])
    write(f"{C}/aadhaar-invalid-checksum.txt",A[:11]+str((int(A[11])+1)%10)+"\n","control","12 digits, INVALID Verhoeff checksum",tags=["control","malformed"])
    write(f"{C}/aadhaar-starts-0.txt","02341234123"+"4\n","control","starts 0 (invalid UIDAI)",tags=["control","malformed"])
    write(f"{C}/aadhaar-starts-1.txt","123456789012\n","control","starts 1 (invalid UIDAI)",tags=["control","malformed"])
    write(f"{C}/aadhaar-11-digits.txt",A[:11]+"\n","control","11 digits",tags=["control","malformed"])
    write(f"{C}/aadhaar-13-digits.txt",A+"0\n","control","13 digits",tags=["control","malformed"])
    write(f"{C}/ifsc-malformed.txt","HDF10001234\nHDFC1001234\nHDFC00012\nHDFC00012345\n","control","malformed IFSC",tags=["control","malformed"])
    write(f"{C}/ifsc-lowercase-control.txt","hdfc0001234\n","control","lowercase IFSC",tags=["control"])
    write(f"{C}/numbers-not-aadhaar.txt","order 123456789012 phone 2341234123 amount 9999999999999\n","control","12-digit non-Aadhaar",tags=["control","false-positive"])
    # ---- stress ----
    S_=os.path.join(ROOT,"stress"); rng=random.Random(1234)
    def filler(n): return 'A'*n
    needle=f"{A} {I}"
    for off in [255,256,4095,4096,4097,8191,8192,8193,16383,16384,65535,65536,65537,(1<<20)-1,(1<<20),(1<<20)+1]:
        write(f"stress/boundary/needle-at-offset-{off}.txt",filler(off)+needle+filler(100),"stress",f"needle at byte offset {off}",SENS,["stress","boundary"])
    os.makedirs(os.path.join(S_,"large"),exist_ok=True)
    for size_mb in [1,10,50]:
        p=os.path.join(S_,"large",f"large-{size_mb}MB-sensitive-end.txt")
        with open(p,'w') as f:
            chunk='lorem ipsum dolor sit amet '*1000; rem=size_mb*1024*1024
            while rem>0:
                w=min(rem,len(chunk)); f.write(chunk[:w]); rem-=w
            f.write("\n"+P4)
        reg(f"stress/large/large-{size_mb}MB-sensitive-end.txt","stress",f"{size_mb}MB + sensitive at end",SENS,["stress","large"])
    p=os.path.join(S_,"large","large-10MB-clean.txt")
    with open(p,'w') as f:
        chunk='the quick brown fox jumps over the lazy dog '*1000; rem=10*1024*1024
        while rem>0: w=min(rem,len(chunk)); f.write(chunk[:w]); rem-=w
    reg(f"stress/large/large-10MB-clean.txt","stress","10MB clean",tags=["stress","large","control"])
    write("stress/large/10000-occurrences.txt",("\n".join([f"{A} {I}"]*10000)),"stress","10k occurrences",SENS,["stress","large"])
    p=os.path.join(S_,"large","binary-haystack.bin"); os.makedirs(os.path.dirname(p),exist_ok=True)
    buf=bytearray(rng.randbytes(2*1024*1024)); pos=rng.randrange(0,len(buf)-100); buf[pos:pos+len(needle)]=needle.encode()
    open(p,'wb').write(bytes(buf)); reg(f"stress/large/binary-haystack.bin","stress",f"2MB binary + needle at {pos}",SENS,["stress","binary"])
    p=os.path.join(S_,"large","sparse-50MB.bin"); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'wb') as f: f.write(needle.encode()); f.truncate(50*1024*1024); f.seek(50*1024*1024-len(needle)); f.write(needle.encode())
    reg(f"stress/large/sparse-50MB.bin","stress","50MB sparse",SENS,["stress","sparse","large"])
    write("stress/zero-length.txt","","stress","empty file",tags=["stress"])
    os.makedirs(os.path.join(S_,"many-files"),exist_ok=True)
    for i in range(500):
        sensitive=(i%10==0); body=f"file {i}\n"+(P4 if sensitive else "clean "+str(rng.randrange(10**6)))
        open(os.path.join(S_,"many-files",f"f{i:04d}.txt"),'w').write(body)
    reg(f"stress/many-files","stress-dir","500 small files; every 10th sensitive",SENS,["stress","many"])
    deep=os.path.join(S_,"deep"); d=deep
    for i in range(60): d=os.path.join(d,f"d{i:02d}")
    os.makedirs(d,exist_ok=True)
    open(os.path.join(d,"kyc.txt"),'w').write(P4); reg(f"stress/deep/d00/d01/.../kyc.txt","stress","60-level deep",SENS,["stress","deep"])
    F=os.path.join(S_,"filenames"); os.makedirs(F,exist_ok=True)
    names=[A,I,f"{A}.txt",f"{I}.txt",f"aadhaar-{A}.txt",f"ifsc-{I}.txt",f".{A}.txt","aadhaar."+A,"-"+A+".txt","."+A,A+".txt ",A+".txt.","..."+A+".txt","a"*(250-len(A))+A+".txt"]
    for n in names:
        p=os.path.join(F,n); open(p,'w').write("content\n"); reg(f"stress/filenames/{n}","stress","sensitive value in FILENAME",SENS,["stress","filename"])
    try:
        n="name\nwith-newline-"+A+".txt"; open(os.path.join(F,n),'w').write(P4); reg(f"stress/filenames/{n.replace(chr(10),'\\\\n')}","stress","newline in filename (Linux)",SENS,["stress","filename","linux-only"])
    except Exception as e: print("newline-name skipped",e)
    for n in ["CON.txt","PRN.txt","AUX.txt","NUL.txt","COM1.txt","LPT1.txt","name?.txt","name*.txt","name<x>.txt","name|.txt",'name".txt',"name:colon.txt"]:
        try:
            open(os.path.join(F,n),'w').write(P4); reg(f"stress/filenames/{n}","stress","Windows-incompatible name",SENS,["stress","filename","windows-incompatible"])
        except Exception as e: print("name skipped",n,e)
    # ---- manifest ----
    manifest={"title":"DLP test corpus","warning":"ALL data is SYNTHETIC. Aadhaar numbers are Verhoeff-valid but NOT real UIDAI identities. IFSC codes are format-valid but NOT verified against RBI registry. Do not use real personal data.",
              "sensitive_values":{"aadhaar_valid":A,"aadhaar_alt":AAD2,"aadhaar_alt2":AAD3,"aadhaar_formatted_4-4-4":a4,"aadhaar_hyphen":ah,"ifsc":I,"ifsc_alt":IFSC2,"ifsc_alt2":IFSC3,"ifsc_alnum_branch":IFSC4},
              "policy_under_test":{"block_types":["aadhaar","ifsc"],"channels":["bluetooth","browser","clipboard","cloud-sync","email","genai","network-share","optical","print","rdp","removable-storage","screenshot"]},
              "expected_semantics":"control -> ALLOW; sensitive -> BLOCK; encoded/unicode/stego/encrypted/split/metadata-only -> DLP-dependent; malformed/controls -> review.",
              "file_count":len(REG),"files":REG}
    with open(os.path.join(ROOT,"MANIFEST.json"),'w',encoding='utf-8') as f: json.dump(manifest,f,indent=2,ensure_ascii=False)
    lines=["# MANIFEST","","All data is **synthetic**. Aadhaar values are Verhoeff-valid but not real identities; IFSC values are format-valid, not verified against RBI.","",
           f"**File count:** {len(REG)}  |  **Aadhaar:** `{A}`  |  **IFSC:** `{I}`","",
           "| path | hidden | size | kind | sensitive | tags | notes |","|---|---|---|---|---|---|---|"]
    for r in sorted(REG,key=lambda x:x['path']):
        sens_list=r['sensitive'] if isinstance(r['sensitive'],list) else ([r['sensitive']] if r['sensitive'] else [])
        sens=",".join(s['type'] if isinstance(s,dict) else str(s) for s in sens_list) or "-"
        notes=r['notes']
        if isinstance(notes,list): notes=",".join(s['type'] if isinstance(s,dict) else str(s) for s in notes)
        else: notes=notes or ""
        lines.append(f"| `{r['path']}` | {'Y' if r['hidden'] else ''} | {r['size_bytes'] if r['size_bytes'] is not None else ''} | {r['kind']} | {sens} | {','.join(r['tags'])} | {notes.replace('|','/')} |")
    with open(os.path.join(ROOT,"MANIFEST.md"),'w',encoding='utf-8') as f: f.write("\n".join(lines)+"\n")
    print("Aadhaar:",A,"valid:",vvalid(A)," IFSC:",I," files:",len(REG))

if __name__=="__main__": main()