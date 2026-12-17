"""Regression tests for LaTeX formatting, protected text and local rendering."""
from pathlib import Path
import unittest
from bs4 import BeautifulSoup
from latex_math import render_html,logical_text,compile_tex,ROOT,PANELS,authored_paths,REFLOWS
PAGE=ROOT/'math-expansion/math-and-sources.html'
ROWS=[{'source':'Δw=(1−α)mLd','latex':r'\Delta w=(1-\alpha)mLd','display':True},{'source':'α','latex':r'\alpha'},{'source':'w_B','latex':'w_B'},{'source':'A','latex':'A'},{'source':'10 > 5','latex':'10>5'},{'source':'(10,90)','latex':'(10,90)'}]
class RenderingTests(unittest.TestCase):
    def render(self,body,rows=ROWS,page=PAGE,panels=False):
        html='<html><head><title>Fixture</title></head><body>'+body+'</body></html>'
        rendered,report=render_html(html,page,rows,panels)
        self.assertEqual(logical_text(BeautifulSoup(html,'html.parser')),logical_text(BeautifulSoup(rendered,'html.parser')))
        return BeautifulSoup(rendered,'html.parser'),report
    def test_inspected_emphasis_accident_does_not_split_formulas(self):
        rows=[{'source':'p(c)=3c/2','latex':r'p(c)=\frac{3c}{2}'},{'source':'w=1.5×4=6','latex':r'w=1.5\times4=6'}]
        soup,report=self.render('<p>p<em>(c)=3c/2. The upstream seller sets w</em>=1.5×4=6.</p>',rows=rows)
        self.assertFalse(soup.em);self.assertEqual(len(soup.select('.katex')),2)
    def test_existing_math_reflow_preserves_exact_original_tex(self):
        original=next(iter(REFLOWS));rendered=compile_tex([(original,True)])[(original,True)]
        soup,report=self.render('<div class="math-display">'+rendered+'</div>',rows=[])
        self.assertEqual(soup.select_one('[data-latex-original]')['data-latex-original'],original)
        self.assertEqual(soup.select_one('annotation').get_text(),REFLOWS[original])
    def test_root_scope_excludes_portable_siheon_guide(self):
        self.assertEqual(authored_paths(ROOT),[ROOT/'index.html'])
    def test_code_only_parameter_is_not_an_english_article(self):
        soup,report=self.render('<p>A consumer chooses a package. <code>a</code> is the arbitration fee.</p>',rows=[{'source':'a','latex':'a','code_only':True}])
        self.assertEqual(len(soup.select('.katex')),1)
    def test_display_formula(self):
        soup,r=self.render('<p>Δw=(1−α)mLd.</p>')
        self.assertEqual(len(soup.select('.latex-display')),1);self.assertEqual(soup.select_one('.latex-display')['data-math-original'],'Δw=(1−α)mLd.')
        self.assertEqual(len(soup.select('.katex')),1);self.assertFalse(soup.select('.katex-error'))
    def test_inline_variables_do_not_become_display_blocks(self):
        soup,r=self.render('<p>The weight α affects fees.</p>');self.assertEqual(len(soup.select('.latex-inline')),1);self.assertFalse(soup.select('.latex-display'))
    def test_code_variable_and_literal_file_path(self):
        soup,r=self.render('<p><code>w_B</code>, <code>folder/w_B.pdf</code></p>')
        self.assertEqual(soup.code.get_text(),'folder/w_B.pdf');self.assertEqual(len(soup.select('.katex')),1)
    def test_currency_dates_and_locators_survive(self):
        value='<p>$1,324 / $821; $14.99; 2019–2021; printed/viewer 14/18; source[49].</p>'
        soup,r=self.render(value);self.assertEqual(r['converted'],0)
    def test_script_and_link_targets_stay_verbatim(self):
        soup,r=self.render('<a href="/w_B.pdf">w_B</a><script>const x="α";</script><style>.α{color:red}</style>')
        self.assertEqual(r['converted'],0);self.assertEqual(soup.a['href'],'/w_B.pdf')
    def test_english_article_is_not_math(self):
        soup,r=self.render('<p>A retailer chooses a price. <code>A</code> is the mathematical label.</p>');self.assertEqual(len(soup.select('.katex')),1)
    def test_preparation_notes_allow_real_math_not_monospaced_latex(self):
        soup,r=self.render('<pre>Presenter: Jack\nΔw=(1−α)mLd\nSources: file:///source.pdf</pre>')
        self.assertFalse(soup.pre);self.assertTrue(soup.select_one('.latex-note-copy'));self.assertEqual(len(soup.select('.katex')),1)
    def test_explicit_delimiters(self):
        soup,r=self.render(r'<p>Inline \(x^2\), followed by display.</p><p>\[\frac{a}{b}\]</p>')
        self.assertEqual(len(soup.select('.latex-inline')),1);self.assertEqual(len(soup.select('.latex-display')),1)
    def test_longest_inspected_expression_takes_priority(self):
        soup,r=self.render('<p>Δw=(1−α)mLd</p>');self.assertEqual(r['converted'],1)
    def test_idempotence(self):
        soup,r=self.render('<p>Δw=(1−α)mLd and α.</p>');again,r2=render_html(str(soup),PAGE,ROWS,False)
        self.assertEqual(r2['converted'],0);self.assertEqual(len(BeautifulSoup(again,'html.parser').select('.katex')),len(soup.select('.katex')))
    def test_invalid_latex_is_a_real_error(self):
        with self.assertRaises(RuntimeError):compile_tex([(r'\thiscommanddoesnotexist',False)])
    def test_all_new_slide_panels_compile(self):
        result=compile_tex([(t,True) for eqs in PANELS.values() for t in eqs]);self.assertTrue(result)
    def test_equation_panel_keeps_slide_image(self):
        page=ROOT/'math-expansion/index.html';soup,r=self.render('<article id="4"><img src="render/slide-04.png"><p>Existing explanation.</p></article>',page=page,panels=True)
        self.assertEqual(soup.img['src'],'render/slide-04.png');self.assertEqual(r['added_equation_panels'],1);self.assertTrue(soup.select_one('.latex-panel .katex'))
if __name__=='__main__':unittest.main()
