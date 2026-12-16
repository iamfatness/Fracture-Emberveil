"""Synthetic responses only. Run from any directory with Playwright installed."""
import json
from pathlib import Path
import tempfile
import unittest

from playwright.sync_api import sync_playwright
from aggregate import OPTIONS, aggregate


class Feedback(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder=Path(temp.name)

    def write(self,name,**values):
        path=self.folder/name
        path.write_text(json.dumps(dict(schema='basalt-5v5-1',**values)),encoding='utf8')
        return path

    def test_denominators(self):
        paths=[self.write(str(i),intent=intent,action=action,enjoyment=rating)
               for i,(intent,action,rating) in enumerate([
                   ('yes','requeued','4'),('yes','required','5'),('no','stopped','2'),
                   ('unsure','pending','3'),('yes','unavailable','4')])]
        paths.append(self.write('skip',intent='no'))
        result=aggregate(paths)
        self.assertEqual(result['wantsAnotherRound'],dict(yes=3,denominator=6,percent=50))
        self.assertEqual(result['choseAnotherAmongFreeDecisions'],dict(yes=1,denominator=2,percent=50))
        self.assertEqual(result['enjoymentFourOrFive'],dict(yes=3,denominator=5,percent=60))
        self.assertEqual(result['answers']['role']['skipped'],6)

    def test_duplicates_and_privacy(self):
        one=self.write('one',intent='yes')
        two=self.write('two',intent='yes')
        bad=self.write('private-canary',intent='yes',note='private-canary')
        invalid=self.write('invalid',intent='private-canary')
        missing=self.write('missing',role='tank')
        repeated=self.folder/'repeated'
        repeated.write_text('{"schema":"basalt-5v5-1","intent":"no","intent":"yes"}')
        report=aggregate([one,two,one,bad,invalid,missing,repeated])
        self.assertEqual(report['responses'],2)
        self.assertEqual(report['identicalAnswerSetsBeyondFirstIncluded'],1)
        self.assertEqual(report['repeatedPathsSkipped'],1)
        self.assertEqual(report['rejectedFiles'],4)
        self.assertNotIn('private-canary',json.dumps(report))
        self.assertIsNone(report['choseAnotherAmongFreeDecisions']['percent'])
        self.assertIsNone(aggregate([])['wantsAnotherRound']['percent'])

    def test_browser(self):
        with sync_playwright() as pw:
            browser=pw.chromium.launch()
            page=browser.new_page(offline=True)
            errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('request',lambda r:errors.append('network') if r.url.startswith('http') else None)
            page.goto(Path(__file__).with_name('feedback.html').resolve().as_uri()+'?key=private-canary')
            page.click('#save')
            self.assertFalse(page.evaluate('document.forms[0].checkValidity()'))
            self.assertEqual(page.locator('[name="intent"]').evaluate_all('a=>a.map(e=>e.value)'),list(OPTIONS['intent']))
            for key,choices in OPTIONS.items():
                if key=='intent':
                    continue
                field=page.locator('select[name="'+key+'"]')
                self.assertEqual(field.evaluate('s=>Array.from(s.options,o=>o.value)'),['',*choices])
                field.select_option(choices[-1])
            page.get_by_label('Not sure',exact=True).check()
            with page.expect_download() as export:
                page.click('#save')
            answers=json.loads(export.value.path().read_text())
            self.assertEqual(answers,dict(schema='basalt-5v5-1',intent='unsure',
                                **{k:v[-1] for k,v in OPTIONS.items() if k!='intent'}))
            self.assertTrue(page.locator('#save').is_disabled())
            page.click('#clear')
            self.assertEqual(page.locator('input:checked').count(),0)
            page.get_by_label('Yes',exact=True).check()
            with page.expect_download() as export:
                page.click('#save')
            self.assertEqual(json.loads(export.value.path().read_text()),dict(schema='basalt-5v5-1',intent='yes'))
            for width in (360,1280):
                page.set_viewport_size(dict(width=width,height=820))
                self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
            self.assertFalse(errors,errors)
            browser.close()


if __name__=='__main__':
    unittest.main()
