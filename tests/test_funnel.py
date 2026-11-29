import json,sqlite3,tempfile,unittest
from pathlib import Path
from build_dashboard import CREATE_TABLES,ROOT,build
class FunnelTests(unittest.TestCase):
 def test_ordered_sequence_retries_and_missing_steps(self):
  with sqlite3.connect(':memory:') as db:
   db.row_factory=sqlite3.Row;db.executescript(CREATE_TABLES)
   db.executemany('INSERT INTO sessions VALUES (?,?,?,?)',[(i,'G','Android','Peak') for i in range(4)])
   db.executemany('INSERT INTO events VALUES (?,?,?)',[(0,'menu_open',1),(0,'cart_add',2),(0,'cart_add',3),(0,'checkout_start',4),(0,'order_completed',5),(0,'order_completed',6),(1,'cart_add',1),(1,'menu_open',2),(1,'checkout_start',3),(1,'order_completed',4),(2,'menu_open',1),(2,'cart_add',1),(2,'checkout_start',2),(3,'order_completed',1)])
   row=dict(db.execute((ROOT/'funnel.sql').read_text()).fetchone())
   self.assertEqual([row[k] for k in ('menu_open','cart_add','checkout_start','order_completed')],[3,1,1,1])
 def test_reproducible_build_and_fully_rendered_report(self):
  with tempfile.TemporaryDirectory() as d:
   a,b=Path(d)/'a',Path(d)/'b';build(a,2,100,42);build(b,2,100,42)
   self.assertEqual((a/'summary.json').read_bytes(),(b/'summary.json').read_bytes())
   self.assertEqual((a/'funnel.csv').read_bytes(),(b/'funnel.csv').read_bytes())
   self.assertNotIn('__FUNNEL_JSON__',(a/'index.html').read_text())
   r=json.loads((a/'summary.json').read_text());self.assertEqual(r['sessions'],200)
