"""대시보드 자료(dashboard/data/*.json) → MSC Supabase public.dashboard_rows 로 넣는 SQL 생성.

python tools/dashboard_sql.py            # 표 만들기 + 7개 탭 전체 다시 넣기 SQL 을 표준출력으로
python tools/dashboard_sql.py defects    # 해당 탭만 다시 넣기

Supabase 대시보드 SQL 편집기에 붙여 실행한다(postgres 권한). 웹에는 읽기만 열려 있다(anon select).
"""
import json, sys, pathlib

TABS = ['defects', 'scenarios', 'pdf_compare', 'pdf_checks', 'roadmap', 'requests', 'actions']
DATA = pathlib.Path(__file__).resolve().parent.parent / 'dashboard' / 'data'

SCHEMA = """create table if not exists public.dashboard_rows (
  tab text not null,
  row_no int not null,
  data jsonb not null,
  updated_at timestamptz not null default now(),
  primary key (tab, row_no)
);
comment on table public.dashboard_rows is '개발 진행 현황 대시보드 원본(예전 구글 시트 대체). 공개 읽기, 쓰기는 SQL 편집기로만';
alter table public.dashboard_rows enable row level security;
drop policy if exists dashboard_rows_read on public.dashboard_rows;
create policy dashboard_rows_read on public.dashboard_rows for select to anon, authenticated using (true);
grant select on public.dashboard_rows to anon, authenticated;
revoke insert, update, delete on public.dashboard_rows from anon, authenticated;
"""


def q(s):
    return "'" + s.replace("'", "''") + "'"


def tab_sql(tab):
    rows = json.load(open(DATA / f'{tab}.json', encoding='utf-8'))
    out = [f"delete from public.dashboard_rows where tab = {q(tab)};"]
    if rows:
        vals = ',\n'.join(f"({q(tab)}, {i + 1}, {q(json.dumps(r, ensure_ascii=False))}::jsonb)" for i, r in enumerate(rows))
        out.append(f"insert into public.dashboard_rows (tab, row_no, data) values\n{vals};")
    return '\n'.join(out)


if __name__ == '__main__':
    tabs = sys.argv[1:] or TABS
    parts = [] if sys.argv[1:] else [SCHEMA]
    parts += [tab_sql(t) for t in tabs]
    parts.append("select tab, count(*) from public.dashboard_rows group by tab order by tab;")
    sys.stdout.reconfigure(encoding='utf-8')
    print('begin;\n' + '\n'.join(parts[:-1]) + '\ncommit;\n' + parts[-1])
