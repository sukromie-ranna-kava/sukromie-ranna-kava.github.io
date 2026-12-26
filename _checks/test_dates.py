"""Private review test fixtures. No network or publication."""
import sys, unittest, copy, contextlib, io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import _quality as q

class Dates(unittest.TestCase):
    def review(self, close, published, reason=''):
        expected=dict(close=close,start=q.coverage_start(close),sha256={},coverage={},
                      items={'1':dict(title='Test',links={'https://example.org/':''})})
        review=copy.deepcopy(expected)
        review.update(second_pass='verified',omissions='empty list',verdict='GREEN')
        review['items']['1'].update(published=published,age_reason=reason,
            event='example',new_fact='example',evidence='example',status='example',
            source='https://example.org/',links={'https://example.org/':'ok'},
            legal='ok',translation='ok',language='ok',duplicate='ok')
        with contextlib.redirect_stdout(io.StringIO()):
            return q.check(review,expected)
    def test_weekend_coverage(self):
        self.assertEqual(q.coverage_start('2026-12-27'),'2026-12-25')
    def test_friday_is_research_only(self):
        with self.assertRaisesRegex(ValueError,'out of window'):
            self.review('2026-12-27','2026-12-25','important development')
    def test_saturday_requires_reason(self):
        for why in ('','   ','pending','todo','unknown','neoverené'):
            self.assertEqual(self.review('2026-12-27','2026-12-26',why),2)
        self.assertEqual(self.review('2026-12-27','2026-12-26','First binding ruling affecting SK'),0)
    def test_normal_days(self):
        for d in ('2026-12-27','2026-12-28','2026-12-29','2026-12-30','2026-12-31'):
            self.assertEqual(self.review(d,d),0)
    def test_invalid_close(self):
        for d in ('2026-12-25','2026-12-26','20261227','2026-02-29'):
            with self.assertRaises(ValueError):
                q.coverage_start(d)
    def test_future_and_outside(self):
        for d in ('2026-12-23','2026-12-25','20261224'):
            with self.assertRaises(ValueError):
                self.review('2026-12-24',d,'override')
    def test_missing(self):
        self.assertEqual(self.review('2026-12-24',''),2)
    def test_year_boundary(self):
        self.assertEqual(q.coverage_start('2027-01-03'),'2027-01-01')
        with self.assertRaises(ValueError):
            self.review('2027-01-03','2027-01-01')

if __name__=='__main__':
    unittest.main()
