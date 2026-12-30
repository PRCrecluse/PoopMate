"""Rebuild the English blog masthead from the English landing page. Run after editing the home nav."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
index=root/'index.html';blog=root/'blog.html'
h=index.read_text();b=blog.read_text()
style='''<style data-public-menu="en">
nav.public-menu, #mobileMenu{--text-black:#000;--text-gray:#606167;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
nav.public-menu{gap:14px;flex-direction:row}
nav.public-menu .nav-brand{font-size:1.15rem;line-height:1.15;font-weight:700;text-wrap:balance}
nav.public-menu .nav-links a{display:flex;align-items:center;color:var(--text-gray);font-weight:500;min-height:40px}
nav.public-menu .nav-links a:hover,nav.public-menu .nav-links a[aria-current]{color:#000}
nav.public-menu .nav-btn{font-weight:600;color:white;white-space:nowrap;min-height:40px}
nav.public-menu .mobile-menu-btn,#mobileMenu .mobile-menu-btn{flex-shrink:0;width:44px;height:44px}
nav.public-menu .mobile-menu-btn svg,#mobileMenu .mobile-menu-btn svg{display:block;margin:auto}
nav.public-menu :is(a,button):focus-visible,#mobileMenu :is(a,button):focus-visible{outline:3px solid #a55000;outline-offset:4px}
#mobileMenu{height:100dvh;padding:88px 20px 28px;overflow-y:auto;overscroll-behavior:contain;justify-content:flex-start;visibility:hidden}
#mobileMenu.active{visibility:visible}
#mobileMenu .mobile-menu-links{gap:clamp(8px,3vh,28px);margin:auto}
#mobileMenu .mobile-menu-links a:not(.nav-btn){display:flex;align-items:center;min-height:44px}
#mobileMenu .mobile-menu-links a[aria-current]{text-decoration:underline;text-underline-offset:6px}
#mobileMenu .mobile-menu-btn{top:18px!important;right:24px!important}
#home,#about,#faq,.content .post[id]{scroll-margin-top:114px}
nav.public-menu .sr-menu,#mobileMenu .sr-menu{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden;white-space:nowrap}
@media(max-width:970px){nav.public-menu .nav-links{display:none}nav.public-menu .mobile-menu-btn{display:block}nav.public-menu .nav-btn{margin-left:auto}#mobileMenu .nav-btn{display:none}}
@media(max-width:768px){nav.public-menu{padding:8px 14px 8px 18px;top:12px}nav.public-menu .nav-brand{font-size:1rem}nav.public-menu .nav-btn{display:none}}
@media(max-width:380px){nav.public-menu{gap:6px}nav.public-menu .nav-brand{font-size:.925rem}}
@media(prefers-reduced-motion:reduce){#mobileMenu{transition:none}}
</style>'''
script='''<script data-public-menu="en">
(() => {
  const bar = document.querySelector("nav.public-menu");
  const open = bar.querySelector(".mobile-menu-btn");
  const panel = document.getElementById("mobileMenu");
  const close = panel.querySelector("button");
  const visible = () => panel.classList.contains("active");
  const update = () => {
    const state = visible();
    open.setAttribute("aria-expanded", String(state));
    panel.setAttribute("aria-hidden", String(!state));
    panel.inert = !state;
    if (state) {
      panel.scrollTop = 0;
      close.focus({preventScroll:true});
    } else if (open.offsetWidth) open.focus({preventScroll:true});
  };
  new MutationObserver(update).observe(panel, {attributes:true, attributeFilter:["class"]});
  document.addEventListener("keydown", event => {
    if (!visible()) return;
    if (event.key === "Escape") {
      event.preventDefault();
      toggleMobileMenu();
    } else if (event.key === "Tab") {
      const links = [...panel.querySelectorAll("a,button")].filter(el => el.offsetWidth);
      if (event.shiftKey && document.activeElement === links[0]) {
        event.preventDefault();
        links[links.length - 1].focus();
      } else if (!event.shiftKey && document.activeElement === links[links.length - 1]) {
        event.preventDefault();
        links[0].focus();
      }
    }
  });
  matchMedia("(max-width:970px)").addEventListener("change", () => {
    if (visible() && !open.offsetWidth) toggleMobileMenu();
  });
  window.addEventListener("pageshow", () => { if (visible()) toggleMobileMenu(); });
})();
</script>'''
def strip(s):
 return re.sub(r'<(style|script) data-public-menu="en">.*?</\1>\n?', '', s, flags=re.S)
h=strip(h);b=strip(b)
if 'class="public-menu"' not in h:
 h=h.replace('<nav>', '<nav class="public-menu" aria-label="Main">',1)
 h=h.replace('class="mobile-menu-btn" onclick=', 'class="mobile-menu-btn" aria-controls="mobileMenu" aria-expanded="false" onclick=',1)
 h=h.replace('<div class="mobile-menu-overlay" id="mobileMenu">','<div class="mobile-menu-overlay" id="mobileMenu" role="dialog" aria-modal="true" aria-label="Main menu" aria-hidden="true" inert>')
 for title in ['Open menu','Close menu']:
  h=re.sub(r'(<button class="mobile-menu-btn"[^>]*>)(?=\s*<svg)',r'\1<span class="sr-menu">'+title+'</span>',h,count=1)
h=h.replace('</head>',style+'\n</head>').replace('</body>',script+'\n</body>')
nav=h[h.index('<nav class="public-menu"'):h.index('<div class="container" id="home">')].strip()
nav=nav.replace('href="#"','href="/"').replace('href="#','href="/#').replace('href="blog.html"', 'href="blog.html" aria-current="page"')
# Keep the existing store target and count. The app ID still needs a confirmed replacement.
nav=re.sub(r'\n            <a href="https://apps\.apple\.com/[^"]+" class="nav-btn">.*?</a>', '',nav,count=1,flags=re.S)
nav=nav.replace('Download app','Download')
assert nav.count('apps.apple.com')==1
compact=h[h.index('/* Navigation */'):h.index('/* Left Panel */')].strip()
toggle=h[h.index('function toggleMobileMenu()'):h.index('const language =')].strip()
blogstyle='<style data-public-menu="en">\n'+compact+'\n.hero{padding-top:130px}.blog-kicker{font-weight:650;color:var(--muted)}.support-links{display:flex;justify-content:center;flex-wrap:wrap;gap:22px;margin:8px auto 18px}.support-links a{color:var(--text);padding:9px 0}\n</style>'
b=b[:b.index('<nav')]+nav+'\n  '+b[b.index('<section class="hero">'):]
if '<p class="blog-kicker">'not in b:b=b.replace('<section class="hero">','<section class="hero">\n    <p class="blog-kicker">PoopMate Blog</p>')
if 'class="support-links"'not in b:b=b.replace('<footer>','<footer>\n    <div class="support-links"><a href="index.html">Home</a><a href="support.html">Support</a></div>')
b=b.replace('</head>',blogstyle+'\n'+style+'\n</head>').replace('</body>','<script data-public-menu="en">\n'+toggle+'\n</script>\n'+script+'\n</body>')
assert h.count('class="public-menu"')==b.count('class="public-menu"')==1
assert b.count('id="mobileMenu"')==1
b=re.sub(r'(?m)^[ \t]+$', '', b)
index.write_text(h);blog.write_text(b)
