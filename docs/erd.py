import json
import subprocess
from pathlib import Path

sql = """
SELECT json_object_agg(relname, json_build_object(
 'cols', (SELECT json_agg(json_build_array(attname,format_type(atttypid,atttypmod),
 attnotnull,attidentity,pg_get_expr(adbin,adrelid),col_description(t.oid,attnum)) ORDER BY attnum)
 FROM pg_attribute LEFT JOIN pg_attrdef ON adrelid=attrelid AND adnum=attnum
 WHERE attrelid=t.oid AND attnum>0 AND NOT attisdropped),
 'keys', (SELECT json_agg(json_build_object('name',conname,'kind',contype,
 'def',pg_get_constraintdef(c.oid),'target',r.relname,
 'fields',ARRAY(SELECT attname FROM unnest(conkey) k JOIN pg_attribute ON attrelid=t.oid AND attnum=k),
 'refs',ARRAY(SELECT attname FROM unnest(confkey) k JOIN pg_attribute ON attrelid=r.oid AND attnum=k))
 ORDER BY conname) FROM pg_constraint c LEFT JOIN pg_class r ON r.oid=confrelid WHERE conrelid=t.oid),
 'idx',(SELECT json_agg(indexdef ORDER BY indexname) FROM pg_indexes WHERE schemaname='public' AND tablename=t.relname)
 ) ORDER BY relname)
 FROM pg_class t WHERE relnamespace='public'::regnamespace AND relkind IN ('r','p')
"""
raw = subprocess.check_output(
    ['docker','compose','exec','-T','db','sh','-c',
     'psql -XAtq -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"'],
    input=sql.encode())
data = json.loads(raw)
for name, table in data.items():
    table['keys'] = table['keys'] or []
    print(name, len(table['cols']), *[k['fields'][0] for k in table['keys'] if k['kind']=='f'])
folder = Path(__file__).parent
html = (folder/'template.html').read_text(encoding='utf8')
(folder/'ER.html').write_text(html.replace('__DATA__', json.dumps(data).replace('<',r'\u003c')),encoding='utf8')
