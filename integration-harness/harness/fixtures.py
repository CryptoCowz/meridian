"""Deterministic, synthetic iManage-shaped fixtures. No real client material."""
from pathlib import Path
import hashlib, json, zipfile
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / 'fixtures'
WATERMARK = 'SYNTHETIC FICTIONAL MATERIAL — NOT CLIENT DATA'

AGREEMENT = '''PROJECT ATLAS — STOCK PURCHASE AGREEMENT
Synthetic demonstration contract. Harlow & Finch LLP is fictional.
§7.3 Indemnity cap. The Company indemnifies Purchaser for breaches, subject to the synthetic three-times cap described in this clause.
§10.2 Need-to-know access. The disclosure schedule is subject to a document-level need-to-know access wall for a fourteen-day window.
§12.1 Notices. Deliver notices to the principal executive office, with a copy to the designated counsel address.
'''


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def make_docx(path, text):
    body = ''.join('<w:p><w:r><w:t xml:space="preserve">' + escape(line) + '</w:t></w:r></w:p>' for line in text.splitlines())
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml', '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>' + body + '<w:sectPr/></w:body></w:document>')


def make_xlsx(path, text):
    cells = ''.join('<c t="inlineStr" r="A' + str(i+1) + '"><is><t>' + escape(line) + '</t></is></c>' for i, line in enumerate(text.splitlines()))
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheets><sheet name="Disclosure" sheetId="1" r:id="rId1" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/></sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr('xl/worksheets/sheet1.xml', '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row>' + cells + '</row></sheetData></worksheet>')


def make_pdf(path, text, pages=1, large=False):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.pagesizes import LETTER
    c = Canvas(str(path), pagesize=LETTER, pageCompression=0)
    for page in range(pages):
        c.setFont('Helvetica', 11)
        c.drawString(45, 744, WATERMARK)
        y = 710
        for line in (text.splitlines() if page == 0 else ['Appendix page ' + str(page+1) + ' — synthetic only.']):
            words, linebuf = line.split(), ''
            for word in words:
                trial = linebuf + ' ' + word
                if len(trial) > 86:
                    c.drawString(45, y, linebuf)
                    y -= 17
                    linebuf = word
                else:
                    linebuf = trial
            c.drawString(45, y, linebuf)
            y -= 22
        if large:
            c.saveState(); c.setFillColorRGB(.72,.78,.82); c.setFont('Courier',4)
            import hashlib
            for row in range(40):
                filler=''.join(hashlib.sha256((str(page)+':'+str(row)+':'+str(chunk)).encode()).hexdigest() for chunk in range(5))
                c.drawString(30,725-row*11,filler)
            c.restoreState()
        if large:
            c.setFillColorRGB(.94, .96, .98)
            for x in range(12):
                c.rect(45 + x*43, 45, 40, 360, fill=1, stroke=0)
        c.showPage()
    c.save()


def make_scanned_pdf(path):
    from PIL import Image, ImageDraw, ImageFont
    from reportlab.pdfgen.canvas import Canvas
    image = Image.new('RGB', (1200, 1550), '#f4f1e9')
    draw = ImageDraw.Draw(image)
    font_path = next((p for p in [Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), ROOT/'fonts'/'sourceserif4_v15_vEFy2_tTDB4M7-auWDN0ahZJW3IX2ih5nk3AucvUHf6OAVIJmeUDygwjiiVqrhw.ttf'] if p.exists()), None)
    if font_path is None: font_path = next(ROOT.glob('**/*.ttf'), None)
    if font_path is None: raise RuntimeError('A local TrueType font is required for the scanned fixture')
    font = ImageFont.truetype(str(font_path), 28)
    draw.text((70, 80), WATERMARK, fill='#796954', font=font)
    draw.text((70, 160), 'SCANNED EXHIBIT A', fill='#242424', font=ImageFont.truetype(font.path, 42))
    draw.text((70, 260), 'Illustrative executed-page image.\nOCR is deliberately unavailable in this test.\nNo actual execution or legal authority is implied.', fill='#333333', font=font, spacing=20)
    raw = FIXTURES / '_scan.jpg'; raw.parent.mkdir(parents=True, exist_ok=True); image.save(raw, quality=88)
    c = Canvas(str(path)); c.drawImage(str(raw), 0, 0, width=612, height=792); c.save(); raw.unlink()


DOCS = [
    dict(id='atlas-spa', workspace='atlas', title='Stock Purchase Agreement', version=12, file='atlas-spa-v12.pdf', content_type='application/pdf', privileged=True, text=AGREEMENT),
    dict(id='atlas-spa', workspace='atlas', title='Stock Purchase Agreement — partner markup', version=11, file='atlas-spa-v11.pdf', content_type='application/pdf', privileged=True, text='STOCK PURCHASE AGREEMENT\nPartner markup v11. Synthetic only.\n§7.3 Indemnity cap: the earlier cap is being negotiated.\nNo §10.2 access clause in this older version.'),
    dict(id='atlas-amendment', workspace='atlas', title='SPA §7.3 Approved Amendment', version=1, file='atlas-amendment-v1.docx', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document', text='SYNTHETIC AMENDMENT\n§7.3 Indemnity cap approved at three times fees.\nStaged separately from the agreement body. No execution implied.'),
    dict(id='atlas-board', workspace='atlas', title='Board Consent — Financing', version=2, file='atlas-board-v2.pdf', content_type='application/pdf', privileged=True, text='SYNTHETIC BOARD RECORD\nResolution: approve the financing subject to legal review.\nBoard record references v12. Signing set must be checked separately.\nFictional board and fictional officers.'),
    dict(id='atlas-signatures', workspace='atlas', title='Signature Checklist', version=1, file='atlas-signatures-v1.docx', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document', text='SYNTHETIC SIGNING SET\n5 of 8 signature pages uploaded.\nPages 6, 7 and 8 are outstanding.\nSynthetic Larkin LLP is client counsel; no actual signatures exist.'),
    dict(id='atlas-disclosure', workspace='atlas', title='Disclosure Schedule', version=9, file='atlas-disclosure-v9.xlsx', content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', privileged=True, text='SYNTHETIC DISCLOSURE SCHEDULE\nTab 2.4 Data security: illustrative remediation evidence is incomplete.\nExclusion: uncertain vendor continuity timeline.\nClause §10.2: document-level access wall applies.'),
    dict(id='atlas-internal', workspace='atlas', title='Privileged Counsel Notes', version=1, file='atlas-internal-v1.pdf', content_type='application/pdf', privileged=True, restricted=True, text='PRIVILEGED AND CONFIDENTIAL — SYNTHETIC INTERNAL NOTES\nPartner advice on indemnity negotiation.\nThis is fictional legal work product; no attorney-client relationship exists.'),
    dict(id='atlas-spm', workspace='atlas', title='Restricted SPM Security Memo', version=1, file='atlas-spm-v1.pdf', content_type='application/pdf', privileged=True, restricted=True, spm_required=True, text='RESTRICTED SPM WALL — SYNTHETIC ONLY\nDocument-level wall Atlas-07, fourteen-day simulated access.\nNo real security-system permission or certification is implied.'),
    dict(id='atlas-scan', workspace='atlas', title='Scanned Exhibit A', version=1, file='atlas-scan-v1.pdf', content_type='application/pdf', extract_status='scan_no_ocr', text=None),
    dict(id='atlas-large', workspace='atlas', title='Large Diligence Appendix', version=1, file='atlas-large-v1.pdf', content_type='application/pdf', text='LARGE SYNTHETIC APPENDIX\nIllustrative diligence appendix. Pagination and byte-range tests only.\nThis document is not evidence of a real transaction.', pages=160, large=True),
    dict(id='atlas-duplicate', workspace='atlas', title='Stock Purchase Agreement', version=3, file='atlas-duplicate-v3.pdf', content_type='application/pdf', text='SYNTHETIC DUPLICATE-TITLE EXHIBIT\nSame title as the agreement, but a distinct document identifier.\nThis is deliberately not the operative agreement.'),
    dict(id='atlas-missing-meta', workspace='atlas', title='Unprofiled Contract Draft', version=1, file='atlas-missing-meta-v1.pdf', content_type='application/pdf', text='SYNTHETIC DRAFT\nJurisdiction and client metadata are missing.\nDo not infer New York or treat this as a calibrated cohort match.', missing_metadata=True),
    dict(id='client-summary', workspace='client-room', title='Client-Safe Deal Summary', version=1, file='client-summary-v1.pdf', content_type='application/pdf', client_safe=True, text='CLIENT-SAFE SYNTHETIC SUMMARY\nApproved budget and client-facing next steps only.\nNo privileged internal notes or counsel work product.\nThis is not an authorization to release legal advice.'),
    dict(id='client-consent', workspace='client-room', title='Client Consent Record', version=1, file='client-consent-v1.docx', content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document', client_safe=True, text='SYNTHETIC CLIENT CONSENT\nSignature restart requires fresh v13 uploads and human confirmation.\nFictional client. No actual consent, signature or legal release exists.'),
]


def generate():
    content = FIXTURES / 'content'; content.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.rmtree(content)
    content.mkdir(parents=True, exist_ok=True)
    versions, seen, unique_ids = [], set(), set()
    for spec in DOCS:
        p = content / spec['file']; p.parent.mkdir(parents=True, exist_ok=True); unique_ids.add(spec['id']); key = (spec['id'], spec['version']); assert key not in seen; seen.add(key)
        if spec.get('extract_status') == 'scan_no_ocr':
            make_scanned_pdf(p)
        elif p.suffix == '.docx':
            make_docx(p, spec['text'])
        elif p.suffix == '.xlsx':
            make_xlsx(p, spec['text'])
        else:
            make_pdf(p, spec['text'], pages=spec.get('pages', 1), large=spec.get('large', False))
        data = p.read_bytes(); assert data.startswith(b'%PDF') or zipfile.is_zipfile(p), p
        row = {k: v for k, v in spec.items() if k not in ['text', 'file', 'pages', 'large']}
        row.update({'file': str(p.relative_to(FIXTURES)), 'bytes': len(data), 'sha256': checksum(data), 'revision': 1, 'synthetic': True, 'watermark': WATERMARK, 'text_sha256': checksum(spec['text'].encode()) if spec.get('text') else None})
        versions.append(row)
    manifest = {'format_version': '1.0', 'synthetic': True, 'live_connected': False, 'fixture_versions': versions, 'documents': len(unique_ids), 'versions': len(versions), 'unique_documents': len(unique_ids), 'version_count': len(versions), 'formats': ['PDF', 'DOCX', 'XLSX', 'scanned PDF']}
    (FIXTURES/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest


if __name__ == '__main__':
    print(json.dumps(generate(), indent=2))
