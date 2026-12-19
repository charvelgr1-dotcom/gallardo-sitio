"""Páginas de servicio: landscaping, lawn mowing, property cleanup y fence."""
from ..config import IMG
from ..negocio import *
from ..componentes import *
from ..seo import *

PAGINAS = {}

PAGINAS["/landscaping"] = ("Landscaping in Wilmington, Newark & Chester County · Gallardo",
    "Refresh your planting beds with mulch, plantings and ground cover. Gallardo serves Wilmington and Newark, DE and Chester County, PA.",
    hero("landscaping", "Landscaping in Wilmington and Newark, DE and Chester County, PA",
         "Enhance your outdoor space with professional landscaping tailored to your property.")
    + beneficios("Benefits", "Why choose our landscaping services", [
        ("Comprehensive landscape care", "From design to maintenance, we handle all aspects to keep your landscape stunning year-round."),
        ("Customized garden designs", "We create personalized garden plans that reflect your style and suit your outdoor environment."),
        ("Seasonal maintenance & clean-ups", "Our team provides regular upkeep and seasonal clean-ups to maintain your landscape's beauty."),
        ("Plant installations & renovations", "We specialize in planting and renovating landscapes to enhance curb appeal and functionality.")], ["hoja", "casa", "cal", "pala"])
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}mulch.webp" alt="Fresh mulch beds along a mowed lawn" loading="lazy">
  <div><span class="eyebrow">Landscaping</span><h2>Ready to beautify your outdoor space?</h2><p class="lead">Contact Gallardo Landscaping today for a free quote and let us help transform your landscape into a stunning area.</p>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + faqs([("What types of landscaping services do you offer?", "We offer softscape installation, landscape maintenance, garden design, plant installations, mulching, landscape renovation, and seasonal clean-ups throughout the local area."),
            ("How can landscaping improve my home's curb appeal?", "Well-designed and maintained landscapes add beauty and value to your property by creating inviting outdoor spaces."),
            ("Do you provide customized landscaping plans?", "Yes, we work with you to develop tailored landscape designs that match your preferences and the unique features of your property."),
            ("How often should I schedule landscape maintenance?", "Frequency depends on your landscape's needs; we recommend regular visits during growing seasons for optimal results."),
            ("Can you help with landscape renovations?", "Absolutely. We can update and transform existing landscapes to improve aesthetics and functionality.")],
           "Frequently asked questions about our landscaping services")
    + resenas(), "/landscaping")

PAGINAS["/lawn-mowing"] = ("Lawn Mowing in Chester County, PA & New Castle County, DE · Gallardo",
    "Choose weekly, biweekly or one-time mowing with trimming and edging. Request an estimate for your lawn in Chester County, PA or New Castle County, DE.",
    hero("lawn-mowing", "Lawn Mowing in Chester County, PA and New Castle County, DE",
         "Keeping your lawn healthy and beautifully manicured throughout the year.")
    + beneficios("Benefits", "Why choose our lawn mowing service", [
        ("Precise mowing and trimming", "We deliver clean cuts and detailed trimming to keep your lawn looking sharp and well-maintained."),
        ("Flexible scheduling", "Choose weekly, biweekly, or one-time services to fit your schedule and lawn care needs."),
        ("Dedicated local experts", "Our team is committed to serving the community with reliable and high-quality lawn care."),
        ("Healthy lawn maintenance", "Regular mowing promotes a healthy, lush lawn that enhances your home's curb appeal.")], ["pasto", "cal", "casa", "hoja"])
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}podadora-equipo-800.webp" alt="Gallardo Landscaping mowing with a zero-turn mower" width="800" height="800" loading="lazy">
  <div><span class="eyebrow">Mowing plans</span><h2>A beautiful lawn, without the hassle</h2><p class="lead">Gallardo offers weekly, biweekly, and full-season mowing packages with dependable service from a trusted family-owned team.</p>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + faqs([("How often should I have my lawn mowed in the summer?", "During peak growing seasons, weekly mowing helps keep your lawn neat and healthy."),
            ("Do you provide edging and trimming along sidewalks and flower beds?", "Yes, our service includes edging and trimming to give your yard a polished look."),
            ("Can I schedule a one-time mowing service?", "Absolutely. We offer flexible scheduling options including one-time services for special occasions or yard refreshes."),
            ("Are your lawn mowers safe for my children and pets?", "Yes, we use well-maintained equipment designed with safety in mind for all clients."),
            ("What areas do you serve for lawn mowing?", "We proudly serve Wilmington, Newark, Bear, Newport, New Castle County, and surrounding communities — including Kennett Square, Avondale, Oxford, and Chester County, PA.")],
           "Frequently asked questions about our lawn mowing service")
    + cta("Get your lawn on our schedule", "Tell us about your yard and we'll send you a clear, upfront quote."), "/lawn-mowing")

PAGINAS["/property-cleanup"] = ("Spring & Fall Yard Cleanup in PA & DE · Gallardo Landscaping",
    "Plan a spring or fall yard cleanup in Chester County, PA or New Castle County, DE. Tell us what needs attention and request an estimate.",
    hero("property-cleanup", "Spring & Fall Yard Cleanup in Chester and New Castle Counties", "Seasonal yard cleaning to restore beauty and health to your outdoor space.")
    + f"""<section class="s"><div class="wrap split"><img src="{IMG}limpieza-antes-despues.webp" alt="Front yard cleanup before and after" loading="lazy" style="aspect-ratio:1">
  <div><span class="eyebrow">Yard revival</span><h2>Comprehensive property cleanup solutions</h2>
  <p>A well-maintained property enhances curb appeal and prevents damage. Our cleanup services address overgrown areas, remove leaves, weeds, branches, and manage organic and inorganic debris.</p>
  <ul class="chk"><li>Spring refresh and fall preparation</li><li>Leaf, weed and branch removal</li><li>Brush clearing and overgrown areas</li><li>Debris hauled away</li></ul>
  <a class="btn v" href="/get-an-estimate/">Get an Estimate</a></div></div></section>"""
    + f"""<section class="s" style="padding-top:0"><div class="wrap"><img src="{IMG}limpieza-antes-despues-2.webp" alt="Overgrown yard cleared, before and after" width="930" height="563" loading="lazy" style="border-radius:18px;width:100%;max-width:930px;margin:0 auto"></div></section>"""
    + resenas()
    + cta("Get your property looking its best", "Contact us today to schedule your property cleanup and enjoy a pristine outdoor space."), "/property-cleanup")

tipos = [("Wood privacy fences", "Built for durability, privacy, and a clean natural look"), ("Split rail fences", "Perfect for a classic, open, and decorative boundary"),
         ("Vinyl fences", "Low maintenance, long-lasting, and modern appearance"), ("Chain link fences", "Affordable, strong, and great for security")]

PAGINAS["/fence-solution"] = ("Fence Installation & Repair in PA & DE · Gallardo Landscaping",
    "Explore wood, vinyl, chain link and split rail fencing. Request an installation or repair estimate in Chester County, PA or New Castle County, DE.",
    hero("fence-solutions", "Fence Installation & Repair in Chester and New Castle Counties", "Professional installation & repair for durable, long-lasting fences.")
    + beneficios("Fence types", "Wood, vinyl, chain link and split rail", tipos, ["cerca", "cerca", "cerca", "esc"])
    + f"""<section class="s" style="padding-top:0"><div class="wrap gal" style="grid-template-columns:repeat(3,1fr)">{"".join(f'<img src="{IMG}{i}" alt="{e(t)}" loading="lazy" style="aspect-ratio:4/3">' for i, t in [("cerca-madera.webp", "Wood privacy fence"), ("cerca-split-rail.webp", "Split rail fence and gate"), ("cerca-chain-link.webp", "Chain link fence and gate")])}</div></section>"""
    + f"""<section class="s alt"><div class="wrap split"><img src="{IMG}cerca-split-rail.webp" alt="Split rail fence with gate" loading="lazy">
  <div><span class="eyebrow">Our promise</span><h2>Reliable fence service you can count on</h2>
  <p>With years of hands-on experience, we help homeowners protect and enhance their properties with high-quality fence installation and repair services.</p>
  <p>We work closely with you to find the right solution that matches your property, your goals, and your budget — without cutting corners on quality.</p></div></div></section>
<section class="s"><div class="wrap split"><div><span class="eyebrow">Installation &amp; repair</span><h2>Professional fence installation and repair services</h2>
  <p>Whether you need a brand-new fence or repairs to an existing one, we've got you covered — from fixing damaged sections to building complete new fences.</p>
  <a class="btn v" href="/get-an-estimate/">Schedule an on-site estimate</a></div><img src="{IMG}cerca-madera.webp" alt="New wood privacy fence" loading="lazy"></div></section>"""
    + resenas()
    + cta("Ready for a new fence?", "Request an estimate and we'll schedule your on-site visit."), "/fence-solution")
