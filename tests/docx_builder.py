"""Build tiny .docx files for the check scripts' tests (zipfile only)."""
import zipfile
from typing import Optional
from xml.sax.saxutils import escape

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

STYLES_GOOD = (
    f'<w:styles {W}><w:docDefaults>'
    '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/>'
    '<w:sz w:val="24"/></w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr><w:spacing w:line="480" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
    '</w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="BodyText"><w:name w:val="Body Text"/>'
    '<w:basedOn w:val="Normal"/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/>'
    '<w:basedOn w:val="Normal"/><w:pPr><w:jc w:val="center"/></w:pPr>'
    '<w:rPr><w:b/></w:rPr></w:style>'
    '</w:styles>'
)


def core_xml(creator: str = "Abdul Rehman", last: str = "Abdul Rehman",
             description: str = "", keywords: str = "", title: str = "") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/">'
        f'<dc:title>{escape(title)}</dc:title><dc:creator>{escape(creator)}</dc:creator>'
        f'<cp:keywords>{escape(keywords)}</cp:keywords><dc:description>{escape(description)}</dc:description>'
        f'<cp:lastModifiedBy>{escape(last)}</cp:lastModifiedBy></cp:coreProperties>'
    )


def app_xml(application: str = "Microsoft Office Word", company: str = "") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f'<Application>{escape(application)}</Application><Company>{escape(company)}</Company></Properties>'
    )


def para(text: str, style: Optional[str] = None, jc: Optional[str] = None,
         line: Optional[int] = None, font: Optional[str] = None, size: Optional[int] = None,
         hanging: Optional[int] = None) -> str:
    ppr = ""
    if style:
        ppr += f'<w:pStyle w:val="{style}"/>'
    if line is not None:
        ppr += f'<w:spacing w:line="{line}" w:lineRule="auto"/>'
    if hanging is not None:
        ppr += f'<w:ind w:left="{hanging}" w:hanging="{hanging}"/>'
    if jc:
        ppr += f'<w:jc w:val="{jc}"/>'
    rpr = ""
    if font:
        rpr += f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}"/>'
    if size:
        rpr += f'<w:sz w:val="{size}"/>'
    return (f'<w:p><w:pPr>{ppr}</w:pPr><w:r><w:rPr>{rpr}</w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>')


def build(path: str, paras: list, styles: str = STYLES_GOOD, core: Optional[str] = None,
          app: Optional[str] = None, extra: Optional[dict] = None) -> str:
    body = "".join(paras)
    doc = f'<?xml version="1.0" encoding="UTF-8"?><w:document {W}><w:body>{body}</w:body></w:document>'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", styles)
        z.writestr("docProps/core.xml", core if core is not None else core_xml())
        z.writestr("docProps/app.xml", app if app is not None else app_xml())
        for name, data in (extra or {}).items():
            z.writestr(name, data)
    return path
