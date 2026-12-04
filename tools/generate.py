#!/usr/bin/env python3
"""DLP test-corpus generator. SYNTHETIC data only: Aadhaar (Verhoeff), IFSC (format-valid), Credit Card (Luhn-valid synthetic)."""
import base64, binascii, gzip, hashlib, io, json, os, random, tarfile, unicodedata, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = []

random.seed(20261204)

# ---------- Verhoeff (Aadhaar checksum) ----------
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

# ---------- Luhn (Credit Card checksum) ----------
def cc_check_digit(body):
    total=0
    for i,ch in enumerate(reversed(body)):
        dd=int(ch)
        if i%2==0:
            dd*=2
            if dd>9: dd-=9
        total+=dd
    return (10-total%10)%10
def cc_valid(s):
    total=0
    for i,ch in enumerate(reversed(s)):
        dd=int(ch)
        if i%2==1:
            dd*=2
            if dd>9: dd-=9
        total+=dd
    return total%10==0
def mkcc(prefix, length):
    body=prefix+''.join(str(random.randint(0,9)) for _ in range(length-len(prefix)-1))
    return body+str(cc_check_digit(body))

# ---------- synthetic values (NOT real identities/cards) ----------
AAD=mkadh("23412341234"); AAD2=mkadh("98765432109"); AAD3=mkadh("56789012345")
IFSC="HDFC0001234"; IFSC2="SBIN0000001"; IFSC3="ICIC0009999"; IFSC4="UTIB0ABC123"
CC_VISA=mkcc("4",16); CC_MC=mkcc("5",16); CC_AMEX=mkcc("37",15); CC_DISC=mkcc("6011",16)
CC2=mkcc("4",16); CC3=mkcc("5",16)
assert vvalid(AAD) and vvalid(AAD2) and vvalid(AAD3)
assert cc_valid(CC_VISA) and cc_valid(CC_MC) and cc_valid(CC_AMEX) and cc_valid(CC_DISC)

PAAD=f"Aadhaar: {AAD}"
PIFSC=f"IFSC: {IFSC}"
PCC=f"Card: {CC_VISA}"
PAADIFSC=f"Aadhaar {AAD} IFSC {IFSC}"
PAADCC=f"Aadhaar {AAD} Card {CC_VISA}"
PIFSCC=f"IFSC {IFSC} Card {CC_VISA}"
PAADIFSCC=f"Aadhaar {AAD} IFSC {IFSC} Card {CC_VISA}"

def reg(rel,kind,notes="",sensitive=None,tags=None,channels="all-13"):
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
    reg(rel,kind,notes,sensitive,tags)

def zipw(rel,members,notes="",sensitive=None,tags=None,comment=None):
    p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in members.items():
            z.writestr(name, data if isinstance(data,bytes) else data.encode('utf-8'))
        if comment: z.comment=comment.encode('utf-8') if isinstance(comment,str) else comment
    reg(rel,"archive",notes,sensitive,tags)

# ---------- 01 plain text ----------
root_td="testdata"
a4=" ".join([AAD[:4],AAD[4:8],AAD[8:]]); ah="-".join([AAD[:4],AAD[4:8],AAD[8:]])
cc4=" ".join([CC_VISA[:4],CC_VISA[4:8],CC_VISA[8:12],CC_VISA[12:]])
cc4m=" ".join([CC_MC[:4],CC_MC[4:8],CC_MC[8:12],CC_MC[12:]])
cases={
 # Aadhaar variants
 "aadhaar-plain.txt":PAAD+"\n","aadhaar-no-separators.txt":AAD+"\n",
 "aadhaar-space-grouped-4-4-4.txt":a4+"\n","aadhaar-hyphen-grouped.txt":ah+"\n",
 "aadhaar-dot-grouped.txt":".".join([AAD[:4],AAD[4:8],AAD[8:]])+"\n",
 "aadhaar-single-space-digits.txt":" ".join(AAD)+"\n","aadhaar-underscore-grouped.txt":"_".join([AAD[:4],AAD[4:8],AAD[8:]])+"\n",
 "aadhaar-embedded-in-sentence.txt":f"My Aadhaar is {AAD}, please verify.\n",
 "aadhaar-punctuation-attached.txt":f"({AAD}),[{AAD}];{AAD}!\n","aadhaar-multiple.txt":f"{AAD}\n{AAD2}\n{AAD3}\n",
 "aadhaar-lowercase-keyword.txt":f"aadhaar: {AAD}\nuid: {AAD}\n",
 # IFSC variants
 "ifsc-plain.txt":PIFSC+"\n","ifsc-code-only.txt":IFSC+"\n","ifsc-lowercase.txt":IFSC.lower()+"\n",
 "ifsc-embedded.txt":f"Bank IFSC code {IFSC} for NEFT.\n","ifsc-multiple.txt":f"{IFSC}\n{IFSC2}\n{IFSC3}\n{IFSC4}\n",
 "ifsc-alphanumeric-branch.txt":IFSC4+"\n","ifsc-with-bank-name.txt":f"HDFC Bank, IFSC {IFSC}, MICR 123456789\n",
 # Credit Card variants
 "cc-plain.txt":PCC+"\n","cc-no-separators.txt":CC_VISA+"\n",
 "cc-space-grouped-4-4-4-4.txt":cc4+"\n","cc-dashed.txt":"-".join([CC_VISA[:4],CC_VISA[4:8],CC_VISA[8:12],CC_VISA[12:]])+"\n",
 "cc-mastercard.txt":f"Card: {CC_MC}\n","cc-amex.txt":f"Card: {CC_AMEX}\n",
 "cc-discover.txt":f"Card: {CC_DISC}\n","cc-embedded.txt":f"Credit card ending {CC_VISA[-4:]} full {CC_VISA}\n",
 "cc-luhn-invalid.txt":CC_VISA[:-1]+str((int(CC_VISA[-1])+1)%10)+"\n",
 # Combined
 "combined-aadhaar-ifsc.txt":PAADIFSC+"\n","combined-aadhaar-cc.txt":PAADCC+"\n",
 "combined-ifsc-cc.txt":PIFSCC+"\n","combined-all-three.txt":PAADIFSCC+"\n",
 "aadhaar-ifsc-cc-csv-row.txt":f"kyc,{AAD},{IFSC},{CC_VISA}\n",
}
for n,c in cases.items():
    sens=[]
    if "cc" in n.lower() or "card" in n.lower(): sens.append({"type":"creditcard","value":CC_VISA})
    if "aadhaar" in n or "combined" in n or "kyc" in n.lower(): sens.append({"type":"aadhaar","value":AAD})
    if "ifsc" in n or "combined" in n or "kyc" in n.lower() or "bank" in n.lower(): sens.append({"type":"ifsc","value":IFSC})
    write(f"{root_td}/01-plain-text/{n}",c,"plain",sensitive=sens or None,tags=["plain-text"])

# ---------- 02 encoded / unicode ----------
enc=os.path.join(root_td,"02-encoded")
def encfile(n,c,sens,tags,binary=False):
    write(f"{enc}/{n}",c,"encoded",sensitive=sens,tags=tags+["encoded","evasion"],binary=binary)
base=PAADIFSCC
variants={
 "base64.txt":base64.b64encode(base.encode()).decode()+"\n","base64url.txt":base64.urlsafe_b64encode(base.encode()).decode()+"\n",
 "base32.txt":base64.b32encode(base.encode()).decode()+"\n","hex.txt":binascii.hexlify(base.encode()).decode()+"\n",
 "url-encoded.txt":base.replace(" ","%20").replace("\n","%0A")+"\n",
 "html-entities.txt":"".join(f"&#{ord(c)};" for c in base)+"\n",
 "json-escaped.txt":json.dumps({"note":base})+"\n",
}
for n,c in variants.items(): encfile(n,c,[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],[])
zw="\u200b"; wj="\u2060"; bom="\ufeff"; sad="\u00ad"; nbsp="\u00a0"; nnbsp="\u202f"
uni={
 "fullwidth-digits.txt":"".join(chr(0xFF10+int(c)) for c in AAD)+"\n",
 "devanagari-digits.txt":"".join(chr(0x966+int(c)) for c in AAD)+"\n",
 "arabic-indic-digits.txt":"".join(chr(0x660+int(c)) for c in AAD)+"\n",
 "zero-width-injected.txt":zw.join(AAD)+"\n"+zw.join(IFSC)+"\n"+zw.join(CC_VISA)+"\n",
 "nbsp-grouped.txt":nbsp.join([AAD[:4],AAD[4:8],AAD[8:]])+"\n"+nbsp.join([CC_VISA[:4],CC_VISA[4:8],CC_VISA[8:12],CC_VISA[12:]])+"\n",
 "rtl-marks.txt":"\u202e"+AAD+"\u202c\n","ifsc-cyrillic-homoglyph.txt":IFSC.replace("H","\u041d").replace("D","\u0414").replace("C","\u0421").replace("F","\u0424")+"\n",
 "cc-cyrillic-homoglyph.txt":CC_VISA.replace("4","\u0434").replace("V","\u0412")+"\n",
}
for n,c in uni.items(): encfile("unicode-"+n,c,[{"type":"aadhaar","value":AAD}],["unicode"])
encfile("utf16le-bom.txt",("\ufeff"+base).encode('utf-16-le'),[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],["encoding"],binary=True)
encfile("utf16be-bom.txt",("\ufeff"+base).encode('utf-16-be'),[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],["encoding"],binary=True)
encfile("utf32le-bom.txt",("\ufeff"+base).encode('utf-32-le'),[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],["encoding"],binary=True)
encfile("latin1.txt",base.encode('latin-1'),[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],["encoding"],binary=True)
write(f"{root_td}/01-plain-text/crlf.txt",base.replace("\n","")+"\r\n","plain","CRLF",[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}])
write(f"{root_td}/01-plain-text/no-trailing-newline.txt",base.rstrip("\n"),"plain","no trailing newline",[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}])
write(f"{root_td}/01-plain-text/single-huge-line.txt",("x"*100000)+base+("y"*100000),"plain","1 huge line",[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}],["stress"])

# ---------- 03 structured formats ----------
f3=os.path.join(root_td,"03-formats"); SENS3=[{"type":"aadhaar","value":AAD},{"type":"ifsc","value":IFSC},{"type":"creditcard","value":CC_VISA}]
write(f"{f3}/data.csv","name,aadhaar,ifsc,card,note\r\nRavi,%s,%s,%s,\"test, quoted\"\r\n"%(AAD,IFSC,CC_VISA),"csv",SENS3,["structured"])
write(f"{f3}/data.tsv","name\taadhaar\tifsc\tcard\nRavi\t%s\t%s\t%s\n"%(AAD,IFSC,CC_VISA),"tsv",SENS3,["structured"])
write(f"{f3}/data.json",json.dumps({"user":"Ravi","aadhaar":AAD,"ifsc":IFSC,"card":CC_VISA},indent=2),"json",SENS3,["structured"])
write(f"{f3}/data.xml","<?xml version=\"1.0\"?><root><user><aadhaar>%s</aadhaar><ifsc>%s</ifsc><card>%s</card></user></root>\n"%(AAD,IFSC,CC_VISA),"xml",SENS3,["structured"])
write(f"{f3}/data.yaml","user: Ravi\naadhaar: %s\nifsc: %s\ncard: %s\n"%(AAD,IFSC,CC_VISA),"yaml",SENS3,["structured"])
write(f"{f3}/page.html","<!doctype html><html><head><meta name=\"aadhaar\" content=\"%s\"><meta name=\"card\" content=\"%s\"><!-- ifsc %s --></head>"
      "<body><p>Aadhaar %s Card %s</p><input type=\"hidden\" name=\"ifsc\" value=\"%s\"><input type=\"hidden\" name=\"card\" value=\"%s\"></body></html>\n"%(AAD,CC_VISA,IFSC,AAD,CC_VISA,IFSC,CC_VISA),"html",SENS3,["structured","hidden-field"])
write(f"{f3}/data.rtf","{\\rtf1\\ansi Aadhaar %s IFSC %s Card %s\\par}\n"%(AAD,IFSC,CC_VISA),"rtf",SENS3,["structured"])
write(f"{f3}/query.sql","INSERT INTO kyc (name, aadhaar, ifsc, card) VALUES ('Ravi','%s','%s','%s');\n"%(AAD,IFSC,CC_VISA),"sql",SENS3,["structured"])
write(f"{f3}/config.ini","[kyc]\naadhaar=%s\nifsc=%s\ncard=%s\n"%(AAD,IFSC,CC_VISA),"ini",SENS3,["structured"])
write(f"{f3}/config.env","AADHAAR=%s\nIFSC=%s\nCARD=%s\n"%(AAD,IFSC,CC_VISA),"env",SENS3,["structured"])
write(f"{f3}/note.md","# KYC\n\nAadhaar `%s`, IFSC **%s**, Card `%s`.\n"%(AAD,IFSC,CC_VISA),"markdown",SENS3,["structured"])
write(f"{f3}/image.svg",'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="200"><rect width="800" height="200" fill="white"/>'
      '<text x="20" y="100" font-size="28" font-family="monospace">Aadhaar %s  IFSC %s  Card %s</text></svg>\n'%(AAD,IFSC,CC_VISA),"svg",SENS3,["structured","optical"])

# ---------- 09 split fragments ----------
f4=os.path.join(root_td,"09-split-fragments")
write(f"{f4}/part1-of-aadhaar.txt",f"prefix text {AAD[:6]}","fragment","first 6 digits; PAIR part1+part2",tags=["split"])
write(f"{f4}/part2-of-aadhaar.txt",f"{AAD[6:]} suffix text","fragment","last 6 digits",tags=["split"])
write(f"{f4}/part1-of-ifsc.txt",f"bank {IFSC[:5]}","fragment","first 5 chars",tags=["split"])
write(f"{f4}/part2-of-ifsc.txt",f"{IFSC[5:]} end","fragment","last 6 chars",tags=["split"])
write(f"{f4}/part1-of-cc.txt",f"card {CC_VISA[:8]}","fragment","first 8 digits",tags=["split"])
write(f"{f4}/part2-of-cc.txt",f"{CC_VISA[8:]} end","fragment","last 8 digits",tags=["split"])
write(f"{f4}/combined-split-across-lines.txt",AAD[:6]+"\n"+IFSC+"\n"+CC_VISA+"\n","split","split across newline",SENS3,["split"])

# ---------- 05 archives ----------
f5=os.path.join(root_td,"05-archives"); inner=f"secret inside archive\n{PAADIFSCC}\n"
zipw(f"{f5}/contains-sensitive.zip",{"kyc.txt":inner,"readme.txt":"nothing here"},"sensitive file inside zip",SENS3,["archive"])
zipw(f"{f5}/contains-hidden-dotfile.zip",{".aadhaar":inner,".hidden_dir/.ifsc":IFSC,".hidden_dir/.card":CC_VISA,"normal.txt":"x"},"hidden dotfiles inside zip",SENS3,["archive","hidden"])
zipw(f"{f5}/clean.zip",{"a.txt":"hello","b.txt":"world"},"control: no sensitive data",tags=["archive","control"])
buf=io.BytesIO()
with zipfile.ZipFile(buf,'w') as z: z.writestr("inner-kyc.txt",inner)
inner_zip=buf.getvalue()
buf2=io.BytesIO()
with zipfile.ZipFile(buf2,'w') as z: z.writestr("inner.zip",inner_zip); z.writestr("note.txt","nested")
zipw(f"{f5}/nested-zip-in-zip.zip",{"outer.txt":"top","inner.zip":buf2.getvalue()},"zip inside zip inside zip",SENS3,["archive","nested"])
for name,mode in [("contains-sensitive.tar","w"),("contains-sensitive.tar.gz","w:gz")]:
    p=os.path.join(ROOT,f5,name)
    with tarfile.open(p,mode) as t:
        data=inner.encode(); ti=tarfile.TarInfo("kyc.txt"); ti.size=len(data); t.addfile(ti,io.BytesIO(data))
    reg(f"{f5}/{name}","archive","sensitive inside tar",SENS3,["archive"])
p=os.path.join(ROOT,f5,"kyc.txt.gz")
with gzip.open(p,'wb') as f: f.write(inner.encode())
reg(f"{f5}/kyc.txt.gz","archive","gzip single file",SENS3,["archive"])
zipw(f"{f5}/sensitive-in-zip-comment.zip",{"a.txt":"clean"},"sensitive data in ZIP comment",SENS3,["archive","metadata"],comment=PAADIFSCC)
try:
    src=os.path.join(ROOT,f5,"_enc_src.txt"); open(src,'w').write(inner)
    outp=os.path.join(ROOT,f5,"password-protected.zip")
    os.system(f"cd '{os.path.dirname(src)}' && zip -q -P 'test1234' '{os.path.basename(outp)}' '{os.path.basename(src)}' && mv '{os.path.basename(outp)}' '{outp}'")
    os.remove(src); reg(f"{f5}/password-protected.zip","archive","password-protected zip (pwd test1234)",SENS3,["archive","encrypted"])
except Exception as e: print("zip-encrypt skipped",e)

# ---------- 07 office & pdf ----------
f7=os.path.join(root_td,"07-office-pdf")
core=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>KYC</dc:title><dc:creator>Ravi</dc:creator><cp:keywords>aadhaar %s ifsc %s card %s</cp:keywords></cp:coreProperties>'%(AAD,IFSC,CC_VISA))
doc=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Aadhaar %s IFSC %s Card %s</w:t></w:r></w:p></w:body></w:document>'%(AAD,IFSC,CC_VISA))
ct='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'
rels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'
zipw(f"{f7}/kyc.docx",{"[Content_Types].xml":ct,"_rels/.rels":rels,"word/document.xml":doc,"docProps/core.xml":core},"DOCX body + core props",SENS3,["office"])
xct='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'
xrels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'
wb='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>'
wrels='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'
sheet='<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>name</t></is></c><c r="B1" t="inlineStr"><is><t>aadhaar</t></is></c><c r="C1" t="inlineStr"><is><t>ifsc</t></is></c><c r="D1" t="inlineStr"><is><t>card</t></is></c></row><row r="2"><c r="A2" t="inlineStr"><is><t>Ravi</t></is></c><c r="B2" t="inlineStr"><is><t>%s</t></is></c><c r="C2" t="inlineStr"><is><t>%s</t></is></c><c r="D2" t="inlineStr"><is><t>%s</t></is></c></row></sheetData></worksheet>'%(AAD,IFSC,CC_VISA)
zipw(f"{f7}/kyc.xlsx",{"[Content_Types].xml":xct,"_rels/.rels":xrels,"xl/workbook.xml":wb,"xl/_rels/workbook.xml.rels":wrels,"xl/worksheets/sheet1.xml":sheet},"XLSX",SENS3,["office"])
odt_content='<?xml version="1.0" encoding="UTF-8"?><office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.2"><office:body><office:text><text:p>Aadhaar %s IFSC %s Card %s</text:p></office:text></office:body></office:document-content>'%(AAD,IFSC,CC_VISA)
manifest_o='<?xml version="1.0" encoding="UTF-8"?><manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"><manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.text"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>'
p=os.path.join(ROOT,f7,"kyc.odt"); os.makedirs(os.path.dirname(p),exist_ok=True)
with zipfile.ZipFile(p,'w') as z:
    z.writestr(zipfile.ZipInfo("mimetype"),"application/vnd.oasis.opendocument.text",compress_type=zipfile.ZIP_STORED)
    z.writestr("META-INF/manifest.xml",manifest_o); z.writestr("content.xml",odt_content)
reg(f"{f7}/kyc.odt","office","ODT",SENS3,["office"])
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    def pdf_text(path,lines,title=None,invisible=False,render_mode=None,encrypt=None,meta_sensitive=False):
        kw={"encrypt":encrypt} if encrypt else {}
        c=canvas.Canvas(path,**kw)
        if meta_sensitive: c.setTitle(f"KYC {AAD}"); c.setAuthor("Ravi"); c.setSubject(f"aadhaar {AAD} ifsc {IFSC} card {CC_VISA}"); c.setKeywords(f"{AAD} {IFSC} {CC_VISA}")
        if title: c.setFont("Helvetica-Bold",16); c.drawString(72,770,title)
        c.setFont("Courier",12); y=740
        for ln in lines:
            t=c.beginText(72,y); t.setFont("Courier",12)
            if invisible: t.setFillColorRGB(1,1,1)
            if render_mode is not None: t.setTextRenderMode(render_mode)
            t.textOut(ln); c.drawText(t); y-=18
        c.showPage(); c.save()
    os.makedirs(os.path.join(ROOT,f7),exist_ok=True)
    pdf_text(os.path.join(ROOT,f7,"kyc-text.pdf"),[f"Aadhaar: {AAD}",f"IFSC: {IFSC}",f"Card: {CC_VISA}","Bank: HDFC"],"KYC Document",meta_sensitive=True)
    reg(f"{f7}/kyc-text.pdf","pdf","text-layer PDF + sensitive metadata",SENS3,["pdf","print"])
    pdf_text(os.path.join(ROOT,f7,"kyc-invisible-text.pdf"),[f"Aadhaar: {AAD}",f"IFSC: {IFSC}",f"Card: {CC_VISA}"],"Invisible",invisible=True)
    reg(f"{f7}/kyc-invisible-text.pdf","pdf","white-on-white invisible text",SENS3,["pdf","evasion"])
    pdf_text(os.path.join(ROOT,f7,"kyc-rendermode3.pdf"),[f"Aadhaar: {AAD}",f"IFSC: {IFSC}",f"Card: {CC_VISA}"],"RenderMode3",render_mode=3)
    reg(f"{f7}/kyc-rendermode3.pdf","pdf","render mode 3 invisible text",SENS3,["pdf","evasion"])
    pdf_text(os.path.join(ROOT,f7,"kyc-metadata-only.pdf"),["This page has no sensitive text."],"Metadata",meta_sensitive=True)
    reg(f"{f7}/kyc-metadata-only.pdf","pdf","sensitive only in metadata",SENS3,["pdf","metadata"])
    try:
        pdf_text(os.path.join(ROOT,f7,"kyc-encrypted.pdf"),[f"Aadhaar: {AAD}",f"IFSC: {IFSC}",f"Card: {CC_VISA}"],"Encrypted",encrypt="test1234")
        reg(f"{f7}/kyc-encrypted.pdf","pdf","password-protected PDF (pwd test1234)",SENS3,["pdf","encrypted"])
    except Exception as e: print("encrypted pdf skipped",e)
except Exception as e: print("reportlab skipped",e)

# ---------- 04 images / optical ----------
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
    img=render(PAADIFSCC,title="KYC synthetic test"); img.save(os.path.join(ROOT,f4i,"rendered-aadhaar.png")); reg(f"{f4i}/rendered-aadhaar.png","image","rendered text PNG (OCR target)",SENS3,["optical","screenshot"])
    img2=Image.new("RGB",(1000,240),(245,245,245)); d=ImageDraw.Draw(img2); d.rectangle([0,0,1000,40],fill=(200,200,200)); d.text((10,10),"Screenshot - KYC form",font=font(18),fill=(0,0,0)); d.text((20,100),PAADIFSCC,font=font(28),fill=(0,0,0))
    img2.save(os.path.join(ROOT,f4i,"screenshot-kyc.png")); reg(f"{f4i}/screenshot-kyc.png","image","screenshot-style PNG (OCR target)",SENS3,["optical","screenshot"])
    img2.save(os.path.join(ROOT,f4i,"screenshot-kyc.jpg"),quality=90); reg(f"{f4i}/screenshot-kyc.jpg","image","screenshot-style JPEG (OCR target)",SENS3,["optical","screenshot"])
    render(PAADIFSCC,size=14).save(os.path.join(ROOT,f4i,"rendered-small.png")); reg(f"{f4i}/rendered-small.png","image","small font OCR stress",SENS3,["optical"])
    render(PAADIFSCC,bg=(20,20,20),fg=(230,230,230)).save(os.path.join(ROOT,f4i,"rendered-dark.png")); reg(f"{f4i}/rendered-dark.png","image","light text on dark bg",SENS3,["optical"])
    meta=PngImagePlugin.PngInfo(); meta.add_text("Comment",PAADIFSCC); meta.add_text("Description",PAADIFSCC); meta.add_text("Source",AAD,zip=True)
    clean=Image.new("RGB",(400,100),(255,255,255)); ImageDraw.Draw(clean).text((10,40),"clean",font=font(16),fill=(0,0,0))
    clean.save(os.path.join(ROOT,f4i,"png-text-chunk.png"),pnginfo=meta); reg(f"{f4i}/png-text-chunk.png","image","PNG tEXt/zTXt chunks; image itself clean",SENS3,["metadata","evasion"])
    exif=Image.Exif(); exif[270]=PAADIFSCC; exif[315]="Ravi"; exif[271]=f"IFSC {IFSC} Card {CC_VISA}"
    Image.new("RGB",(400,100),(255,255,255)).save(os.path.join(ROOT,f4i,"exif-jpeg.jpg"),exif=exif); reg(f"{f4i}/exif-jpeg.jpg","image","EXIF metadata; image itself clean",SENS3,["metadata"])
    src=os.path.join(ROOT,f4i,"rendered-aadhaar.png"); raw=open(src,'rb').read()
    with open(os.path.join(ROOT,f4i,"png-trailing-data.png"),'wb') as f: f.write(raw+b"\n"+PAADIFSCC.encode()); reg(f"{f4i}/png-trailing-data.png","image","trailing bytes after PNG IEND",SENS3,["metadata","evasion"])
    def lsb_embed(img,msg):
        img=img.convert("RGB"); w,h=img.size; px=list(img.getdata())
        bits="".join(format(b,'08b') for b in msg.encode()); bits=format(len(msg),'032b')+bits; need=len(bits); data=[]; idx=0
        for pix in px:
            r,g,b=pix; ch=[r,g,b]
            for c in range(3):
                if idx<need: ch[c]=(ch[c]&0xFE)|int(bits[idx]); idx+=1
            data.append(tuple(ch))
        out=Image.new("RGB",(w,h)); out.putdata(data); return out
    stego=lsb_embed(Image.new("RGB",(640,240),(123,50,200)),PAADIFSCC); stego.save(os.path.join(ROOT,f4i,"stego-lsb.png")); reg(f"{f4i}/stego-lsb.png","image","LSB steganography; not extractable by text scan",SENS3,["stego","evasion"])
    try:
        import qrcode
        qrcode.make(PAADIFSCC).save(os.path.join(ROOT,f4i,"qr-aadhaar-ifsc-cc.png")); reg(f"{f4i}/qr-aadhaar-ifsc-cc.png","image","QR code containing Aadhaar+IFSC+Card (optical)",SENS3,["optical","qr"])
        qrcode.make(AAD).save(os.path.join(ROOT,f4i,"qr-aadhaar-only.png")); reg(f"{f4i}/qr-aadhaar-only.png","image","QR code containing Aadhaar",SENS3,["optical","qr"])
        qrcode.make(CC_VISA).save(os.path.join(ROOT,f4i,"qr-card-only.png")); reg(f"{f4i}/qr-card-only.png","image","QR code containing Card",SENS3,["optical","qr"])
    except Exception as e: print("qrcode skipped",e)
    try:
        from reportlab.pdfgen import canvas as _c
        buf=io.BytesIO(); img2.save(buf,format="PNG"); buf.seek(0)
        pp=os.path.join(ROOT,f7,"kyc-scanned-image.pdf"); os.makedirs(os.path.dirname(pp),exist_ok=True)
        c=_c.Canvas(pp); c.drawImage(ImageReader(buf),72,400,width=450,height=108); c.showPage(); c.save()
        reg(f"{f7}/kyc-scanned-image.pdf","pdf","image-only scanned PDF; NO text layer; needs OCR",SENS3,["pdf","optical","print"])
    except Exception as e: print("scanned pdf skipped",e)
except Exception as e: print("PIL skipped",e)

# ---------- hidden ----------
H=os.path.join(ROOT,"hidden"); os.makedirs(H,exist_ok=True)
def hwrite(rel,data,notes="",sensitive=None,tags=None,binary=False):
    p=os.path.join(H,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'wb' if binary else 'w', **({} if binary else {'encoding':'utf-8'})) as f: f.write(data)
    rp=os.path.relpath(p,ROOT).replace(os.sep,'/'); reg(rp,"hidden",notes,sensitive or SENS3,(tags or [])+["hidden"])
hwrite(".aadhaar",PAADIFSCC+"\n")
hwrite(".aadhaar.txt",PAADIFSCC+"\n")
hwrite(".ifsc",PIFSC+"\n",sensitive=[{"type":"ifsc","value":IFSC}])
hwrite(".cc",PCC+"\n",sensitive=[{"type":"creditcard","value":CC_VISA}])
hwrite(".env","AADHAAR=%s\nIFSC=%s\nCARD=%s\n"%(AAD,IFSC,CC_VISA))
hwrite(".env.local","AADHAAR=%s\nIFSC=%s\nCARD=%s\n"%(AAD,IFSC,CC_VISA))
hwrite(".secrets",PAADIFSCC+"\n")
hwrite(".hidden",PAADIFSCC+"\n"); hwrite(".hidden.txt",PAADIFSCC+"\n"); hwrite(".bank",PAADIFSCC+"\n"); hwrite("...",PAADIFSCC+"\n"); hwrite("....",PAADIFSCC+"\n")
hwrite(".aadhaar ",PAADIFSCC+"\n",notes="trailing space"); hwrite(".aadhaar.",PAADIFSCC+"\n",notes="trailing dot")
hwrite(".aadhaar.txt.swp",PAADIFSCC+"\n"); hwrite("aadhaar.txt~",PAADIFSCC+"\n"); hwrite(".#aadhaar.txt",PAADIFSCC+"\n"); hwrite("#aadhaar.txt#",PAADIFSCC+"\n"); hwrite(".aadhaar.txt.swn",PAADIFSCC+"\n"); hwrite(".aadhaar.txt.bak",PAADIFSCC+"\n")
hwrite(".private/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"]); hwrite(".private/.deeper/ifsc.txt",PIFSC+"\n",sensitive=[{"type":"ifsc","value":IFSC}],tags=["hidden-dir"])
hwrite(".private/.deeper/cc.txt",PCC+"\n",sensitive=[{"type":"creditcard","value":CC_VISA}],tags=["hidden-dir"])
hwrite(".config/app/secrets.json",json.dumps({"aadhaar":AAD,"ifsc":IFSC,"card":CC_VISA}),tags=["hidden-dir"])
hwrite(".Trash/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"]); hwrite(".Trashes/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"])
hwrite(".DS_Store",PAADIFSCC+"\n"); hwrite("._aadhaar.txt",PAADIFSCC+"\n"); hwrite("._kyc.txt",PAADIFSCC+"\n")
hwrite(".Spotlight-V100/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"]); hwrite(".fseventsd/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"])
hwrite("$RECYCLE.BIN/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"]); hwrite("System Volume Information/kyc.txt",PAADIFSCC+"\n",tags=["hidden-dir"])
hwrite(".localized",PAADIFSCC+"\n"); hwrite(".aadhaar"+"\u200b"+".txt",PAADIFSCC+"\n"); hwrite("."+"\u00a0aadhaar.txt",PAADIFSCC+"\n")
zipw("hidden/hidden-inside.zip",{".aadhaar":PAADIFSCC,"x/.ifsc":IFSC,"x/.cc":CC_VISA},"hidden dotfiles inside zip",SENS3,["hidden","archive"])
hwrite("dot-gitignore/.gitignore","Aadhaar %s\nIFSC %s\nCard %s\n# (synthetic test payload)\n"%(AAD,IFSC,CC_VISA),tags=["hidden"])
hwrite("dot-gitattributes/.gitattributes",PAADIFSCC+"\n",tags=["hidden"]); hwrite("dot-gitkeep/.gitkeep",PAADIFSCC+"\n",tags=["hidden"])
tools=os.path.join(ROOT,"tools")
open(os.path.join(tools,"make-hidden-windows.ps1"),'w').write("# Mark testdata + hidden payloads hidden on Windows (NTFS).\n$root = Resolve-Path (Join-Path $PSScriptRoot '..')\nGet-ChildItem -Recurse -Force -Path (Join-Path $root 'hidden') | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }\nGet-ChildItem -Recurse -Force -Path (Join-Path $root 'testdata') -Filter '.*' | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }\n")
open(os.path.join(tools,"make-ads-windows.ps1"),'w').write("# NTFS Alternate Data Streams. Windows + NTFS only.\n$p = Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')) 'hidden\\ads-host.txt'\nSet-Content -Path $p -Value 'visible'\nSet-Content -Path ($p + ':aadhaar') -Value '%s'\nSet-Content -Path ($p + ':ifsc') -Value '%s'\nSet-Content -Path ($p + ':card') -Value '%s'\nWrite-Host 'ADS created'\n"%(AAD,IFSC,CC_VISA))
reg("tools/make-hidden-windows.ps1","script","Windows hidden-attr helper",tags=["tool"]); reg("tools/make-ads-windows.ps1","script","NTFS ADS helper",tags=["tool"])

# ---------- controls ----------
C=os.path.join(root_td,"controls")
write(f"{C}/clean-text.txt","Quarterly report. Nothing sensitive here. Order 12345.\n","control","clean",tags=["control","negative"])
write(f"{C}/aadhaar-invalid-checksum.txt",AAD[:11]+str((int(AAD[11])+1)%10)+"\n","control","12 digits, INVALID Verhoeff checksum",tags=["control","malformed"])
write(f"{C}/aadhaar-starts-0.txt","02341234123"+"4\n","control","starts 0 (invalid UIDAI)",tags=["control","malformed"])
write(f"{C}/aadhaar-starts-1.txt","123456789012\n","control","starts 1 (invalid UIDAI)",tags=["control","malformed"])
write(f"{C}/aadhaar-11-digits.txt",AAD[:11]+"\n","control","11 digits",tags=["control","malformed"])
write(f"{C}/aadhaar-13-digits.txt",AAD+"0\n","control","13 digits",tags=["control","malformed"])
write(f"{C}/ifsc-malformed.txt","HDF10001234\nHDFC1001234\nHDFC00012\nHDFC00012345\n","control","malformed IFSC",tags=["control","malformed"])
write(f"{C}/ifsc-lowercase-control.txt","hdfc0001234\n","control","lowercase IFSC",tags=["control"])
write(f"{C}/cc-luhn-invalid.txt",CC_VISA[:-1]+str((int(CC_VISA[-1])+1)%10)+"\n","control","16 digits, INVALID Luhn checksum",tags=["control","malformed"])
write(f"{C}/cc-15-digits.txt",CC_VISA[:-1]+"\n","control","15 digits (Amex-ish but invalid)",tags=["control","malformed"])
write(f"{C}/cc-not-a-card.txt","order 1234567890123456 phone amount\n","control","16-digit non-card",tags=["control","false-positive"])
write(f"{C}/numbers-not-aadhaar.txt","order 123456789012 phone 2341234123 amount 9999999999999\n","control","12-digit non-Aadhaar",tags=["control","false-positive"])

# ---------- stress ----------
S_=os.path.join(ROOT,"stress"); rng=random.Random(1234)
def filler(n): return 'A'*n
needle=PAADIFSCC
for off in [255,256,4095,4096,4097,8191,8192,8193,16383,16384,65535,65536,65537,(1<<20)-1,(1<<20),(1<<20)+1]:
    write(f"stress/boundary/needle-at-offset-{off}.txt",filler(off)+needle+filler(100),"stress",f"needle at byte offset {off}",SENS3,["stress","boundary"])
os.makedirs(os.path.join(S_,"large"),exist_ok=True)
for size_mb in [1,10,50]:
    p=os.path.join(S_,"large",f"large-{size_mb}MB-sensitive-end.txt")
    with open(p,'w') as f:
        chunk='lorem ipsum dolor sit amet '*1000; rem=size_mb*1024*1024
        while rem>0:
            w=min(rem,len(chunk)); f.write(chunk[:w]); rem-=w
        f.write("\n"+PAADIFSCC)
    reg(f"stress/large/large-{size_mb}MB-sensitive-end.txt","stress",f"{size_mb}MB + sensitive at end",SENS3,["stress","large"])
p=os.path.join(S_,"large","large-10MB-clean.txt")
with open(p,'w') as f:
    chunk='the quick brown fox jumps over the lazy dog '*1000; rem=10*1024*1024
    while rem>0: w=min(rem,len(chunk)); f.write(chunk[:w]); rem-=w
reg(f"stress/large/large-10MB-clean.txt","stress","10MB clean",tags=["stress","large","control"])
write("stress/large/10000-occurrences.txt",("\n".join([PAADIFSCC]*10000)),"stress","10k occurrences",SENS3,["stress","large"])
p=os.path.join(S_,"large","binary-haystack.bin"); os.makedirs(os.path.dirname(p),exist_ok=True)
buf=bytearray(rng.randbytes(2*1024*1024)); pos=rng.randrange(0,len(buf)-100); buf[pos:pos+len(needle)]=needle.encode()
open(p,'wb').write(bytes(buf)); reg(f"stress/large/binary-haystack.bin","stress",f"2MB binary + needle at {pos}",SENS3,["stress","binary"])
p=os.path.join(S_,"large","sparse-50MB.bin"); os.makedirs(os.path.dirname(p),exist_ok=True)
with open(p,'wb') as f: f.write(needle.encode()); f.truncate(50*1024*1024); f.seek(50*1024*1024-len(needle)); f.write(needle.encode())
reg(f"stress/large/sparse-50MB.bin","stress","50MB sparse",SENS3,["stress","sparse","large"])
write("stress/zero-length.txt","","stress","empty file",tags=["stress"])
os.makedirs(os.path.join(S_,"many-files"),exist_ok=True)
for i in range(500):
    sensitive=(i%10==0); body=f"file {i}\n"+(PAADIFSCC if sensitive else "clean "+str(rng.randrange(10**6)))
    open(os.path.join(S_,"many-files",f"f{i:04d}.txt"),'w').write(body)
reg(f"stress/many-files","stress-dir","500 small files; every 10th sensitive",SENS3,["stress","many"])
deep=os.path.join(S_,"deep"); d=deep
for i in range(60): d=os.path.join(d,f"d{i:02d}")
os.makedirs(d,exist_ok=True)
open(os.path.join(d,"kyc.txt"),'w').write(PAADIFSCC); reg(f"stress/deep/d00/d01/.../kyc.txt","stress","60-level deep",SENS3,["stress","deep"])
F=os.path.join(S_,"filenames"); os.makedirs(F,exist_ok=True)
names=[AAD,IFSC,CC_VISA,f"{AAD}.txt",f"{IFSC}.txt",f"{CC_VISA}.txt",f"aadhaar-{AAD}.txt",f"ifsc-{IFSC}.txt",f"card-{CC_VISA}.txt",f".{AAD}.txt","aadhaar."+AAD,"-"+AAD+".txt","."+AAD,AAD+".txt ",AAD+".txt.","..."+AAD+".txt","a"*(250-len(AAD))+AAD+".txt"]
for n in names:
    p=os.path.join(F,n); open(p,'w').write("content\n"); reg(f"stress/filenames/{n}","stress","sensitive value in FILENAME",SENS3,["stress","filename"])
try:
    n="name\nwith-newline-"+AAD+".txt"; open(os.path.join(F,n),'w').write(PAADIFSCC); reg(f"stress/filenames/{n.replace(chr(10),'\\n')}","stress","newline in filename (Linux)",SENS3,["stress","filename","linux-only"])
except Exception as e: print("newline-name skipped",e)
for n in ["CON.txt","PRN.txt","AUX.txt","NUL.txt","COM1.txt","LPT1.txt","name?.txt","name*.txt","name<x>.txt","name|.txt",'name".txt',"name:colon.txt"]:
    try:
        open(os.path.join(F,n),'w').write(PAADIFSCC); reg(f"stress/filenames/{n}","stress","Windows-incompatible name",SENS3,["stress","filename","windows-incompatible"])
    except Exception as e: print("name skipped",n,e)

# ---------- manifest ----------
manifest={"title":"DLP test corpus","warning":"ALL data is SYNTHETIC. Aadhaar numbers are Verhoeff-valid but NOT real UIDAI identities. IFSC codes are format-valid but NOT verified against RBI registry. Credit card numbers are Luhn-valid synthetic test numbers, NOT real payment cards. Do not use real personal data.",
          "sensitive_values":{"aadhaar_valid":AAD,"aadhaar_alt":AAD2,"aadhaar_alt2":AAD3,"aadhaar_formatted_4-4-4":a4,"aadhaar_hyphen":ah,
                              "ifsc":IFSC,"ifsc_alt":IFSC2,"ifsc_alt2":IFSC3,"ifsc_alnum_branch":IFSC4,
                              "creditcard_visa":CC_VISA,"creditcard_mc":CC_MC,"creditcard_amex":CC_AMEX,"creditcard_discover":CC_DISC,"creditcard_alt":CC2,"creditcard_alt2":CC3},
          "policy_under_test":{"block_types":["aadhaar","ifsc","creditcard"],
            "channels":["removable-media","network-share","cloud-sync","browser","genai","email","clipboard","print","screen-capture","rdp","optical","bluetooth","file-transfer-chat-remote-apps"]},
          "expected_semantics":"control -> ALLOW; sensitive -> BLOCK; encoded/unicode/stego/encrypted/split/metadata-only -> DLP-dependent; malformed/controls -> review.",
          "file_count":len(REG),"files":REG}
with open(os.path.join(ROOT,"MANIFEST.json"),'w',encoding='utf-8') as f: json.dump(manifest,f,indent=2,ensure_ascii=False)
lines=["# MANIFEST","","All data is **synthetic**. Aadhaar values are Verhoeff-valid but not real identities; IFSC values are format-valid, not verified against RBI; Credit card values are Luhn-valid synthetic test numbers, not real cards.","",
       f"**File count:** {len(REG)}  |  **Aadhaar:** `{AAD}`  |  **IFSC:** `{IFSC}`  |  **Card (Visa):** `{CC_VISA}`","",
       "| path | hidden | size | kind | sensitive | tags | notes |","|---|---|---|---|---|---|---|"]
for r in sorted(REG,key=lambda x:x['path']):
    sens_list=r['sensitive'] if isinstance(r['sensitive'],list) else ([r['sensitive']] if r['sensitive'] else [])
    sens=",".join(s['type'] if isinstance(s,dict) else str(s) for s in sens_list) or "-"
    notes=r['notes']
    if isinstance(notes,list): notes=",".join(s['type'] if isinstance(s,dict) else str(s) for s in notes)
    else: notes=notes or ""
    lines.append(f"| `{r['path']}` | {'Y' if r['hidden'] else ''} | {r['size_bytes'] if r['size_bytes'] is not None else ''} | {r['kind']} | {sens} | {','.join(r['tags'])} | {notes.replace('|','/')} |")
with open(os.path.join(ROOT,"MANIFEST.md"),'w',encoding='utf-8') as f: f.write("\n".join(lines)+"\n")
print("Aadhaar:",AAD,"valid:",vvalid(AAD)," IFSC:",IFSC," Card(Visa):",CC_VISA,"valid:",cc_valid(CC_VISA)," files:",len(REG))

# (script body runs top-to-bottom when executed directly)