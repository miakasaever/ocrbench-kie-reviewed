import unittest,json,sys,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'kie_reviewed/data';sys.path.insert(0,str(ROOT))
from kie_reviewed.scoring import match_value,score_answer,score_records
rows={r['id']:r for r in map(json.loads,(D/'reviewed-v2.jsonl').read_text().splitlines())}
class ReviewedTests(unittest.TestCase):
 def test_release_counts(self):
  self.assertEqual(len(rows),794);self.assertNotIn('v2-00657',rows)
  for uid in ['v2-01282','v2-01237','v2-01102','v2-01225','v2-01291']:self.assertNotIn(uid,rows)
 def test_energy_single_or_pair(self):
  f=rows['v2-00983']['fields']['CE-P1']
  for v in ['597','141','597 kJ','141 kcal','597/141','597kJ / 141kcal','141 kcal;597 kJ']:self.assertTrue(match_value(v,f),v)
 def test_energy_mismatch_rejected(self):
  f=rows['v2-00983']['fields']['CE-P1']
  for v in ['597141','1597','597 kcal','141 kJ','597/142','597/141/42','about 141','-141','597/597']:self.assertFalse(match_value(v,f),v)
 def test_blank_scope(self):
  f=rows['v2-00575']['fields']['金额']
  for v in ['','#','###']:self.assertTrue(match_value(v,f))
  for v in [None,'unknown','0']:self.assertFalse(match_value(v,f))
  self.assertFalse(match_value('#',{'accepted':['14.5元'],'rule':{'kind':'literal'}}))
 def test_blank_unknown(self):
  f={'a':{'accepted':[''],'rule':{'kind':'blank_marker'}}}
  self.assertEqual(score_answer({'a':None},f)['score'],0)
  self.assertEqual(score_answer({'a':''},f)['score'],1)
 def test_fat_decimal_and_serving(self):
  f=rows['v2-01021']['fields'];self.assertTrue(match_value('2.2g',f['TF-PS']));self.assertFalse(match_value('22g',f['TF-PS']));self.assertTrue(match_value('16g',f['SS']));self.assertFalse(match_value('18g',f['SS']))
 def test_currency_specific(self):
  f=rows['v2-00660']['fields']['金额']
  for v in ['￥14.5元','¥14.5元','14.5元','14.5']:self.assertTrue(match_value(v,f))
  for v in ['$14.5','14.6','145']:self.assertFalse(match_value(v,f))
 def test_one_backslash(self):
  r=rows['v2-00531'];k=next(k for k in r['fields'] if '\\' in k);f=r['fields'][k];v=f['accepted'][0]
  self.assertEqual(v.count('\\'),1);self.assertTrue(match_value(v.replace('\\','\\\\'),f));self.assertFalse(match_value(v.replace('\\','/'),f))
 def test_key_backslash_collision(self):
  r=rows['v2-00531'];k=next(k for k in r['fields'] if '\\' in k)
  with self.assertRaisesRegex(ValueError,'COLLISION'):score_answer({k:'x',k.replace('\\','\\\\'):'x'},r['fields'])
 def test_no_substring_or_keys_matching(self):
  f={'value':{'accepted':['23'],'rule':{'kind':'literal'}}};self.assertEqual(score_answer({'value':'123'},f)['score'],0)
  self.assertEqual(score_answer({'value':'x'},{'value':{'accepted':['value']}})['score'],0)
 def test_extra_unknown_counts(self):
  self.assertEqual(score_answer({'a':'1','extra':None},{'a':{'accepted':['1']}})['score'],.5)
 def test_stale_question(self):
  r=rows['v2-00934'];self.assertTrue(r['requires_new_inference']);self.assertIn('CE-P1',r['output_keys']);self.assertNotIn('CE-D',r['output_keys'])
  h=hashlib.sha256(r['original_question'].encode()).hexdigest()
  with self.assertRaisesRegex(ValueError,'STALE'):score_records([r],[dict(id=r['id'],question_sha256=h,answer={})])
 def test_prediction_not_subset_scoring(self):
  r=rows['v2-00500'];result=score_records([r],[]);self.assertEqual(result['groups']['v2_cn']['n'],1);self.assertEqual(result['groups']['v2_cn']['macro'],0)
 def test_bundled_hashes(self):
  m=json.loads((D/'manifest.json').read_text())
  for p,h in m['files'].items():self.assertEqual(hashlib.sha256((D/p).read_bytes()).hexdigest(),h)
 def test_corrected_question_scores(self):
  r=rows['v2-00934'];p=dict(id=r['id'],question_sha256=r['question_sha256'],answer={k:v['accepted'][0] for k,v in r['fields'].items()});self.assertEqual(score_records([r],[p])['groups']['v2_en']['macro'],1)
 def test_malformed_values_rejected(self):
  with self.assertRaisesRegex(ValueError,'VALUE_TYPE'):score_answer({'a':['1']},{'a':{'accepted':['1']}})
if __name__=='__main__':unittest.main()
