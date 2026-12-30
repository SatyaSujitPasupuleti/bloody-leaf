"""A deterministic, self-contained 24-section book. No personal books needed."""
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
def make_book(path):
    with ZipFile(path,'w',compression=ZIP_DEFLATED) as z:
        z.writestr('mimetype','application/epub+zip',compress_type=ZIP_STORED)
        z.writestr('META-INF/container.xml','<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="Text/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        manifest=[]; spine=[]
        for i in range(24):
            manifest.append(f'<item id="p{i}" href="{i}.xhtml" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="p{i}"/>')
            body=''.join(f'<p>On morning {j+1}, the ferry left the harbor at dawn. A runner stopped on the quay and watched the wake travel out past the lighthouse.</p>' for j in range(95))
            z.writestr(f'Text/{i}.xhtml',f'<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Morning {i}</title></head><body><h1>Morning {i+1}</h1>{body}</body></html>')
        z.writestr('Text/book.opf','<package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="uid"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Harbor Study</dc:title><dc:language>en</dc:language><dc:identifier id="uid">leaf-test-24</dc:identifier></metadata><manifest>'+''.join(manifest)+'</manifest><spine>'+''.join(spine)+'</spine></package>')
