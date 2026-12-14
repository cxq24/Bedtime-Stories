import unittest
from pathlib import Path
from copy import deepcopy
from gate import verify
from reading import validate, read, draft
P=Path(__file__).resolve().parents[2]/'episodes/fr002/v002'

class ReadingTests(unittest.TestCase):
    def test_meanings(self):
        for phrase,expected in [
            ('他长大了，拿起长树枝',['zhǎng','cháng']),
            ('干完活，拿干布擦树干',['gàn','gān','gàn']),
            ('石缝里长草了，一根长草',['zhǎng','cháng']),
            ('长得很像，还得留在原地',['de','hái','děi']),
            ('他小心地放到空地上',['de','dì']),
            ('往盘里数，数量',['shǔ','shù']),
            ('但还得看看，数了数，补给你',['hái','děi','shǔ','shǔ','gěi']),
            ('他得到了补给物资，数量增加了',['dé','shù'])]:
            ep={'utterances':[dict(id='t',speaker='旁白',text=phrase)]}
            row=draft(ep)[0]
            self.assertEqual([h['target'] for h in sorted(row['hints'], key=lambda h:h['index'])],expected)
            self.assertFalse(row['context_reviewed'])

    def test_fail_closed(self):
        ep=read(P/'script.snapshot.json')
        for fault in ['bad_tone','leak','missing','pending','wrong_speaker']:
            rows=deepcopy(read(P/'reading.json'))
            u=rows[9]
            if fault=='bad_tone':u['pinyin'][u['display'].index('长')]='cháng'
            if fault=='leak':u['display']=u['tts']
            if fault=='missing':rows.pop()
            if fault=='pending':u['context_reviewed']=False
            if fault=='wrong_speaker':u['speaker']='旁白'
            with self.assertRaises(ValueError):validate(ep,rows)

    def test_episode(self):
        self.assertIn('537',verify(P))
        if not (P/'checks/listening.json').exists():
            with self.assertRaisesRegex(ValueError,'缺少逐句'):verify(P,True)
if __name__=='__main__':unittest.main()
