"""Disposable SQLite harness for importer logic/size checks, NOT an app store.

Does not prove PostgreSQL SQL, advisory locks, RLS, privileges, TOAST or GIN size.
"""
import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3

from .serving import canonical, import_bundle

SCHEMA = """
create table food_catalog_sources(source_key text primary key,title text,publisher text,
 source_url text,license_id text,license_url text,rights_status text default 'review_required');
create table serving_catalog_releases(id text primary key,manifest text not null,expected_foods integer,
 status text default 'staged',published_at text);
create unique index one_published on serving_catalog_releases(status) where status='published';
create table serving_foods(release_id text,source_key text,source_food_id text,name text,data_type text,
 calories_kcal text,protein_g text,carbohydrate_g text,fat_g text,additional_nutrients text,
 energy_nutrient_id text,portions text,provenance text,row_sha256 text,
 primary key(release_id,source_key,source_food_id));
create virtual table serving_search using fts5(name, content='serving_foods',content_rowid='rowid');
create trigger search_insert after insert on serving_foods begin
 insert into serving_search(rowid,name) values (new.rowid,new.name); end;
create trigger publication_check before update of status on serving_catalog_releases
 when new.status='published' and old.status<>'published' begin
 select case when (select count(*) from serving_foods where release_id=new.id)<>new.expected_foods
 then raise(abort,'Incomplete serving release') end;
 select case when exists(select 1 from json_each(new.manifest,'$.sources') s where not exists (
 select 1 from food_catalog_sources r where r.source_key=json_extract(s.value,'$.source_key')
 and r.rights_status='approved')) then raise(abort,'Serving source rights not approved') end;
 end;
"""


class Cursor:
    def __init__(self, connection):
        self.raw = connection.raw.cursor()
        self.manifest_result = False
    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.raw.close()
    def execute(self, sql, params=()):
        if 'pg_advisory_xact_lock' in sql:
            return
        self.manifest_result = sql.startswith('select manifest')
        return self.raw.execute(self.translate(sql), self.params(params))
    def executemany(self, sql, params):
        return self.raw.executemany(self.translate(sql), [self.params(p) for p in params])
    @staticmethod
    def translate(sql):
        return sql.replace('public.', '').replace('%s', '?').replace('now()', 'CURRENT_TIMESTAMP').replace(' for update', '')
    @staticmethod
    def params(values):
        return tuple(canonical(v.obj) if hasattr(v, 'obj') else v for v in values)
    def fetchone(self):
        row = self.raw.fetchone()
        return (json.loads(row[0]), *row[1:]) if row and self.manifest_result else row
    def fetchall(self):
        return self.raw.fetchall()


class Harness:
    def __init__(self, path=':memory:'):
        self.raw = sqlite3.connect(path, isolation_level=None)
        self.raw.executescript(SCHEMA)
    @contextmanager
    def transaction(self):
        self.raw.execute('begin')
        try:
            yield
            self.raw.execute('commit')
        except BaseException:
            self.raw.execute('rollback')
            raise
    def cursor(self):
        return Cursor(self)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, required=True)
    parser.add_argument('--db', type=Path, required=True)
    args = parser.parse_args()
    if args.db.exists():
        raise FileExistsError('benchmark DB must be new')
    harness = Harness(args.db)
    first = import_bundle(harness, args.bundle)
    second = import_bundle(harness, args.bundle)
    harness.raw.execute('vacuum')
    plain = sqlite3.connect(':memory:')
    plain.execute('attach database ? as src', (str(args.db.resolve()),))
    for table in ('food_catalog_sources', 'serving_catalog_releases', 'serving_foods'):
        plain.execute(f'create table {table} as select * from src.{table}')
    plain.commit()
    plain_bytes = plain.execute('pragma page_count').fetchone()[0] * plain.execute('pragma page_size').fetchone()[0]
    print(json.dumps({'harness': 'SQLite only; PostgreSQL/RLS not verified', 'first': first, 'retry': second,
                      'file_bytes': args.db.stat().st_size,
                      'plain_tables_no_indexes_bytes': plain_bytes,
                      'indexes_and_fts_overhead_bytes': args.db.stat().st_size-plain_bytes}, indent=2))
    harness.raw.close()


if __name__ == '__main__':
    main()
