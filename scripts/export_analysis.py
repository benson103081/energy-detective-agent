"""Publish a separate two-page copy of the in-document course analysis."""
from pathlib import Path
import pymupdf as fitz

DEST=Path(__file__).resolve().parents[1]/'deliverables'

def extract():
    target=DEST.parent/'.media'/'review'/'DIC3-analysis.pdf'
    target.parent.mkdir(parents=True,exist_ok=True)
    staged=target.with_suffix('.new.pdf')
    with fitz.open(DEST/'Report.pdf') as source, fitz.open() as out:
        assert len(source)==25
        pages=[i for i,p in enumerate(source) if 'DIC3/' in ''.join(p.get_text().split())]
        assert pages==[22,23],pages
        out.insert_pdf(source,from_page=pages[0],to_page=pages[-1])
        # Word specifies a direct RGB transparency group on each page.
        # insert_pdf omits it, which changes anti-aliased text and line colours.
        for i,n in enumerate(pages):
            kind,group=source.xref_get_key(source[n].xref,'Group')
            if kind=='dict' and ' R' not in group:
                out.xref_set_key(out[i].xref,'Group',group)
        out.xref_set_key(out.pdf_catalog(),'Lang','(zh-TW)')
        out.set_metadata({'title':'Energy Detective｜DIC3 專題解析','author':'第 3 組',
                          'subject':'技術白皮書第 23–24 頁，保留原頁碼'})
        out.set_toc([[1,'提案與實作的對照',1],[1,'從設計到驗證',2]])
        out.save(staged,garbage=4,deflate=True)
    staged.replace(target)
    print('DIC3 analysis exported from pp. 23-24')

if __name__=='__main__':
    extract()
