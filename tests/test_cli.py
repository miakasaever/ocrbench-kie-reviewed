import unittest,tempfile,subprocess,sys,json
from pathlib import Path
from kie_reviewed.io import load_dataset,load_jsonl,DEFAULT_DATASET
ROOT=Path(__file__).resolve().parents[1]
class CLITests(unittest.TestCase):
 def run_cli(self,*args):
  return subprocess.run([sys.executable,'-m','kie_reviewed',*map(str,args)],cwd=ROOT,capture_output=True,text=True)
 def test_export_no_answers(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'inputs.jsonl';r=self.run_cli('export-inputs','--output',p);self.assertEqual(r.returncode,0,r.stderr)
   rows=load_jsonl(p);self.assertEqual(len(rows),794)
   for row in rows:self.assertFalse(set(row)&{'fields','accepted','rule','original_question','requires_new_inference'})
   self.assertNotEqual(self.run_cli('export-inputs','--output',p).returncode,0)
 def test_example_scoring(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'score.json';r=self.run_cli('score','--dataset','examples/dataset.jsonl','--predictions','examples/predictions.jsonl','--output',p);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(p.read_text())['groups']['synthetic']['macro'],1)
 def test_duplicate_dataset(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'data.jsonl';row=DEFAULT_DATASET.read_text().splitlines()[0];p.write_text(row+'\n'+row+'\n')
   with self.assertRaisesRegex(ValueError,'DUPLICATE_DATASET'):load_dataset(p)
 def test_unknown_rule(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'data.jsonl';row=load_dataset()[0];next(iter(row['fields'].values()))['rule']={'kind':'guess'};p.write_text(json.dumps(row)+'\n')
   with self.assertRaisesRegex(ValueError,'UNKNOWN_RULE'):load_dataset(p)
 def test_duplicate_json_key(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'p.jsonl';p.write_text('{"answer":1,"answer":2}\n')
   with self.assertRaisesRegex(ValueError,'DUPLICATE_JSON_KEY'):load_jsonl(p)
 def test_stale_dataset_question(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'data.jsonl';row=load_dataset()[0];row['question']+='changed';p.write_text(json.dumps(row)+'\n')
   with self.assertRaisesRegex(ValueError,'QUESTION_HASH'):load_dataset(p)
