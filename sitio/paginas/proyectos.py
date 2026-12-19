"""Vitrina de proyectos."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..seo import *

PAGINAS = {}

PAGINAS["/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting"] = ("Weekly mowing keeps Landenberg lawn neat and inviting | Gallardo Landscaping LLC",
    "A recent weekly lawn mowing project in Landenberg, PA by Gallardo Landscaping LLC.",
    f"""<section class="page-h"><div class="wrap"><span class="eyebrow" style="color:var(--lime)">Project showcase · November 2026 · Landenberg, PA</span>
  <h1>Weekly mowing keeps Landenberg lawn neat and inviting</h1></div></section>
<section class="s"><div class="wrap grid g3">
  <div class="card"><h2 style="font-size:20px;font-weight:600">Summary</h2><p>Even established lawns can get unruly without regular care. This Landenberg property needed a steady mowing schedule to stay healthy and look its best throughout the growing season.</p></div>
  <div class="card"><h2 style="font-size:20px;font-weight:600">The work</h2><ul class="chk" style="color:var(--s)"><li>Weekly lawn mowing, focusing on open yard areas</li><li>Consistent grass height for a uniform look</li><li>Skipped fenced and pool areas as requested</li></ul></div>
  <div class="card"><h2 style="font-size:20px;font-weight:600">The outcome</h2><p>The property now has a cleaner appearance and the grass is more manageable. Regular mowing also helps prevent overgrowth and supports a thicker, greener lawn over time.</p></div>
</div></section>
<section class="s alt"><div class="wrap split"><img src="{IMG}podadora-equipo-800.webp" alt="Gallardo Landscaping mowing with a zero-turn mower" width="800" height="800" loading="lazy"><div><span class="eyebrow">Weekly mowing</span><h2>Steady care, all season</h2><p class="lead">Weekly visits keep the grass at a consistent height and the yard looking its best from spring to fall.</p><a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + cta("Could your yard use the same steady care?", "Tell us about your lawn and we'll send a clear, upfront quote."), MENU[4][1])
