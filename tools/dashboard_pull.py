"""MSC Supabase public.dashboard_rows → dashboard/data/<탭>.json (대시보드 자료의 원본, 예전 구글 시트 대체).

python tools/dashboard_pull.py        # 7개 탭 읽어 바뀐 탭만 파일을 고치고 결과를 JSON 한 줄로 출력
공개(publishable) 키는 운영 페이지에 이미 들어 있는 값을 코스텝_경영진단_리드디벨롭.html 에서 읽는다. 비밀 키 불필요.
쓰기(행 추가·수정)는 tools/dashboard_sql.py 로 SQL 을 만들어 Supabase SQL 편집기에서 실행.
"""
import json, re, sys, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'dashboard' / 'data'
URL = 'https://yddencwikwzllnsoalbg.supabase.co/rest/v1/dashboard_rows'
COLS = {  # 대시보드 표의 열 순서(jsonb 는 키 순서를 바꾸므로 여기서 되돌림)
    'defects': ['id', '결함', '분류', '고객영향', '상태', '버전'],
    'scenarios': ['id', '시나리오', '처음', '지금'],
    'pdf_compare': ['경우', '원본', '개발본', '기대', '설명'],
    'pdf_checks': ['점검', '자료', '규모', '서식', 'PDF쪽', '빠진글자', '가로잘림'],
    'roadmap': ['단계', '이름', '내용', '완료', '전체', '상태', '관문'],
    'requests': ['번호', '요청', '대응', '단계', '상태'],
    'actions': ['담당', '항목', '단계'],
}


def key():
    html = (ROOT / '코스텝_경영진단_리드디벨롭.html').read_text(encoding='utf-8')
    return re.search(r'sb_publishable_[A-Za-z0-9_-]+', html).group(0)


def main():
    k = key()
    req = urllib.request.Request(URL + '?select=tab,row_no,data&order=tab,row_no', headers={'apikey': k})
    rows = json.load(urllib.request.urlopen(req, timeout=30))
    out = {'changed': [], 'same': [], 'counts': {}}
    for tab, cols in COLS.items():
        items = [r['data'] for r in rows if r['tab'] == tab]
        ordered = [{c: d[c] for c in cols if c in d} | {c: v for c, v in d.items() if c not in cols} for d in items]
        out['counts'][tab] = len(ordered)
        p = DATA / f'{tab}.json'
        old = json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
        if old == ordered:
            out['same'].append(tab)
            continue
        if not ordered and old:  # 표가 비어 돌아오면 사고일 수 있어 덮지 않음
            out.setdefault('skipped_empty', []).append(tab)
            continue
        p.write_text(json.dumps(ordered, ensure_ascii=False), encoding='utf-8')
        out['changed'].append(tab)
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    main()
